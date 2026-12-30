import pytest

from guardian.domain.indicators.volatility_oscillator import volatility_oscillator


def test_volatility_oscillator_population_stdev_and_long_signal():
    opens = [0.0] * 5
    closes = [1.0, 1.0, 1.0, 1.0, 5.0]

    spike, deviation, long_signals, short_signals = volatility_oscillator(
        opens, closes, period=5
    )
    assert spike == closes
    assert deviation[:4] == [None] * 4
    assert deviation[4] == pytest.approx(1.6)
    assert long_signals == [False, False, False, False, True]
    assert short_signals == [False] * 5


def test_volatility_oscillator_short_signal_and_zero_variance_behavior():
    _, deviation, long_signals, short_signals = volatility_oscillator(
        [0.0] * 5, [-1.0, -1.0, -1.0, -1.0, -5.0], period=5
    )
    assert deviation[-1] == pytest.approx(1.6)
    assert long_signals[-1] is False
    assert short_signals[-1] is True

    _, zero_deviation, zero_long, zero_short = volatility_oscillator(
        [0.0] * 3, [2.0] * 3, period=3
    )
    assert zero_deviation[-1] == 0.0
    assert zero_long[-1] is True
    assert zero_short[-1] is False


def test_volatility_oscillator_prefix_is_independent_of_future_bars():
    opens = [10.0, 10.0, 12.0, 9.0, 11.0, 10.0]
    closes = [11.0, 9.0, 15.0, 8.0, 13.0, 7.0]
    complete = volatility_oscillator(opens, closes, period=3)
    for stop in range(1, len(opens)):
        prefix = volatility_oscillator(opens[:stop], closes[:stop], period=3)
        assert prefix == tuple(series[:stop] for series in complete)


def test_volatility_oscillator_rejects_invalid_period_and_inputs():
    with pytest.raises(ValueError, match="positive integer"):
        volatility_oscillator([0.0], [1.0], period=0)
    with pytest.raises(ValueError, match="positive integer"):
        volatility_oscillator([0.0], [1.0], period=True)
    with pytest.raises(ValueError, match="length mismatch"):
        volatility_oscillator([0.0], [1.0, 2.0])
    with pytest.raises(ValueError, match="finite numeric"):
        volatility_oscillator([0.0], [float("nan")])
