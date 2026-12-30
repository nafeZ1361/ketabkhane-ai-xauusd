import pytest

from guardian.domain.indicators.chaikin import (
    chaikin_money_flow,
    chaikin_money_flow_signals,
)


def test_cmf_warmup_and_rolling_money_flow_formula():
    highs = [10.0, 10.0, 10.0]
    lows = [0.0, 0.0, 0.0]
    closes = [10.0, 0.0, 5.0]
    volumes = [10.0, 10.0, 10.0]

    values = chaikin_money_flow(highs, lows, closes, volumes, period=2)
    assert values[0] is None
    assert values[1] == pytest.approx(0.0)
    assert values[2] == pytest.approx(-0.5)


def test_cmf_strict_positive_negative_and_zero_signals():
    highs = [10.0, 10.0, 10.0]
    lows = [0.0, 0.0, 0.0]
    volumes = [5.0, 5.0, 5.0]

    values, long_signals, short_signals = chaikin_money_flow_signals(
        highs, lows, [10.0, 10.0, 10.0], volumes, period=2
    )
    assert values[1:] == pytest.approx([1.0, 1.0])
    assert long_signals == [False, True, True]
    assert short_signals == [False, False, False]

    values, long_signals, short_signals = chaikin_money_flow_signals(
        highs, lows, [0.0, 0.0, 0.0], volumes, period=2
    )
    assert values[1:] == pytest.approx([-1.0, -1.0])
    assert long_signals == [False, False, False]
    assert short_signals == [False, True, True]

    _, long_signals, short_signals = chaikin_money_flow_signals(
        highs, lows, [5.0, 5.0, 5.0], volumes, period=2
    )
    assert long_signals == [False, False, False]
    assert short_signals == [False, False, False]


def test_cmf_zero_range_and_zero_volume_sum_fail_closed():
    values = chaikin_money_flow(
        [5.0, 5.0, 5.0], [5.0, 5.0, 5.0], [5.0, 5.0, 5.0],
        [2.0, 2.0, 2.0], period=2
    )
    assert values == [None, 0.0, 0.0]

    zero_volume = chaikin_money_flow(
        [10.0, 10.0], [0.0, 0.0], [10.0, 0.0], [0.0, 0.0], period=2
    )
    assert zero_volume == [None, None]


def test_cmf_prefix_is_independent_of_future_bars():
    highs = [10.0, 11.0, 10.0, 12.0, 11.0]
    lows = [0.0, 1.0, 0.0, 2.0, 1.0]
    closes = [8.0, 2.0, 7.0, 10.0, 3.0]
    volumes = [10.0, 20.0, 15.0, 12.0, 18.0]
    complete = chaikin_money_flow(highs, lows, closes, volumes, period=3)

    for stop in range(1, len(highs)):
        assert chaikin_money_flow(
            highs[:stop], lows[:stop], closes[:stop], volumes[:stop], period=3
        ) == complete[:stop]


def test_cmf_rejects_invalid_period_ohlcv_and_volume():
    with pytest.raises(ValueError, match="positive integer"):
        chaikin_money_flow([1.0], [0.0], [0.5], [1.0], period=0)
    with pytest.raises(ValueError, match="length mismatch"):
        chaikin_money_flow([1.0], [0.0], [0.5, 0.5], [1.0])
    with pytest.raises(ValueError, match="finite numeric"):
        chaikin_money_flow([1.0], [0.0], [0.5], [float("nan")])
    with pytest.raises(ValueError, match="below"):
        chaikin_money_flow([0.0], [1.0], [0.5], [1.0])
    with pytest.raises(ValueError, match="outside"):
        chaikin_money_flow([1.0], [0.0], [2.0], [1.0])
    with pytest.raises(ValueError, match="non-negative"):
        chaikin_money_flow([1.0], [0.0], [0.5], [-1.0])
