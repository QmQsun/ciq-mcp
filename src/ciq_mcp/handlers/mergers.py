"""M&A handlers — transactions, details, advisors."""

import logging

from kfinance.domains.mergers_and_acquisitions.merger_and_acquisition_tools import (
    get_advisors_for_company_in_transaction_from_identifier,
    get_merger_info_from_transaction_id,
    get_mergers_from_identifiers,
)

from ciq_mcp._mcp_instance import mcp
from ciq_mcp.utils import call_kfinance_async

logger = logging.getLogger(__name__)


@mcp.tool()
async def ciq_mergers(identifiers: list[str]) -> str:
    """Get all M&A transactions involving specified companies.

    Returns transactions categorized by role: target, buyer, or seller.
    Includes transaction_id, title, and closed_date.

    Args:
        identifiers: Ticker symbols, ISINs, CUSIPs, or company_ids.
    """
    return await call_kfinance_async(
        "ciq_mergers", "mergers",
        get_mergers_from_identifiers,
        cache_key_parts=tuple(sorted(identifiers)),
        identifiers=identifiers,
    )


@mcp.tool()
async def ciq_merger_info(transaction_id: int) -> str:
    """Get detailed information about a specific M&A transaction.

    Includes timeline (announced/closed dates), participants (target, buyers, sellers),
    and financial consideration details.

    Args:
        transaction_id: The transaction ID from ciq_mergers.
    """
    return await call_kfinance_async(
        "ciq_merger_info", "mergers",
        get_merger_info_from_transaction_id,
        cache_key_parts=(transaction_id,),
        transaction_id=transaction_id,
    )


@mcp.tool()
async def ciq_advisors(identifier: str, transaction_id: int) -> str:
    """Get advisory firms for a company in a specific M&A transaction.

    Args:
        identifier: Ticker, ISIN, CUSIP, or company_id of the company.
        transaction_id: The transaction ID from ciq_mergers.
    """
    return await call_kfinance_async(
        "ciq_advisors", "mergers",
        get_advisors_for_company_in_transaction_from_identifier,
        cache_key_parts=(identifier, transaction_id),
        identifier=identifier,
        transaction_id=transaction_id,
    )
