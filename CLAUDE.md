# CIQ MCP

S&P Capital IQ data server via MCP protocol, wrapping kensho-kfinance.

## Architecture

```
src/ciq_mcp/
├── _mcp_instance.py   # FastMCP singleton
├── server.py          # Entry point, transport, auth middleware
├── formatters.py      # JSON/Markdown formatting
├── utils.py           # Shared utilities
├── core/              # Session, cache, config, resilience, metrics, throttle
├── handlers/          # @mcp.tool decorators, one per domain (8 modules)
├── models/            # Pydantic inputs + enums
└── tools/             # Fieldset definitions
```

## Key Patterns

- **Singleton session** (`core/session.py`): kFinance OAuth client lifecycle
- **TTL cache** (`core/cache.py`): data-type-aware expiration
- **Rate limiter** (`core/throttle.py`): sliding-window per-minute/hour
- **In-flight dedup** (`core/executor.py`): same query reuses running Future
- **Config priority**: env vars > ciq_mcp.toml > defaults

## Running

```bash
python -m ciq_mcp              # stdio
python -m ciq_mcp --http       # HTTP on :8080
```

## Adding a New Tool

1. Add handler function in `handlers/<domain>.py` with `@mcp.tool()` decorator
2. Follow existing pattern: _call_kfinance → cache → format → truncate
3. Import in `handlers/__init__.py`

## Testing

```bash
pytest -v
```
