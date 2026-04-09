"""
TTL-based cache with data-type-aware expiration and LRU eviction.

Cache keys are built from (function_name, args, kwargs).
"""

import hashlib
import json
import logging
import time
from dataclasses import dataclass
from typing import Any

logger = logging.getLogger(__name__)

CACHE_TTL: dict[str, int] = {
    "prices": 30,
    "company_info": 86400,
    "financials": 604800,
    "estimates": 14400,
    "earnings": 86400,
    "transcripts": 604800,
    "mergers": 86400,
    "funding": 86400,
    "relationships": 86400,
    "identifiers": 86400,
    "static": 86400,
}


@dataclass
class CacheEntry:
    data: Any
    timestamp: float
    ttl: float
    last_access: float = 0.0

    def __post_init__(self) -> None:
        if self.last_access == 0.0:
            self.last_access = self.timestamp


class CIQCache:
    """In-memory TTL cache with maxsize and LRU eviction."""

    def __init__(self, maxsize: int = 2000):
        self._store: dict[str, CacheEntry] = {}
        self._hits: int = 0
        self._misses: int = 0
        self._evictions: int = 0
        self._maxsize: int = maxsize

    def _make_key(self, func_name: str, *args: Any, **kwargs: Any) -> str:
        raw = json.dumps(
            {"func": func_name, "args": args, "kwargs": kwargs},
            sort_keys=True,
            default=str,
        )
        return hashlib.md5(raw.encode()).hexdigest()

    def get(self, func_name: str, *args: Any, **kwargs: Any) -> Any | None:
        key = self._make_key(func_name, *args, **kwargs)
        entry = self._store.get(key)
        if entry is None:
            self._misses += 1
            return None
        if time.time() - entry.timestamp > entry.ttl:
            del self._store[key]
            self._misses += 1
            return None
        self._hits += 1
        entry.last_access = time.time()
        return entry.data

    def stale_get(self, func_name: str, *args: Any, **kwargs: Any) -> Any | None:
        """Return data even if expired (stale-while-error fallback)."""
        key = self._make_key(func_name, *args, **kwargs)
        entry = self._store.get(key)
        return entry.data if entry is not None else None

    def set(
        self, func_name: str, data: Any, category: str, *args: Any, **kwargs: Any
    ) -> None:
        key = self._make_key(func_name, *args, **kwargs)
        ttl = CACHE_TTL.get(category, 300)
        self._store[key] = CacheEntry(data=data, timestamp=time.time(), ttl=ttl)
        self._evict_if_needed()

    def _evict_if_needed(self) -> None:
        if len(self._store) <= self._maxsize:
            return
        evict_count = max(1, len(self._store) // 5)
        sorted_keys = sorted(
            self._store, key=lambda k: self._store[k].last_access
        )
        for key in sorted_keys[:evict_count]:
            del self._store[key]
            self._evictions += 1

    def clear(self) -> None:
        self._store.clear()

    def stats(self) -> dict[str, Any]:
        total = self._hits + self._misses
        return {
            "entries": len(self._store),
            "maxsize": self._maxsize,
            "hits": self._hits,
            "misses": self._misses,
            "evictions": self._evictions,
            "hit_rate": f"{self._hits / total * 100:.1f}%" if total > 0 else "N/A",
        }


_cache: CIQCache | None = None


def get_cache() -> CIQCache:
    global _cache
    if _cache is None:
        try:
            from .config import get_config
            cfg = get_config()
            _cache = CIQCache(maxsize=cfg.cache_maxsize)
            CACHE_TTL.update(cfg.get_cache_ttl_map())
        except Exception:
            _cache = CIQCache()
    return _cache
