"""Utility handlers — latest dates, quarter lookups, identifiers, metrics."""

import json
import logging

from ciq_mcp._mcp_instance import mcp
from ciq_mcp.core.cache import get_cache
from ciq_mcp.core.metrics import get_metrics
from ciq_mcp.core.session import KenshoSession
from ciq_mcp.utils import call_kfinance_async

from kfinance.domains.cusip_and_isin.cusip_and_isin_tools import (
    get_cusip_or_isin_from_identifiers,
)

logger = logging.getLogger(__name__)


@mcp.tool()
def ciq_get_latest(use_local_timezone: bool = True) -> str:
    """Get the latest annual reporting year, latest quarterly reporting quarter/year, and current date.

    Args:
        use_local_timezone: Whether to use local timezone.
    """
    client = KenshoSession.get().client
    result = client.get_latest(use_local_timezone=use_local_timezone)
    if hasattr(result, "model_dump"):
        return json.dumps(result.model_dump(mode="json"), indent=2, default=str)
    if hasattr(result, "_asdict"):
        return json.dumps(result._asdict(), indent=2, default=str)
    return json.dumps({"result": str(result)}, indent=2, default=str)


@mcp.tool()
def ciq_n_quarters_ago(n: int) -> str:
    """Get the year and quarter corresponding to N quarters before the current quarter.

    Args:
        n: Number of quarters before the current quarter.
    """
    client = KenshoSession.get().client
    result = client.get_n_quarters_ago(n)
    if hasattr(result, "model_dump"):
        return json.dumps(result.model_dump(mode="json"), indent=2, default=str)
    if hasattr(result, "_asdict"):
        return json.dumps(result._asdict(), indent=2, default=str)
    return json.dumps({"result": str(result)}, indent=2, default=str)


@mcp.tool()
async def ciq_cusip(identifiers: list[str]) -> str:
    """Get CUSIPs for identifiers.

    Args:
        identifiers: Ticker symbols, ISINs, or company_ids.
    """
    return await call_kfinance_async(
        "ciq_cusip", "identifiers",
        get_cusip_or_isin_from_identifiers,
        cache_key_parts=(*sorted(identifiers), "cusip"),
        identifiers=identifiers,
        cusip_or_isin="cusip",
    )


@mcp.tool()
async def ciq_isin(identifiers: list[str]) -> str:
    """Get ISINs for identifiers.

    Args:
        identifiers: Ticker symbols, CUSIPs, or company_ids.
    """
    return await call_kfinance_async(
        "ciq_isin", "identifiers",
        get_cusip_or_isin_from_identifiers,
        cache_key_parts=(*sorted(identifiers), "isin"),
        identifiers=identifiers,
        cusip_or_isin="isin",
    )


@mcp.tool()
def ciq_metrics() -> str:
    """Get CIQ MCP server metrics: uptime, tool call counts, latency, cache stats."""
    metrics = get_metrics()
    cache = get_cache()
    data = {
        **metrics.snapshot(),
        "cache": cache.stats(),
        "session": KenshoSession.health_check(),
    }
    return json.dumps(data, indent=2, default=str)
