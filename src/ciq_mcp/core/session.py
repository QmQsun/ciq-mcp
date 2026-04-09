"""
kFinance session singleton manager.

Manages authenticated kFinance client lifecycle:
- OAuth token refresh
- Reconnection on failure
- Health checks

Usage:
    session = KenshoSession.get()
    client = session.client
    data = client.get_info_from_identifiers(identifiers=["AAPL"])
"""

import logging
import threading
from typing import Any

logger = logging.getLogger(__name__)


class KenshoSession:
    """Singleton wrapper around kFinance authenticated client."""

    _instance: "KenshoSession | None" = None
    _lock = threading.Lock()
    _initialized: bool = False

    def __new__(cls) -> "KenshoSession":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    @classmethod
    def get(cls) -> "KenshoSession":
        """Get the KenshoSession singleton, initializing if needed."""
        instance = cls()
        with cls._lock:
            if not cls._initialized:
                instance._initialize()
        return instance

    def _initialize(self) -> None:
        """Initialize kFinance client with configured auth method."""
        from .config import get_config

        cfg = get_config()
        self._auth_method = cfg.auth_method
        self._client: Any = None

        try:
            from kfinance.client.kfinance import Client
        except ImportError:
            raise ImportError(
                "kensho-kfinance is not installed. "
                "Run: pip install kensho-kfinance"
            )

        logger.info(f"Initializing kFinance with auth method: {self._auth_method}")

        if self._auth_method == "keypair":
            if not cfg.auth_keypair_id or not cfg.auth_keypair_secret:
                raise ValueError(
                    "Key pair auth requires auth_keypair_id and auth_keypair_secret. "
                    "Set via CIQ_MCP_AUTH_KEYPAIR_ID and CIQ_MCP_AUTH_KEYPAIR_SECRET "
                    "or in ciq_mcp.toml [auth] section."
                )
            self._client = Client(
                client_id=cfg.auth_keypair_id,
                private_key=cfg.auth_keypair_secret,
            )
        elif self._auth_method == "refresh_token":
            if not cfg.auth_refresh_token:
                raise ValueError(
                    "Refresh token auth requires auth_refresh_token. "
                    "Set via CIQ_MCP_AUTH_REFRESH_TOKEN or in ciq_mcp.toml."
                )
            self._client = Client(
                refresh_token=cfg.auth_refresh_token,
            )
        else:
            # Browser-based OAuth (interactive)
            self._client = Client()

        KenshoSession._initialized = True
        logger.info("kFinance authentication successful.")

    @property
    def client(self) -> Any:
        """Return the authenticated kFinance client."""
        if self._client is None:
            raise ConnectionError("kFinance client not initialized.")
        return self._client

    @property
    def httpx_client(self) -> Any:
        """Return the httpx client for async domain tool calls."""
        return self.client.httpx_client

    @classmethod
    def health_check(cls) -> dict[str, Any]:
        """Return connection health status."""
        return {
            "initialized": cls._initialized,
            "auth_method": cls._instance._auth_method if cls._instance else None,
            "client_ready": cls._instance._client is not None if cls._instance else False,
        }

    @classmethod
    def reset(cls) -> None:
        """Reset singleton (for testing or re-auth)."""
        with cls._lock:
            cls._instance = None
            cls._initialized = False
