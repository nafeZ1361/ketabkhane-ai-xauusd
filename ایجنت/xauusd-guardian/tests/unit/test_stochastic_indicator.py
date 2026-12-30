import pytest

from guardian.domain.indicators.stochastic import stochastic_signals


def _bars_from_stoch_values(values):
    return [100.0] * len(values), [0.0] * len(values), [float(v) for v in values]


def test_stochastic_warmup_and_smoothed_k_d_formula():
    k, d, _, _ = stochastic_signals(
        [10.0] * 5, [0.0] * 5, [5.0, 4.0, 6.0, 8.0, 2.0],
        length=3, smooth_k=2, smooth_d=2
    )
    assert k[:3] == [None, None, None]
    assert k[3:] == pytest.approx([70.0, 50.0])
    assert d[:4] == [None, None, None, None]
    assert d[4] == pytest.approx(60.0)


def test_stochastic_sma_skips_na_raw_k_values_like_pine():
    k, d, _, _ = stochastic_signals(
        [10.0, 5.0, 10.0, 10.0], [0.0, 5.0, 0.0, 0.0],
        [5.0, 5.0, 10.0, 0.0], length=1, smooth_k=2, smooth_d=1,
    )
    assert k == [None, None, 75.0, 50.0]
    assert d == [None, None, 75.0, 50.0]


def test_stochastic_crossover_and_state_modes():
    rising = _bars_from_stoch_values([30, 10, 5, 40])
    _, _, long_signals, short_signals = stochastic_signals(
        *rising, length=1, smooth_k=1, smooth_d=2, mode="CrossOver"
    )
    assert long_signals[3] is True
    assert short_signals == [False] * 4

    falling = _bars_from_stoch_values([50, 90, 95, 60])
    _, _, long_signals, short_signals = stochastic_signals(
        *falling, length=1, smooth_k=1, smooth_d=2, mode="CrossOver"
    )
    assert short_signals[3] is True
    assert long_signals == [False] * 4

    _, _, long_signals, short_signals = stochastic_signals(
        *rising, length=1, smooth_k=1, smooth_d=2,
        overbought=80, oversold=20, mode="CrossOver in OB & OS levels"
    )
    assert long_signals[3] is True
    assert short_signals == [False] * 4

    _, _, long_signals, short_signals = stochastic_signals(
        *falling, length=1, smooth_k=1, smooth_d=2,
        overbought=80, oversold=20, mode="CrossOver in OB & OS levels"
    )
    assert short_signals[3] is True
    assert long_signals == [False] * 4

    _, _, long_signals, short_signals = stochastic_signals(
        *rising, length=1, smooth_k=1, smooth_d=2, mode="%K above/below %D"
    )
    assert long_signals[3] is True
    assert short_signals[3] is False


def test_stochastic_zero_range_is_unavailable_not_a_signal():
    k, d, long_signals, short_signals = stochastic_signals(
        [5.0] * 4, [5.0] * 4, [5.0] * 4,
        length=2, smooth_k=1, smooth_d=1
    )
    assert k == [None] * 4
    assert d == [None] * 4
    assert long_signals == [False] * 4
    assert short_signals == [False] * 4


def test_stochastic_prefix_is_independent_of_future_bars():
    highs = [10.0, 11.0, 10.0, 12.0, 11.0, 13.0, 12.0]
    lows = [0.0, 1.0, 0.0, 2.0, 1.0, 3.0, 2.0]
    closes = [8.0, 2.0, 7.0, 10.0, 3.0, 11.0, 5.0]
    complete = stochastic_signals(highs, lows, closes, length=3)
    for stop in range(1, len(highs)):
        prefix = stochastic_signals(highs[:stop], lows[:stop], closes[:stop], length=3)
        assert prefix == tuple(series[:stop] for series in complete)


def test_stochastic_rejects_invalid_modes_parameters_and_ohlc():
    with pytest.raises(ValueError, match="mode must be one of"):
        stochastic_signals([1.0], [0.0], [0.5], mode="invalid")
    with pytest.raises(ValueError, match="positive integer"):
        stochastic_signals([1.0], [0.0], [0.5], length=0)
    with pytest.raises(ValueError, match="positive integer"):
        stochastic_signals([1.0], [0.0], [0.5], smooth_k=True)
    with pytest.raises(ValueError, match="finite numeric"):
        stochastic_signals([1.0], [0.0], [float("nan")])
    with pytest.raises(ValueError, match="below"):
        stochastic_signals([0.0], [1.0], [0.5])
    with pytest.raises(ValueError, match="outside"):
        stochastic_signals([1.0], [0.0], [2.0])
    with pytest.raises(ValueError, match="overbought must be an integer"):
        stochastic_signals([1.0], [0.0], [0.5], overbought=80.0)
    with pytest.raises(ValueError, match="overbought must be an integer"):
        stochastic_signals([1.0], [0.0], [0.5], overbought=49)
    with pytest.raises(ValueError, match="overbought must be an integer"):
        stochastic_signals([1.0], [0.0], [0.5], overbought=91)
    with pytest.raises(ValueError, match="oversold must be an integer"):
        stochastic_signals([1.0], [0.0], [0.5], oversold=9)
    with pytest.raises(ValueError, match="oversold must be an integer"):
        stochastic_signals([1.0], [0.0], [0.5], oversold=51)
