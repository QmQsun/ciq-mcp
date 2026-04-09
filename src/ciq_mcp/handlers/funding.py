"""Funding handlers — summary, rounds, round details."""

import logging
from typing import Optional

from ciq_mcp._mcp_instance import mcp
from ciq_mcp.utils import call_kfinance_async, build_kwargs, parse_date, to_enum

from kfinance.domains.rounds_of_funding.rounds_of_funding_models import RoundsOfFundingRole
from kfinance.domains.rounds_of_funding.rounds_of_funding_tools import (
    get_funding_summary_from_identifiers,
    get_rounds_of_funding_from_identifiers,
    get_rounds_of_funding_info_from_transaction_ids,
)

logger = logging.getLogger(__name__)


@mcp.tool()
async def ciq_funding_summary(identifiers: list[str]) -> str:
    """Get aggregate funding statistics: total capital raised, round counts, first/most recent dates.

    For individual round details, use ciq_funding_rounds instead.

    Args:
        identifiers: Ticker symbols, ISINs, CUSIPs, or company_ids.
    """
    return await call_kfinance_async(
        "ciq_funding_summary", "funding",
        get_funding_summary_from_identifiers,
        cache_key_parts=tuple(sorted(identifiers)),
        identifiers=identifiers,
    )


@mcp.tool()
async def ciq_funding_rounds(
    identifiers: list[str],
    role: str = "company_raising_funds",
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    limit: Optional[int] = None,
    sort_order: str = "desc",
) -> str:
    """Get funding round overviews: transaction IDs, types, dates.

    Use ciq_funding_round_info with transaction_ids for detailed data.

    Args:
        identifiers: Ticker symbols, ISINs, CUSIPs, or company_ids.
        role: "company_raising_funds" or "company_investing_in_round_of_funding".
        start_date: YYYY-MM-DD filter.
        end_date: YYYY-MM-DD filter.
        limit: Max rounds to return.
        sort_order: "desc" (newest first) or "asc" (oldest first).
    """
    kwargs = build_kwargs(
        identifiers=identifiers,
        role=to_enum(RoundsOfFundingRole, role),
        start_date=parse_date(start_date),
        end_date=parse_date(end_date),
        limit=limit,
        sort_order=sort_order,
    )
    return await call_kfinance_async(
        "ciq_funding_rounds", "funding",
        get_rounds_of_funding_from_identifiers,
        cache_key_parts=tuple(sorted(kwargs.items())),
        **kwargs,
    )


@mcp.tool()
async def ciq_funding_round_info(transaction_ids: list[int]) -> str:
    """Get detailed funding round data: valuations, advisors, board seats, security terms.

    Args:
        transaction_ids: List of transaction IDs from ciq_funding_rounds.
    """
    return await call_kfinance_async(
        "ciq_funding_round_info", "funding",
        get_rounds_of_funding_info_from_transaction_ids,
        cache_key_parts=tuple(sorted(transaction_ids)),
        transaction_ids=transaction_ids,
    )
