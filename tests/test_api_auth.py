from jobpilot.api import (
    _valid_bearer_token,
    _within_mcp_rate_limit,
    _request_times,
)


def test_bearer_token_requires_correct_scheme_and_value() -> None:
    assert _valid_bearer_token("Bearer secret-token", "secret-token")
    assert not _valid_bearer_token("Basic secret-token", "secret-token")
    assert not _valid_bearer_token("Bearer wrong", "secret-token")
    assert not _valid_bearer_token(None, "secret-token")


def test_bearer_token_fails_closed_without_configured_secret() -> None:
    assert not _valid_bearer_token("Bearer secret-token", None)


def test_public_mcp_rate_limit_allows_sixty_requests_per_minute() -> None:
    key = "test-public-mcp-limit"
    _request_times.pop(key, None)
    assert all(_within_mcp_rate_limit(key, now=100.0 + i / 100) for i in range(60))
    assert not _within_mcp_rate_limit(key, now=100.7)


def test_public_mcp_rate_limit_resets_after_window() -> None:
    key = "test-public-mcp-reset"
    _request_times.pop(key, None)
    assert all(_within_mcp_rate_limit(key, now=200.0 + i / 100) for i in range(60))
    assert _within_mcp_rate_limit(key, now=261.0)
