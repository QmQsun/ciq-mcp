"""Market data handlers — prices, capitalization, history metadata."""

import logging
from typing import Optional

from ciq_mcp._mcp_instance import mcp
from ciq_mcp.utils import call_kfinance_async, parse_date, to_enum

from kfinance.client.models.date_and_period_models import Periodicity
from kfinance.domains.capitalizations.capitalization_models import Capitalization
from kfinance.domains.prices.price_tools import (
    get_prices_from_identifiers,
    get_history_metadata_from_identifiers,
)
from kfinance.domains.capitalizations.capitalization_tools import (
    get_capitalizations_from_identifiers,
)

logger = logging.getLogger(__name__)


@mcp.tool()
async def ciq_prices(
    identifiers: list[str],
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    periodicity: str = "day",
    adjusted: bool = True,
) -> str:
    """Get historical OHLCV prices for securities.

    Args:
        identifiers: Ticker symbols, ISINs, CUSIPs, or company_ids.
        start_date: YYYY-MM-DD. Null for latest.
        end_date: YYYY-MM-DD. Null for latest.
        periodicity: "day", "week", "month", or "year".
        adjusted: Whether to adjust for splits/dividends.
    """
    kwargs: dict = dict(identifiers=identifiers, periodicity=to_enum(Periodicity, periodicity), adjusted=adjusted)
    if start_date is not None:
        kwargs["start_date"] = parse_date(start_date)
    if end_date is not None:
        kwargs["end_date"] = parse_date(end_date)

    return await call_kfinance_async(
        "ciq_prices", "prices",
        get_prices_from_identifiers,
        cache_key_parts=(*sorted(identifiers), start_date, end_date, periodicity, adjusted),
        **kwargs,
    )


@mcp.tool()
async def ciq_capitalization(
    identifiers: list[str],
    capitalization: str = "market_cap",
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
) -> str:
    """Get market cap, TEV, or shares outstanding for securities.

    Args:
        identifiers: Ticker symbols, ISINs, CUSIPs, or company_ids.
        capitalization: "market_cap", "tev", or "shares_outstanding".
        start_date: YYYY-MM-DD. Null for latest.
        end_date: YYYY-MM-DD. Null for latest.
    """
    return await call_kfinance_async(
        "ciq_capitalization", "prices",
        get_capitalizations_from_identifiers,
        cache_key_parts=(*sorted(identifiers), capitalization, start_date, end_date),
        identifiers=identifiers,
        capitalization=to_enum(Capitalization, capitalization),
        start_date=parse_date(start_date),
        end_date=parse_date(end_date),
    )


@mcp.tool()
async def ciq_history_metadata(identifiers: list[str]) -> str:
    """Get trading metadata: currency, exchange, instrument type, first trade date.

    Args:
        identifiers: Ticker symbols, ISINs, CUSIPs, or company_ids.
    """
    return await call_kfinance_async(
        "ciq_history_metadata", "static",
        get_history_metadata_from_identifiers,
        cache_key_parts=tuple(sorted(identifiers)),
        identifiers=identifiers,
    )
