from datetime import datetime, timezone

from jobpilot.providers.jobspy import _datetime, _number, _text


def test_text_normalizes_empty_and_values() -> None:
    assert _text("  Senior Engineer ") == "Senior Engineer"
    assert _text(" ") is None
    assert _text(None) is None


def test_number_handles_invalid_values() -> None:
    assert _number("125000") == 125000.0
    assert _number("not a salary") is None


def test_datetime_adds_utc_to_naive_timestamp() -> None:
    parsed = _datetime("2026-11-28T10:00:00")
    assert parsed == datetime(2026, 11, 28, 10, 0, tzinfo=timezone.utc)


def test_number_treats_nan_and_negative_as_unknown() -> None:
    from jobpilot.providers.jobspy import _number

    assert _number(float("nan")) is None
    assert _number(-1) is None
    assert _number("abc") is None
    assert _number(1200000) == 1200000.0
