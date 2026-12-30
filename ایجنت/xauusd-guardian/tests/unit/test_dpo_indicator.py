import pytest

from guardian.domain.indicators.dpo import detrended_price_oscillator


def test_dpo_uncentered_uses_historical_sma_offset():
    closes = [float(value) for value in range(1, 11)]
    values, long_signals, short_signals = detrended_price_oscillator(
        closes, period=4, centered=False
    )
    assert values[:6] == [None] * 6
    assert values[6:] == pytest.approx([4.5, 4.5, 4.5, 4.5])
    assert long_signals[6:] == [True] * 4
    assert short_signals == [False] * 10


def test_dpo_centered_uses_historical_close_against_current_sma():
    closes = [float(value) for value in range(1, 11)]
    values, long_signals, short_signals = detrended_price_oscillator(
        closes, period=4, centered=True
    )
    assert values[:3] == [None] * 3
    assert values[3:] == pytest.approx([-1.5] * 7)
    assert long_signals == [False] * 10
    assert short_signals[3:] == [True] * 7


def test_dpo_prefix_is_independent_of_future_closes():
    closes = [3.0, 4.0, 2.0, 6.0, 5.0, 8.0, 7.0, 9.0, 4.0]
    for centered in (False, True):
        complete = detrended_price_oscillator(closes, period=4, centered=centered)
        for stop in range(1, len(closes)):
            prefix = detrended_price_oscillator(
                closes[:stop], period=4, centered=centered
            )
            assert prefix == tuple(series[:stop] for series in complete)


def test_dpo_rejects_invalid_period_centered_and_close_values():
    with pytest.raises(ValueError, match="positive integer"):
        detrended_price_oscillator([1.0, 2.0], period=0)
    with pytest.raises(ValueError, match="positive integer"):
        detrended_price_oscillator([1.0, 2.0], period=True)
    with pytest.raises(ValueError, match="centered must be boolean"):
        detrended_price_oscillator([1.0, 2.0], centered=1)
    with pytest.raises(ValueError, match="finite numeric"):
        detrended_price_oscillator([1.0, float("nan")])
