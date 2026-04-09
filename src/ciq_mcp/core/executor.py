"""
kFinance API executor — serializes all kFinance calls through a single thread.

FastMCP is async, but kFinance HTTP calls benefit from serialization to avoid
overwhelming the API. Also provides in-flight request deduplication.
"""

import asyncio
import hashlib
import json
import logging
import threading
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from typing import Any

logger = logging.getLogger(__name__)

_executor = ThreadPoolExecutor(max_workers=2, thread_name_prefix="ciq-api")

_inflight: dict[str, asyncio.Task[Any]] = {}
_inflight_lock = threading.Lock()


def _make_dedup_key(func: Callable[..., Any], args: tuple[Any, ...], kwargs: dict[str, Any]) -> str:
    raw = json.dumps(
        {"func": getattr(func, "__name__", str(func)), "args": args, "kwargs": kwargs},
        sort_keys=True,
        default=str,
    )
    return hashlib.md5(raw.encode()).hexdigest()


async def run_ciq(func: Callable[..., Any], *args: Any, **kwargs: Any) -> Any:
    """
    Submit a kFinance API call to the thread pool executor.

    Features:
    - Serialized execution (limited concurrency)
    - In-flight dedup (same query reuses the running Future)
    """
    key = _make_dedup_key(func, args, kwargs)

    with _inflight_lock:
        if key in _inflight:
            logger.debug(f"Dedup hit: reusing in-flight request {key[:8]}")
            return await _inflight[key]

        loop = asyncio.get_running_loop()

        async def _execute() -> Any:
            try:
                return await loop.run_in_executor(
                    _executor, lambda: func(*args, **kwargs)
                )
            finally:
                with _inflight_lock:
                    _inflight.pop(key, None)

        task = asyncio.ensure_future(_execute())
        _inflight[key] = task

    return await task


def shutdown_executor() -> None:
    """Gracefully shut down the executor."""
    _executor.shutdown(wait=True, cancel_futures=False)
    logger.info("CIQ API executor shut down.")
