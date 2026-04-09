"""Enum types for CIQ MCP tools."""

from enum import Enum


class ResponseFormat(str, Enum):
    MARKDOWN = "markdown"
    JSON = "json"


class PeriodType(str, Enum):
    ANNUAL = "annual"
    QUARTERLY = "quarterly"
    LTM = "ltm"
    YTD = "ytd"


class EstimatePeriodType(str, Enum):
    ANNUAL = "annual"
    QUARTERLY = "quarterly"
    SEMI_ANNUAL = "semi_annual"


class CalendarType(str, Enum):
    FISCAL = "fiscal"
    CALENDAR = "calendar"


class StatementType(str, Enum):
    BALANCE_SHEET = "balance_sheet"
    INCOME_STATEMENT = "income_statement"
    CASHFLOW = "cashflow"


class SegmentType(str, Enum):
    BUSINESS = "business"
    GEOGRAPHIC = "geographic"


class CapitalizationType(str, Enum):
    MARKET_CAP = "market_cap"
    TEV = "tev"
    SHARES_OUTSTANDING = "shares_outstanding"


class CompetitorSource(str, Enum):
    ALL = "all"
    FILING = "filing"
    KEY_DEV = "key_dev"
    CONTACT = "contact"
    THIRD_PARTY = "third_party"
    SELF_IDENTIFIED = "self_identified"
    NAMED_BY_COMPETITOR = "named_by_competitor"


class BusinessRelationship(str, Enum):
    SUPPLIER = "supplier"
    CUSTOMER = "customer"
    DISTRIBUTOR = "distributor"
    FRANCHISOR = "franchisor"
    FRANCHISEE = "franchisee"
    LANDLORD = "landlord"
    TENANT = "tenant"
    LICENSOR = "licensor"
    LICENSEE = "licensee"
    CREDITOR = "creditor"
    BORROWER = "borrower"
    LESSOR = "lessor"
    LESSEE = "lessee"
    STRATEGIC_ALLIANCE = "strategic_alliance"
    INVESTOR_RELATIONS_FIRM = "investor_relations_firm"
    INVESTOR_RELATIONS_CLIENT = "investor_relations_client"
    TRANSFER_AGENT = "transfer_agent"
    TRANSFER_AGENT_CLIENT = "transfer_agent_client"
    VENDOR = "vendor"
    CLIENT_SERVICES = "client_services"


class FundingRole(str, Enum):
    COMPANY_RAISING_FUNDS = "company_raising_funds"
    COMPANY_INVESTING_IN_ROUND = "company_investing_in_round_of_funding"


class SortOrder(str, Enum):
    ASC = "asc"
    DESC = "desc"
