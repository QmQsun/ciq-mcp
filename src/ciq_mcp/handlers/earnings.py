"""Earnings handlers — calls list, latest, next, transcripts."""

import logging

from kfinance.domains.earnings.earning_tools import (
    get_earnings_from_identifiers,
    get_latest_earnings_from_identifiers,
    get_next_earnings_from_identifiers,
    get_transcript_from_key_dev_id,
)

from ciq_mcp._mcp_instance import mcp
from ciq_mcp.utils import call_kfinance_async

logger = logging.getLogger(__name__)


@mcp.tool()
async def ciq_earnings(identifiers: list[str]) -> str:
    """Get all earnings calls for companies. Returns name, key_dev_id, and datetime.

    Use ciq_transcript with key_dev_id to fetch full transcript text.

    Args:
        identifiers: Ticker symbols, ISINs, CUSIPs, or company_ids.
    """
    return await call_kfinance_async(
        "ciq_earnings", "earnings",
        get_earnings_from_identifiers,
        cache_key_parts=tuple(sorted(identifiers)),
        identifiers=identifiers,
    )


@mcp.tool()
async def ciq_latest_earnings(identifiers: list[str]) -> str:
    """Get the most recent earnings call for companies.

    Args:
        identifiers: Ticker symbols, ISINs, CUSIPs, or company_ids.
    """
    return await call_kfinance_async(
        "ciq_latest_earnings", "earnings",
        get_latest_earnings_from_identifiers,
        cache_key_parts=tuple(sorted(identifiers)),
        identifiers=identifiers,
    )


@mcp.tool()
async def ciq_next_earnings(identifiers: list[str]) -> str:
    """Get the next scheduled earnings call for companies.

    Args:
        identifiers: Ticker symbols, ISINs, CUSIPs, or company_ids.
    """
    return await call_kfinance_async(
        "ciq_next_earnings", "earnings",
        get_next_earnings_from_identifiers,
        cache_key_parts=tuple(sorted(identifiers)),
        identifiers=identifiers,
    )


@mcp.tool()
async def ciq_transcript(key_dev_id: int) -> str:
    """Get the full transcript text for an earnings call by key_dev_id.

    Obtain key_dev_id from ciq_earnings, ciq_latest_earnings, or ciq_next_earnings.

    Args:
        key_dev_id: The unique identifier for the earnings call.
    """
    return await call_kfinance_async(
        "ciq_transcript", "transcripts",
        get_transcript_from_key_dev_id,
        cache_key_parts=(key_dev_id,),
        key_dev_id=key_dev_id,
    )
