"""Shared fixtures for CIQ MCP tests."""

from unittest.mock import MagicMock, patch

import pytest


@pytest.fixture
def mock_kfinance_client():
    """Create a mock kFinance client."""
    client = MagicMock()
    # Company
    client.get_info_from_identifiers.return_value = {
        "AAPL": {"company_name": "Apple Inc.", "simple_industry": "Technology"}
    }
    client.get_company_summary_from_identifiers.return_value = {
        "AAPL": {"summary": "Apple Inc. designs and sells consumer electronics."}
    }
    # Prices
    client.get_prices_from_identifiers.return_value = {
        "AAPL": [{"date": "2024-01-02", "open": 185.0, "close": 186.5, "volume": 50000000}]
    }
    # Financials
    client.get_financial_statement_from_identifiers.return_value = {
        "AAPL": {"revenue": 383285000000, "net_income": 96995000000}
    }
    # Estimates
    client.get_consensus_estimates_from_identifiers.return_value = {
        "AAPL": {"eps_mean": 6.58, "revenue_mean": 410000000000}
    }
    # Earnings
    client.get_latest_earnings_from_identifiers.return_value = {
        "AAPL": {"key_dev_id": 12345, "datetime": "2024-10-31T21:00:00Z"}
    }
    client.get_transcript_from_key_dev_id.return_value = "Earnings call transcript..."
    # Utilities
    client.get_latest.return_value = {"current_date": "2026-04-02", "latest_annual_year": 2025}
    client.get_n_quarters_ago.return_value = {"year": 2025, "quarter": 4}
    client.get_cusip_from_identifiers.return_value = {"AAPL": "037833100"}
    client.get_isin_from_identifiers.return_value = {"AAPL": "US0378331005"}
    return client


@pytest.fixture(autouse=True)
def mock_session(mock_kfinance_client):
    """Auto-mock the KenshoSession to avoid real API calls."""
    with patch("ciq_mcp.core.session.KenshoSession") as MockSession:  # noqa: N806
        instance = MagicMock()
        instance.client = mock_kfinance_client
        instance._auth_method = "test"
        instance._client = mock_kfinance_client
        MockSession.get.return_value = instance
        MockSession.health_check.return_value = {
            "initialized": True, "auth_method": "test", "client_ready": True
        }
        yield MockSession
