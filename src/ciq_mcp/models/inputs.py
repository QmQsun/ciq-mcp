"""Pydantic input models for all CIQ MCP tools."""


from pydantic import BaseModel, Field

from .enums import (
    BusinessRelationship,
    CalendarType,
    CapitalizationType,
    CompetitorSource,
    EstimatePeriodType,
    FundingRole,
    PeriodType,
    SegmentType,
    SortOrder,
    StatementType,
)

# ── Company ──────────────────────────────────────────────────────────────────

class IdentifiersInput(BaseModel):
    """Base input with identifiers list."""
    identifiers: list[str] = Field(..., min_length=1, description="Ticker symbols, ISINs, CUSIPs, or company_ids")


class CompetitorsInput(IdentifiersInput):
    competitor_source: CompetitorSource = CompetitorSource.ALL


class BusinessRelationshipInput(IdentifiersInput):
    business_relationship: BusinessRelationship


# ── Market Data ──────────────────────────────────────────────────────────────

class PricesInput(IdentifiersInput):
    start_date: str | None = Field(None, description="YYYY-MM-DD. Null for latest.")
    end_date: str | None = Field(None, description="YYYY-MM-DD. Null for latest.")
    periodicity: str = Field("day", description="day, week, month, year")
    adjusted: bool = True


class CapitalizationInput(IdentifiersInput):
    capitalization: CapitalizationType
    start_date: str | None = None
    end_date: str | None = None


# ── Financials ───────────────────────────────────────────────────────────────

class FinancialStatementInput(IdentifiersInput):
    statement: StatementType
    period_type: PeriodType | None = None
    calendar_type: CalendarType | None = None
    start_year: int | None = None
    end_year: int | None = None
    start_quarter: int | None = Field(None, ge=1, le=4)
    end_quarter: int | None = Field(None, ge=1, le=4)
    num_periods: int | None = Field(None, ge=1, le=99)
    num_periods_back: int | None = Field(None, ge=0, le=99)


class FinancialLineItemInput(IdentifiersInput):
    line_item: str = Field(..., description="Financial line item name (e.g., revenue, ebitda, net_income)")
    period_type: PeriodType | None = None
    calendar_type: CalendarType | None = None
    start_year: int | None = None
    end_year: int | None = None
    start_quarter: int | None = Field(None, ge=1, le=4)
    end_quarter: int | None = Field(None, ge=1, le=4)
    num_periods: int | None = Field(None, ge=1, le=99)
    num_periods_back: int | None = Field(None, ge=0, le=99)


class SegmentsInput(IdentifiersInput):
    segment_type: SegmentType
    period_type: PeriodType | None = None
    calendar_type: CalendarType | None = None
    start_year: int | None = None
    end_year: int | None = None
    start_quarter: int | None = Field(None, ge=1, le=4)
    end_quarter: int | None = Field(None, ge=1, le=4)
    num_periods: int | None = Field(None, ge=1, le=99)
    num_periods_back: int | None = Field(None, ge=0, le=99)


# ── Estimates ────────────────────────────────────────────────────────────────

class ConsensusEstimatesInput(IdentifiersInput):
    period_type: EstimatePeriodType | None = None
    fiscal_start_year: int | None = None
    fiscal_end_year: int | None = None
    fiscal_start_quarter: int | None = Field(None, ge=1, le=4)
    fiscal_end_quarter: int | None = Field(None, ge=1, le=4)
    num_periods_forward: int | None = Field(None, ge=0, le=99)
    num_periods_backward: int | None = Field(None, ge=0, le=99)


class GuidanceInput(IdentifiersInput):
    period_type: EstimatePeriodType | None = None
    fiscal_start_year: int | None = None
    fiscal_end_year: int | None = None
    fiscal_start_quarter: int | None = Field(None, ge=1, le=4)
    fiscal_end_quarter: int | None = Field(None, ge=1, le=4)
    num_periods_forward: int | None = Field(None, ge=0, le=99)
    num_periods_backward: int | None = Field(None, ge=0, le=99)


# ── Earnings ─────────────────────────────────────────────────────────────────

class TranscriptInput(BaseModel):
    key_dev_id: int = Field(..., description="The key_dev_id for the earnings call")


# ── Mergers ──────────────────────────────────────────────────────────────────

class MergerInfoInput(BaseModel):
    transaction_id: int = Field(..., description="The transaction ID")


class AdvisorsInput(BaseModel):
    identifier: str = Field(..., description="Ticker, ISIN, CUSIP, or company_id")
    transaction_id: int = Field(..., description="The merger transaction ID")


# ── Funding ──────────────────────────────────────────────────────────────────

class FundingRoundsInput(IdentifiersInput):
    role: FundingRole
    start_date: str | None = None
    end_date: str | None = None
    limit: int | None = None
    sort_order: SortOrder = SortOrder.DESC


class FundingRoundInfoInput(BaseModel):
    transaction_ids: list[int] = Field(..., min_length=1, description="List of transaction IDs")


# ── Utilities ────────────────────────────────────────────────────────────────

class NQuartersAgoInput(BaseModel):
    n: int = Field(..., description="Number of quarters before the current quarter")


class LatestInput(BaseModel):
    use_local_timezone: bool = True
