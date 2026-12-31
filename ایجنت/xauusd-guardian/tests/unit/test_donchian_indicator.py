import pytest

from guardian.domain.indicators.donchian import donchian_trend


def test_donchian_trend_warmup_breakout_persistence_and_reversal():
    highs = [10.0, 11.0, 12.0, 13.0, 14.0, 17.0, 16.0, 17.0]
    lows = [0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 2.0]
    closes = [5.0, 5.0, 5.0, 5.0, 5.0, 16.0, 15.0, 2.5]

    assert donchian_trend(highs, lows, closes, period=3) == [
        0, 0, 0, 0, 0, 1, 1, -1
    ]


def test_donchian_uses_previous_window_and_close_not_current_high():
    highs = [10.0, 11.0, 100.0]
    lows = [0.0, 1.0, 2.0]
    closes = [5.0, 5.0, 11.0]

    # Equality with the previous highest high is not a breakout. The current
    # bar high of 100 must not enter the comparison window.
    assert donchian_trend(highs, lows, closes, period=2) == [0, 0, 0]
    assert donchian_trend(highs, lows, [5.0, 5.0, 11.01], period=2) == [0, 0, 1]


def test_donchian_prefix_is_independent_of_future_bars():
    highs = [10.0, 11.0, 12.0, 13.0, 14.0, 17.0, 16.0, 17.0]
    lows = [0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 2.0]
    closes = [5.0, 5.0, 5.0, 5.0, 5.0, 16.0, 15.0, 2.5]

    prefix = donchian_trend(highs[:7], lows[:7], closes[:7], period=3)
    complete = donchian_trend(highs, lows, closes, period=3)
    assert prefix == complete[:7]


def test_donchian_rejects_invalid_period_series_and_ohlc():
    with pytest.raises(ValueError, match="positive integer"):
        donchian_trend([1.0], [0.0], [0.5], period=0)
    with pytest.raises(ValueError, match="positive integer"):
        donchian_trend([1.0], [0.0], [0.5], period=True)
    with pytest.raises(ValueError, match="length mismatch"):
        donchian_trend([1.0], [0.0, 0.0], [0.5])
    with pytest.raises(ValueError, match="finite numeric"):
        donchian_trend([1.0, float("nan")], [0.0, 0.0], [0.5, 0.5])
    with pytest.raises(ValueError, match="below"):
        donchian_trend([0.0], [1.0], [0.5])
