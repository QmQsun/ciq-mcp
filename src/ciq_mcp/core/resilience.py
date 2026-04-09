"""
CIQ API resilience layer — timeout, retry, and stale-cache fallback.
"""

import logging
import time
from collections.abc import Callable
from concurrent.futures import TimeoutError as FuturesTimeoutError
from typing import Any

from .cache import get_cache
from .executor import _executor

logger = logging.getLogger(__name__)


class CIQAPIError(Exception):
    """Raised on kFinance API errors."""

    def __init__(self, message: str, status_code: int | None = None):
        super().__init__(message)
        self.status_code = status_code


def ciq_call_with_resilience(
    func: Callable[..., Any],
    *args: Any,
    timeout: float = 30.0,
    retries: int = 2,
    backoff: float = 1.0,
    cache_category: str | None = None,
    cache_key_args: tuple[Any, ...] = (),
    **kwargs: Any,
) -> Any:
    """
    Execute a kFinance API call with timeout, retry, and stale-cache fallback.

    Returns:
        The kFinance API result.

    Raises:
        CIQAPIError: On API errors after all retries.
        TimeoutError: If all retries time out.
    """
    last_error: Exception | None = None

    for attempt in range(1, retries + 1):
        try:
            future = _executor.submit(func, *args, **kwargs)
            result = future.result(timeout=timeout)
            return result

        except FuturesTimeoutError:
            last_error = TimeoutError(f"kFinance API call timed out after {timeout}s")
            logger.warning(f"Timeout on attempt {attempt}/{retries}")

        except Exception as e:
            last_error = e
            logger.warning(f"API error on attempt {attempt}/{retries}: {e}")

        if attempt < retries:
            wait = backoff * (2 ** (attempt - 1))
            time.sleep(wait)

    # All retries exhausted — try stale cache fallback
    if cache_category and cache_key_args:
        cache = get_cache()
        stale = cache.stale_get(cache_category, *cache_key_args)
        if stale is not None:
            logger.warning(
                f"All retries exhausted. Returning stale cached data for {cache_category}"
            )
            return stale

    if last_error:
        raise last_error
    raise RuntimeError("kFinance API call failed with no error details")
