import pytest
import time
from app.core.rate_limiter import RateLimiter

def test_rate_limiter_allows():
    limiter = RateLimiter(requests_limit=2, window_seconds=10)
    assert limiter.is_allowed("user1") is True
    assert limiter.is_allowed("user1") is True
    assert limiter.is_allowed("user1") is False

def test_rate_limiter_resets():
    limiter = RateLimiter(requests_limit=1, window_seconds=1)
    assert limiter.is_allowed("user2") is True
    assert limiter.is_allowed("user2") is False
    time.sleep(1.1)
    assert limiter.is_allowed("user2") is True
