"""Input validation utilities for CIQ MCP tools."""

from typing import Any


def validate_identifiers(identifiers: list[str]) -> list[str]:
    """Validate and normalize a list of identifiers."""
    if not identifiers:
        raise ValueError("At least one identifier is required.")
    return [i.strip() for i in identifiers if i.strip()]


def validate_year(year: int | None, field_name: str = "year") -> int | None:
    if year is None:
        return None
    if not (1900 <= year <= 2100):
        raise ValueError(f"{field_name} must be between 1900 and 2100, got {year}")
    return year


def validate_quarter(quarter: int | None, field_name: str = "quarter") -> int | None:
    if quarter is None:
        return None
    if quarter not in (1, 2, 3, 4):
        raise ValueError(f"{field_name} must be 1-4, got {quarter}")
    return quarter


def validate_date(date: str | None) -> str | None:
    """Basic date format validation (YYYY-MM-DD)."""
    if date is None:
        return None
    parts = date.split("-")
    if len(parts) != 3:
        raise ValueError(f"Date must be YYYY-MM-DD format, got {date}")
    return date


def ensure_list(value: Any) -> list[Any]:
    """Ensure value is a list."""
    if isinstance(value, list):
        return value
    return [value]
