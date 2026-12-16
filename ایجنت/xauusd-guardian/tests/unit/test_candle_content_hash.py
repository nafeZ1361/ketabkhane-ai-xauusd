"""F05: MarketBar.content_sha256 covers every meaningful candle field."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from guardian.contracts.market import MarketBar, Timeframe

BASE_TIME = datetime(2026, 1, 2, 3, 4, tzinfo=timezone.utc)


def bar(**overrides) -> MarketBar:
    values = dict(
        symbol="XAUUSD.",
        timeframe=Timeframe.M5,
        time_utc=BASE_TIME,
        open=4000.0,
        high=4002.0,
        low=3998.0,
        close=4001.0,
        tick_volume=10,
        spread_points=25,
        real_volume=3.5,
    )
    values.update(overrides)
    return MarketBar(**values)


def test_identical_content_hashes_identically():
    assert bar().content_sha256 == bar().content_sha256
    assert bar().content_sha256.startswith("sha256:")


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("open", 4000.5),
        ("high", 4003.0),
        ("low", 3997.0),
        ("close", 4001.5),
        ("tick_volume", 11),
        ("spread_points", 26),
        ("real_volume", 3.6),
        ("symbol", "XAUUSD"),
        ("timeframe", Timeframe.M15),
        ("time_utc", BASE_TIME + timedelta(minutes=5)),
    ],
)
def test_every_meaningful_field_changes_the_hash(field, value):
    assert bar(**{field: value}).content_sha256 != bar().content_sha256


def test_same_instant_in_another_timezone_hashes_identically():
    shifted = BASE_TIME.astimezone(timezone(timedelta(hours=3, minutes=30)))
    assert bar(time_utc=shifted).content_sha256 == bar().content_sha256


def test_numeric_normalisation_is_consistent():
    assert bar(real_volume=3).content_sha256 == bar(real_volume=3.0).content_sha256
    assert bar(open=4000).content_sha256 == bar(open=4000.0).content_sha256


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("real_volume", None),
        ("tick_volume", None),
        ("spread_points", None),
        ("open", None),
        ("open", float("nan")),
        ("high", float("inf")),
        ("low", "3998.0"),
        ("close", True),
        ("tick_volume", 3.0),
        ("spread_points", 25.5),
    ],
)
def test_missing_or_invalid_fields_are_rejected_explicitly(field, value):
    with pytest.raises(ValueError, match=field):
        _ = bar(**{field: value}).content_sha256
