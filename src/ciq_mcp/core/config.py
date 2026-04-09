"""
Centralized configuration for CIQ MCP.

Load priority:
1. Environment variables CIQ_MCP_* (highest)
2. ciq_mcp.toml file (project root)
3. Code defaults (lowest)
"""

import logging
import os
from dataclasses import dataclass, fields
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)


@dataclass
class CIQMCPConfig:
    """All configurable parameters for CIQ MCP server."""

    # --- Auth ---
    auth_method: str = "browser"  # "keypair" | "refresh_token" | "browser"
    auth_keypair_id: str = ""
    auth_keypair_secret: str = ""
    auth_refresh_token: str = ""

    # --- Cache TTL (seconds) ---
    cache_maxsize: int = 2000
    cache_ttl_prices: int = 30
    cache_ttl_company_info: int = 86400
    cache_ttl_financials: int = 604800
    cache_ttl_estimates: int = 14400
    cache_ttl_earnings: int = 86400
    cache_ttl_transcripts: int = 604800
    cache_ttl_mergers: int = 86400
    cache_ttl_funding: int = 86400
    cache_ttl_relationships: int = 86400
    cache_ttl_identifiers: int = 86400
    cache_ttl_static: int = 86400

    # --- Resilience ---
    api_timeout: float = 30.0
    api_retries: int = 2
    api_backoff: float = 1.0
    api_max_per_minute: int = 60
    api_max_per_hour: int = 500

    # --- Logging ---
    log_format: str = "text"
    log_level: str = "INFO"

    def get_cache_ttl_map(self) -> dict[str, int]:
        """Build cache TTL dict from config fields."""
        return {
            "prices": self.cache_ttl_prices,
            "company_info": self.cache_ttl_company_info,
            "financials": self.cache_ttl_financials,
            "estimates": self.cache_ttl_estimates,
            "earnings": self.cache_ttl_earnings,
            "transcripts": self.cache_ttl_transcripts,
            "mergers": self.cache_ttl_mergers,
            "funding": self.cache_ttl_funding,
            "relationships": self.cache_ttl_relationships,
            "identifiers": self.cache_ttl_identifiers,
            "static": self.cache_ttl_static,
        }


def _load_toml(path: Path) -> dict[str, Any]:
    """Load TOML config file if it exists."""
    if not path.exists():
        return {}
    try:
        import tomllib
    except ImportError:
        try:
            import tomli as tomllib  # type: ignore[no-redef]
        except ImportError:
            logger.warning("No TOML parser available. Install tomli for Python <3.11.")
            return {}
    try:
        with open(path, "rb") as f:
            data = tomllib.load(f)
        flat: dict[str, Any] = {}
        for section, values in data.items():
            if isinstance(values, dict):
                for k, v in values.items():
                    flat[f"{section}_{k}"] = v
            else:
                flat[section] = values
        return flat
    except Exception as e:
        logger.warning(f"Failed to parse {path}: {e}")
        return {}


def _load_env() -> dict[str, Any]:
    """Load config from environment variables CIQ_MCP_*."""
    prefix = "CIQ_MCP_"
    result: dict[str, Any] = {}
    for key, value in os.environ.items():
        if key.startswith(prefix):
            config_key = key[len(prefix):].lower()
            if value.lower() in ("true", "false"):
                result[config_key] = value.lower() == "true"
            else:
                try:
                    result[config_key] = int(value)
                except ValueError:
                    try:
                        result[config_key] = float(value)
                    except ValueError:
                        result[config_key] = value
    return result


def load_config(toml_path: Path | None = None) -> CIQMCPConfig:
    """Load config with priority: env vars > TOML file > defaults."""
    config = CIQMCPConfig()

    if toml_path is None:
        search = Path(__file__).resolve().parent
        for _ in range(5):
            candidate = search / "ciq_mcp.toml"
            if candidate.exists():
                toml_path = candidate
                break
            search = search.parent

    if toml_path:
        toml_data = _load_toml(toml_path)
        valid = {f.name for f in fields(config)}
        for k, v in toml_data.items():
            if k in valid:
                setattr(config, k, v)

    env_data = _load_env()
    valid = {f.name for f in fields(config)}
    for k, v in env_data.items():
        if k in valid:
            setattr(config, k, v)

    return config


_config: CIQMCPConfig | None = None


def get_config() -> CIQMCPConfig:
    """Get the global config singleton."""
    global _config
    if _config is None:
        _config = load_config()
    return _config
