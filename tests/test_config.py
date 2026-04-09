"""Tests for config loading."""

import os
from ciq_mcp.core.config import CIQMCPConfig, _load_env


def test_default_config():
    cfg = CIQMCPConfig()
    assert cfg.cache_maxsize == 2000
    assert cfg.api_timeout == 30.0
    assert cfg.auth_method == "browser"


def test_env_override(monkeypatch):
    monkeypatch.setenv("CIQ_MCP_CACHE_MAXSIZE", "5000")
    monkeypatch.setenv("CIQ_MCP_API_TIMEOUT", "60.0")
    env = _load_env()
    assert env["cache_maxsize"] == 5000
    assert env["api_timeout"] == 60.0


def test_cache_ttl_map():
    cfg = CIQMCPConfig()
    ttl_map = cfg.get_cache_ttl_map()
    assert ttl_map["prices"] == 30
    assert ttl_map["financials"] == 604800
