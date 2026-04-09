"""Tests for rate limiter."""

import pytest

from ciq_mcp.core.throttle import RequestThrottle, ThrottleExceededError


def test_throttle_allows_requests():
    throttle = RequestThrottle(max_per_minute=10, max_per_hour=100)
    for _ in range(10):
        throttle.check_and_record()


def test_throttle_exceeds_minute_limit():
    throttle = RequestThrottle(max_per_minute=3, max_per_hour=100)
    for _ in range(3):
        throttle.check_and_record()
    with pytest.raises(ThrottleExceededError, match="req/min"):
        throttle.check_and_record()


def test_throttle_remaining():
    throttle = RequestThrottle(max_per_minute=10, max_per_hour=100)
    throttle.check_and_record()
    remaining = throttle.remaining
    assert remaining["minute"] == 9
    assert remaining["hour"] == 99
