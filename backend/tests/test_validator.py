import pytest
from app.core.validator import validate_content

def test_validate_content_success():
    assert validate_content("Hello Threads!") is True

def test_validate_content_too_long():
    long_content = "a" * 501
    assert validate_content(long_content) is False

def test_validate_content_empty():
    assert validate_content("") is False

def test_validate_content_spam():
    assert validate_content("This is a spam message with buy-now-link") is False
