"""Estimates handlers — consensus, target price, guidance, recommendations."""

import logging
from typing import Optional

from ciq_mcp._mcp_instance import mcp
from ciq_mcp.utils import call_kfinance_async, build_kwargs, to_enum

from kfinance.client.models.date_and_period_models import EstimatePeriodType, EstimateType
from kfinance.domains.estimates.estimates_tools import (
    get_estimates_from_identifiers,
    get_consensus_target_price_from_identifiers,
    get_analyst_recommendations_from_identifiers,
)

logger = logging.getLogger(__name__)


@mcp.tool()
async def ciq_consensus_estimates(
    identifiers: list[str],
    estimate_type: str = "consensus",
    period_type: Optional[str] = None,
    fiscal_start_year: Optional[int] = None,
    fiscal_end_year: Optional[int] = None,
    fiscal_start_quarter: Optional[int] = None,
    fiscal_end_quarter: Optional[int] = None,
    num_periods_forward: Optional[int] = None,
    num_periods_backward: Optional[int] = None,
) -> str:
    """Get consensus analyst estimates (EPS, Revenue, EBITDA, etc.) with high/low/mean/median.

    Args:
        identifiers: Ticker symbols, ISINs, CUSIPs, or company_ids.
        estimate_type: "consensus" or "guidance".
        period_type: "annual", "quarterly", or "semi_annual".
        fiscal_start_year: Starting fiscal year.
        fiscal_end_year: Ending fiscal year.
        fiscal_start_quarter: Starting quarter (1-4).
        fiscal_end_quarter: Ending quarter (1-4).
        num_periods_forward: Periods forward from today (0-99).
        num_periods_backward: Periods backward from today (0-99).
    """
    kwargs = build_kwargs(
        identifiers=identifiers,
        estimate_type=to_enum(EstimateType, estimate_type),
        period_type=to_enum(EstimatePeriodType, period_type),
        fiscal_start_year=fiscal_start_year,
        fiscal_end_year=fiscal_end_year,
        fiscal_start_quarter=fiscal_start_quarter,
        fiscal_end_quarter=fiscal_end_quarter,
        num_periods_forward=num_periods_forward,
        num_periods_backward=num_periods_backward,
    )
    return await call_kfinance_async(
        "ciq_consensus_estimates", "estimates",
        get_estimates_from_identifiers,
        cache_key_parts=tuple(sorted(kwargs.items())),
        **kwargs,
    )


@mcp.tool()
async def ciq_target_price(identifiers: list[str]) -> str:
    """Get consensus analyst target prices including high, low, mean, and median.

    Args:
        identifiers: Ticker symbols, ISINs, CUSIPs, or company_ids.
    """
    return await call_kfinance_async(
        "ciq_target_price", "estimates",
        get_consensus_target_price_from_identifiers,
        cache_key_parts=tuple(sorted(identifiers)),
        identifiers=identifiers,
    )


@mcp.tool()
async def ciq_guidance(
    identifiers: list[str],
    period_type: Optional[str] = None,
    fiscal_start_year: Optional[int] = None,
    fiscal_end_year: Optional[int] = None,
    fiscal_start_quarter: Optional[int] = None,
    fiscal_end_quarter: Optional[int] = None,
    num_periods_forward: Optional[int] = None,
    num_periods_backward: Optional[int] = None,
) -> str:
    """Get company-issued financial guidance for future periods.

    Args:
        identifiers: Ticker symbols, ISINs, CUSIPs, or company_ids.
        period_type: "annual", "quarterly", or "semi_annual".
        fiscal_start_year: Starting fiscal year.
        fiscal_end_year: Ending fiscal year.
        fiscal_start_quarter: Starting quarter (1-4).
        fiscal_end_quarter: Ending quarter (1-4).
        num_periods_forward: Periods forward (0-99).
        num_periods_backward: Periods backward (0-99).
    """
    kwargs = build_kwargs(
        identifiers=identifiers,
        estimate_type=to_enum(EstimateType, "guidance"),
        period_type=to_enum(EstimatePeriodType, period_type),
        fiscal_start_year=fiscal_start_year,
        fiscal_end_year=fiscal_end_year,
        fiscal_start_quarter=fiscal_start_quarter,
        fiscal_end_quarter=fiscal_end_quarter,
        num_periods_forward=num_periods_forward,
        num_periods_backward=num_periods_backward,
    )
    return await call_kfinance_async(
        "ciq_guidance", "estimates",
        get_estimates_from_identifiers,
        cache_key_parts=tuple(sorted(kwargs.items())),
        **kwargs,
    )


@mcp.tool()
async def ciq_analyst_recommendations(identifiers: list[str]) -> str:
    """Get current consensus analyst recommendation breakdown (buy/hold/sell counts and overall rating).

    Args:
        identifiers: Ticker symbols, ISINs, CUSIPs, or company_ids.
    """
    return await call_kfinance_async(
        "ciq_analyst_recommendations", "estimates",
        get_analyst_recommendations_from_identifiers,
        cache_key_parts=tuple(sorted(identifiers)),
        identifiers=identifiers,
    )
