"""Tests for CIQ cache."""

import time
from ciq_mcp.core.cache import CIQCache


def test_cache_set_and_get():
    cache = CIQCache(maxsize=100)
    cache.set("test_func", {"data": 42}, "static", "arg1", "arg2")
    result = cache.get("test_func", "arg1", "arg2")
    assert result == {"data": 42}


def test_cache_miss():
    cache = CIQCache(maxsize=100)
    result = cache.get("nonexistent", "arg1")
    assert result is None


def test_cache_expiry():
    cache = CIQCache(maxsize=100)
    # Set with very short TTL
    from ciq_mcp.core.cache import CACHE_TTL
    original = CACHE_TTL.get("prices", 30)
    CACHE_TTL["test_short"] = 0  # Expire immediately
    cache.set("test_func", {"data": 42}, "test_short", "arg1")
    time.sleep(0.01)
    result = cache.get("test_func", "arg1")
    assert result is None
    CACHE_TTL.pop("test_short", None)


def test_cache_stale_get():
    cache = CIQCache(maxsize=100)
    from ciq_mcp.core.cache import CACHE_TTL
    CACHE_TTL["test_stale"] = 0
    cache.set("test_func", {"data": "stale"}, "test_stale", "arg1")
    time.sleep(0.01)
    # Stale get returns data even when expired (call BEFORE normal get which deletes)
    assert cache.stale_get("test_func", "arg1") == {"data": "stale"}
    # Normal get returns None and deletes entry
    assert cache.get("test_func", "arg1") is None
    CACHE_TTL.pop("test_stale", None)


def test_cache_eviction():
    cache = CIQCache(maxsize=5)
    for i in range(10):
        cache.set("func", f"data_{i}", "static", f"key_{i}")
    assert len(cache._store) <= 5


def test_cache_stats():
    cache = CIQCache(maxsize=100)
    cache.set("f", "data", "static", "k")
    cache.get("f", "k")  # hit
    cache.get("f", "missing")  # miss
    stats = cache.stats()
    assert stats["hits"] == 1
    assert stats["misses"] == 1
