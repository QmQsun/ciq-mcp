"""Tests for metrics."""

from ciq_mcp.core.metrics import MetricsRegistry


def test_counter():
    m = MetricsRegistry()
    m.record_tool_call("test_tool", 100.0)
    m.record_tool_call("test_tool", 200.0, error=True)
    snap = m.snapshot()
    assert snap["tool_calls"]["total"] == 2
    assert snap["tool_calls"]["errors"] == 1
    assert snap["tool_calls"]["per_tool"]["test_tool"] == 2


def test_histogram():
    m = MetricsRegistry()
    for i in range(10):
        m.record_api_call(float(i * 10))
    snap = m.snapshot()
    assert snap["api"]["total"] == 10
    assert snap["api"]["latency_ms"]["count"] == 10
    assert snap["api"]["latency_ms"]["min"] == 0.0
