"""
CIQ MCP Server — S&P Capital IQ data via Model Context Protocol.

Architecture:
    server.py       - FastMCP init, handler registration, entry point (this file)
    models/         - Pydantic input models and enums
    handlers/       - @mcp.tool handler functions (one file per domain)
    formatters.py   - Response formatting helpers
    utils.py        - Shared utilities
    core/           - kFinance session, cache, config, resilience, metrics, throttle
"""

import logging
import os

logger = logging.getLogger(__name__)

from ciq_mcp._mcp_instance import mcp  # noqa: E402, F401

# Register all tool handlers
import ciq_mcp.handlers  # noqa: E402, F401


def main() -> None:
    """Main entry point for the CIQ MCP server."""
    import sys

    # Configure logging
    log_level = os.environ.get("CIQ_MCP_LOG_LEVEL", "INFO").upper()
    log_format = os.environ.get("CIQ_MCP_LOG_FORMAT", "text")

    if log_format == "json":
        logging.basicConfig(
            level=getattr(logging, log_level, logging.INFO),
            format='{"ts":"%(asctime)s","level":"%(levelname)s","logger":"%(name)s","msg":"%(message)s"}',
        )
    else:
        logging.basicConfig(
            level=getattr(logging, log_level, logging.INFO),
            format="%(asctime)s %(levelname)-8s %(name)s — %(message)s",
        )

    # Parse CLI args
    transport = "stdio"
    host = os.environ.get("CIQ_MCP_HOST", "127.0.0.1")
    port = int(os.environ.get("CIQ_MCP_PORT", "8080"))

    for arg in sys.argv[1:]:
        if arg == "--http":
            transport = "streamable-http"
        elif arg == "--sse":
            transport = "sse"
        elif arg.startswith("--port="):
            port = int(arg.split("=")[1])
        elif arg.startswith("--host="):
            host = arg.split("=")[1]

    logger.info(f"CIQ MCP server starting (transport={transport})")

    # Initialize throttle from config
    from ciq_mcp.core.config import get_config
    from ciq_mcp.core.throttle import RequestThrottle

    cfg = get_config()
    RequestThrottle.get_instance(
        max_per_minute=cfg.api_max_per_minute,
        max_per_hour=cfg.api_max_per_hour,
    )

    if transport == "stdio":
        mcp.run()
    else:
        import uvicorn

        if transport == "sse":
            base_app = mcp.sse_app()
        else:
            try:
                base_app = mcp.streamable_http_app()
            except AttributeError:
                logger.warning(
                    "streamable_http_app() not available, falling back to sse_app()"
                )
                base_app = mcp.sse_app()

        # API key auth for HTTP/SSE
        api_key = os.environ.get("CIQ_MCP_API_KEY")
        if api_key:
            base_app = _ApiKeyMiddleware(base_app, api_key)
            logger.info("API key authentication enabled")

        if host == "0.0.0.0":
            base_app = _AllowAllHostsMiddleware(base_app)
            if not api_key:
                logger.warning(
                    "Server binding to 0.0.0.0 without API key — "
                    "set CIQ_MCP_API_KEY for authentication."
                )

        uvicorn.run(base_app, host=host, port=port, log_level="info")


class _AllowAllHostsMiddleware:
    """Rewrite Host header for reverse proxy compatibility."""

    def __init__(self, app):  # type: ignore[no-untyped-def]
        self.app = app

    async def __call__(self, scope, receive, send):  # type: ignore[no-untyped-def]
        if scope["type"] == "http":
            headers = [(k, v) for k, v in scope["headers"] if k != b"host"]
            headers.append((b"host", b"localhost:8080"))
            scope = dict(scope, headers=headers)
        await self.app(scope, receive, send)


class _ApiKeyMiddleware:
    """Bearer token authentication for HTTP/SSE transport."""

    def __init__(self, app, api_key: str):  # type: ignore[no-untyped-def]
        self.app = app
        self._api_key = api_key

    async def __call__(self, scope, receive, send):  # type: ignore[no-untyped-def]
        if scope["type"] == "http":
            headers = dict(scope.get("headers", []))
            auth = headers.get(b"authorization", b"").decode()
            if not auth.startswith("Bearer ") or auth[7:] != self._api_key:
                await send({
                    "type": "http.response.start",
                    "status": 401,
                    "headers": [(b"content-type", b"application/json")],
                })
                await send({
                    "type": "http.response.body",
                    "body": b'{"error": "Unauthorized. Set Authorization: Bearer <CIQ_MCP_API_KEY>"}',
                })
                return
        await self.app(scope, receive, send)


if __name__ == "__main__":
    main()
