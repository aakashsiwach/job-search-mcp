from jobpilot.api import _valid_bearer_token


def test_bearer_token_requires_correct_scheme_and_value() -> None:
    assert _valid_bearer_token("Bearer secret-token", "secret-token")
    assert not _valid_bearer_token("Basic secret-token", "secret-token")
    assert not _valid_bearer_token("Bearer wrong", "secret-token")
    assert not _valid_bearer_token(None, "secret-token")


def test_bearer_token_fails_closed_without_configured_secret() -> None:
    assert not _valid_bearer_token("Bearer secret-token", None)
