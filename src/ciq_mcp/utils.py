"""Shared utilities for CIQ MCP."""

import logging
import time
from collections.abc import Callable, Coroutine
from typing import Any

from .core.cache import get_cache
from .core.metrics import get_metrics
from .core.session import KenshoSession
from .core.throttle import RequestThrottle
from .formatters import format_response, truncate_response  # noqa: F401

logger = logging.getLogger(__name__)


def timed_tool_call(
    tool_name: str,
    func: Callable[..., Any],
    *args: Any,
    **kwargs: Any,
) -> Any:
    """Execute a handler function with metrics instrumentation and throttle check."""
    throttle = RequestThrottle.get_instance()
    throttle.check_and_record()

    metrics = get_metrics()
    start = time.time()
    error = False
    try:
        result = func(*args, **kwargs)
        return result
    except Exception:
        error = True
        raise
    finally:
        latency_ms = (time.time() - start) * 1000
        metrics.record_tool_call(tool_name, latency_ms, error=error)


async def async_timed_tool_call(
    tool_name: str,
    coro: Coroutine[Any, Any, Any],
) -> Any:
    """Execute an async handler coroutine with metrics and throttle."""
    throttle = RequestThrottle.get_instance()
    throttle.check_and_record()

    metrics = get_metrics()
    start = time.time()
    error = False
    try:
        result = await coro
        return result
    except Exception:
        error = True
        raise
    finally:
        latency_ms = (time.time() - start) * 1000
        metrics.record_tool_call(tool_name, latency_ms, error=error)


async def call_kfinance_async(
    tool_name: str,
    cache_cat: str,
    coro_factory: Callable[..., Coroutine[Any, Any, Any]],
    cache_key_parts: tuple[Any, ...] = (),
    **kwargs: Any,
) -> str:
    """Unified async call: throttle → cache check → kfinance call → cache store → format."""
    cache = get_cache()
    cached = cache.get(tool_name, *cache_key_parts)
    if cached is not None:
        return cached

    httpx_client = KenshoSession.get().httpx_client
    result = await async_timed_tool_call(
        tool_name,
        coro_factory(httpx_client=httpx_client, **kwargs),
    )

    # Serialize pydantic models
    if hasattr(result, "model_dump"):
        data = result.model_dump(mode="json")
    elif hasattr(result, "dict"):
        data = result.dict()
    else:
        data = result

    formatted = truncate_response(format_response(data))
    cache.set(tool_name, formatted, cache_cat, *cache_key_parts)
    return formatted


def to_enum(enum_cls: type, value: Any) -> Any:
    """Convert a string to an enum member, or return None if value is None."""
    if value is None:
        return None
    if isinstance(value, enum_cls):
        return value
    return enum_cls[value]


def build_kwargs(**params: Any) -> dict[str, Any]:
    """Build kwargs dict, filtering out None values."""
    return {k: v for k, v in params.items() if v is not None}


def parse_date(date_str: str | None) -> Any:
    """Convert YYYY-MM-DD string to datetime.date, or return None."""
    if date_str is None:
        return None
    from datetime import date
    return date.fromisoformat(date_str)
