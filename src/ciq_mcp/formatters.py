"""Response formatting helpers for CIQ MCP."""

import json
from typing import Any


def format_response(data: Any, fmt: str = "json") -> str:
    """Format response data as JSON or Markdown."""
    if fmt == "markdown":
        return _to_markdown(data)
    return json.dumps(data, indent=2, default=str, ensure_ascii=False)


def _to_markdown(data: Any) -> str:
    """Convert structured data to Markdown table(s)."""
    if isinstance(data, str):
        return data

    if isinstance(data, dict):
        # Single dict — key/value table
        if not data:
            return "_No data available._"
        # Check if it's a nested dict of company results
        if all(isinstance(v, (dict, list)) for v in data.values()):
            parts = []
            for key, val in data.items():
                parts.append(f"### {key}\n")
                parts.append(_to_markdown(val))
                parts.append("")
            return "\n".join(parts)
        # Simple key-value
        lines = ["| Field | Value |", "| --- | --- |"]
        for k, v in data.items():
            lines.append(f"| {k} | {_fmt_value(v)} |")
        return "\n".join(lines)

    if isinstance(data, list):
        if not data:
            return "_No data available._"
        if isinstance(data[0], dict):
            return _list_of_dicts_to_table(data)
        return "\n".join(f"- {_fmt_value(item)}" for item in data)

    return str(data)


def _list_of_dicts_to_table(rows: list[dict[str, Any]]) -> str:
    """Convert list of dicts to Markdown table."""
    if not rows:
        return "_No data._"

    # Collect all keys preserving order
    keys: list[str] = []
    seen: set[str] = set()
    for row in rows:
        for k in row:
            if k not in seen:
                keys.append(k)
                seen.add(k)

    header = "| " + " | ".join(keys) + " |"
    sep = "| " + " | ".join("---" for _ in keys) + " |"
    lines = [header, sep]

    for row in rows[:200]:  # Cap at 200 rows
        vals = [_fmt_value(row.get(k, "")) for k in keys]
        lines.append("| " + " | ".join(vals) + " |")

    if len(rows) > 200:
        lines.append(f"\n_...and {len(rows) - 200} more rows (truncated)._")

    return "\n".join(lines)


def _fmt_value(v: Any) -> str:
    """Format a single value for Markdown display."""
    if v is None:
        return ""
    if isinstance(v, float):
        if abs(v) >= 1e9:
            return f"{v / 1e9:.2f}B"
        if abs(v) >= 1e6:
            return f"{v / 1e6:.2f}M"
        if abs(v) >= 1e3:
            return f"{v / 1e3:.2f}K"
        return f"{v:.4f}" if abs(v) < 1 else f"{v:.2f}"
    if isinstance(v, (list, dict)):
        return json.dumps(v, default=str, ensure_ascii=False)
    return str(v)


def truncate_response(text: str, max_chars: int = 50000) -> str:
    """Truncate response if too long."""
    if len(text) <= max_chars:
        return text
    return text[:max_chars] + f"\n\n_...response truncated at {max_chars} characters._"
