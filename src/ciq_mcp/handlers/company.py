"""Company information handlers — info, summary, description, names, competitors."""

import logging

from kfinance.domains.companies.company_tools import (
    get_company_other_names_from_identifiers,
    get_company_summary_or_description_from_identifiers,
    get_info_from_identifiers,
)
from kfinance.domains.competitors.competitor_tools import (
    get_competitors_from_identifiers,
)

from ciq_mcp._mcp_instance import mcp
from ciq_mcp.utils import call_kfinance_async

logger = logging.getLogger(__name__)


@mcp.tool()
async def ciq_company_info(identifiers: list[str]) -> str:
    """Get company information.

    Returns name, status, type, industry, employees, founding date, HQ address, and CIQ company_id.

    Args:
        identifiers: Ticker symbols, ISINs, CUSIPs, or company_ids.
    """
    return await call_kfinance_async(
        "ciq_company_info", "company_info",
        get_info_from_identifiers,
        cache_key_parts=tuple(sorted(identifiers)),
        identifiers=identifiers,
    )


@mcp.tool()
async def ciq_company_summary(identifiers: list[str]) -> str:
    """Get one-paragraph company summary descriptions.

    Includes primary business, products, services, segments, clients, markets, and HQ.

    Args:
        identifiers: Ticker symbols, ISINs, CUSIPs, or company_ids.
    """
    return await call_kfinance_async(
        "ciq_company_summary", "company_info",
        get_company_summary_or_description_from_identifiers,
        cache_key_parts=(*sorted(identifiers), "summary"),
        identifiers=identifiers,
        summary_or_description="summary",
    )


@mcp.tool()
async def ciq_company_description(identifiers: list[str]) -> str:
    """Get detailed multi-section company descriptions.

    Includes business segments, products, competition, history, and significant events.

    Args:
        identifiers: Ticker symbols, ISINs, CUSIPs, or company_ids.
    """
    return await call_kfinance_async(
        "ciq_company_description", "company_info",
        get_company_summary_or_description_from_identifiers,
        cache_key_parts=(*sorted(identifiers), "description"),
        identifiers=identifiers,
        summary_or_description="description",
    )


@mcp.tool()
async def ciq_company_names(identifiers: list[str]) -> str:
    """Get alternate, historical, and native names for companies.

    Args:
        identifiers: Ticker symbols, ISINs, CUSIPs, or company_ids.
    """
    return await call_kfinance_async(
        "ciq_company_names", "company_info",
        get_company_other_names_from_identifiers,
        cache_key_parts=tuple(sorted(identifiers)),
        identifiers=identifiers,
    )


@mcp.tool()
async def ciq_competitors(identifiers: list[str], competitor_source: str = "all") -> str:
    """Get competitors for companies, filtered by source.

    Args:
        identifiers: Ticker symbols, ISINs, CUSIPs, or company_ids.
        competitor_source: Source filter — one of "all", "filing", "key_dev", "contact",
            "third_party", "self_identified", "named_by_competitor".
    """
    return await call_kfinance_async(
        "ciq_competitors", "relationships",
        get_competitors_from_identifiers,
        cache_key_parts=(*sorted(identifiers), competitor_source),
        identifiers=identifiers,
        competitor_source=competitor_source,
    )
