"""Financial data handlers — statements, line items, segments."""

import logging
from typing import Optional

from ciq_mcp._mcp_instance import mcp
from ciq_mcp.utils import call_kfinance_async, build_kwargs, to_enum

from kfinance.client.models.date_and_period_models import PeriodType
from kfinance.domains.line_items.line_item_models import CalendarType
from kfinance.domains.statements.statement_models import StatementType
from kfinance.domains.segments.segment_models import SegmentType
from kfinance.domains.statements.statement_tools import (
    get_financial_statement_from_identifiers,
)
from kfinance.domains.line_items.line_item_tools import (
    get_financial_line_item_from_identifiers,
)
from kfinance.domains.segments.segment_tools import (
    get_segments_from_identifiers,
)

logger = logging.getLogger(__name__)


@mcp.tool()
async def ciq_financial_statement(
    identifiers: list[str],
    statement: str = "income_statement",
    period_type: Optional[str] = None,
    calendar_type: Optional[str] = None,
    start_year: Optional[int] = None,
    end_year: Optional[int] = None,
    start_quarter: Optional[int] = None,
    end_quarter: Optional[int] = None,
    num_periods: Optional[int] = None,
    num_periods_back: Optional[int] = None,
) -> str:
    """Get financial statements (balance sheet, income statement, or cashflow).

    Args:
        identifiers: Ticker symbols, ISINs, CUSIPs, or company_ids.
        statement: "balance_sheet", "income_statement", or "cashflow".
        period_type: "annual", "quarterly", "ltm", or "ytd".
        calendar_type: "fiscal" or "calendar".
        start_year: Starting year for date range.
        end_year: Ending year for date range.
        start_quarter: Starting quarter (1-4).
        end_quarter: Ending quarter (1-4).
        num_periods: Number of periods to retrieve (1-99).
        num_periods_back: End period as number of periods back (0-99).
    """
    kwargs = build_kwargs(
        identifiers=identifiers,
        statement=to_enum(StatementType, statement),
        period_type=to_enum(PeriodType, period_type),
        calendar_type=to_enum(CalendarType, calendar_type),
        start_year=start_year,
        end_year=end_year,
        start_quarter=start_quarter,
        end_quarter=end_quarter,
        num_periods=num_periods,
        num_periods_back=num_periods_back,
    )
    return await call_kfinance_async(
        "ciq_financial_statement", "financials",
        get_financial_statement_from_identifiers,
        cache_key_parts=tuple(sorted(kwargs.items())),
        **kwargs,
    )


@mcp.tool()
async def ciq_financial_line_item(
    identifiers: list[str],
    line_item: str,
    period_type: Optional[str] = None,
    calendar_type: Optional[str] = None,
    start_year: Optional[int] = None,
    end_year: Optional[int] = None,
    start_quarter: Optional[int] = None,
    end_quarter: Optional[int] = None,
    num_periods: Optional[int] = None,
    num_periods_back: Optional[int] = None,
) -> str:
    """Get a specific financial line item (revenue, ebitda, net_income, etc.).

    Args:
        identifiers: Ticker symbols, ISINs, CUSIPs, or company_ids.
        line_item: The line item name (e.g., "revenue", "ebitda", "net_income", "total_debt").
        period_type: "annual", "quarterly", "ltm", or "ytd".
        calendar_type: "fiscal" or "calendar".
        start_year: Starting year.
        end_year: Ending year.
        start_quarter: Starting quarter (1-4).
        end_quarter: Ending quarter (1-4).
        num_periods: Number of periods (1-99).
        num_periods_back: Periods back from today (0-99).
    """
    kwargs = build_kwargs(
        identifiers=identifiers,
        line_item=line_item,
        period_type=to_enum(PeriodType, period_type),
        calendar_type=to_enum(CalendarType, calendar_type),
        start_year=start_year,
        end_year=end_year,
        start_quarter=start_quarter,
        end_quarter=end_quarter,
        num_periods=num_periods,
        num_periods_back=num_periods_back,
    )
    return await call_kfinance_async(
        "ciq_financial_line_item", "financials",
        get_financial_line_item_from_identifiers,
        cache_key_parts=tuple(sorted(kwargs.items())),
        **kwargs,
    )


@mcp.tool()
async def ciq_segments(
    identifiers: list[str],
    segment_type: str = "business",
    period_type: Optional[str] = None,
    calendar_type: Optional[str] = None,
    start_year: Optional[int] = None,
    end_year: Optional[int] = None,
    start_quarter: Optional[int] = None,
    end_quarter: Optional[int] = None,
    num_periods: Optional[int] = None,
    num_periods_back: Optional[int] = None,
) -> str:
    """Get business or geographic segments for companies.

    Args:
        identifiers: Ticker symbols, ISINs, CUSIPs, or company_ids.
        segment_type: "business" or "geographic".
        period_type: "annual", "quarterly", "ltm", or "ytd".
        calendar_type: "fiscal" or "calendar".
        start_year: Starting year.
        end_year: Ending year.
        start_quarter: Starting quarter (1-4).
        end_quarter: Ending quarter (1-4).
        num_periods: Number of periods (1-99).
        num_periods_back: Periods back from today (0-99).
    """
    kwargs = build_kwargs(
        identifiers=identifiers,
        segment_type=to_enum(SegmentType, segment_type),
        period_type=to_enum(PeriodType, period_type),
        calendar_type=to_enum(CalendarType, calendar_type),
        start_year=start_year,
        end_year=end_year,
        start_quarter=start_quarter,
        end_quarter=end_quarter,
        num_periods=num_periods,
        num_periods_back=num_periods_back,
    )
    return await call_kfinance_async(
        "ciq_segments", "financials",
        get_segments_from_identifiers,
        cache_key_parts=tuple(sorted(kwargs.items())),
        **kwargs,
    )
