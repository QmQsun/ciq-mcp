"""Tests for formatters."""

import json

from ciq_mcp.formatters import format_response, truncate_response


def test_format_json():
    data = {"key": "value"}
    result = format_response(data, "json")
    parsed = json.loads(result)
    assert parsed["key"] == "value"


def test_format_markdown_dict():
    data = {"name": "Apple", "sector": "Technology"}
    result = format_response(data, "markdown")
    assert "| Field | Value |" in result
    assert "Apple" in result


def test_format_markdown_list_of_dicts():
    data = [
        {"ticker": "AAPL", "price": 185.0},
        {"ticker": "MSFT", "price": 420.0},
    ]
    result = format_response(data, "markdown")
    assert "AAPL" in result
    assert "MSFT" in result


def test_format_empty():
    assert "No data" in format_response({}, "markdown")
    assert "No data" in format_response([], "markdown")


def test_truncate():
    long_text = "x" * 100000
    result = truncate_response(long_text, max_chars=1000)
    assert len(result) < 2000
    assert "truncated" in result
