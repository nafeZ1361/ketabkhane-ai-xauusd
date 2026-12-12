import pytest

from guardian.domain.indicators.cci import commodity_channel_index, cci_signals


def test_cci_warmup_and_rolling_mean_deviation_formula():
    values = commodity_channel_index([1.0, 2.0, 3.0, 4.0, 5.0], period=3)

    assert values[:2] == [None, None]
    assert values[2:] == pytest.approx([100.0, 100.0, 100.0])


def test_cci_strict_signal_thresholds_and_direction():
    values = commodity_channel_index([1.0, 2.0, 3.0, 4.0, 5.0], period=3)
    assert values[-1] == pytest.approx(100.0)

    # Compare against the exact computed boundary to test strict > semantics
    # without assuming a binary float will represent the mathematical 100.
    _, long_signals, _ = cci_signals(
        [1.0, 2.0, 3.0, 4.0, 5.0], period=3,
        upper_band=values[-1], lower_band=-100.0,
    )
    assert long_signals[-1] is False

    falling = commodity_channel_index([5.0, 4.0, 3.0, 2.0, 1.0], period=3)
    _, _, short_signals = cci_signals(
        [5.0, 4.0, 3.0, 2.0, 1.0], period=3,
        upper_band=100.0, lower_band=falling[-1],
    )
    assert short_signals[-1] is False

    values, long_signals, short_signals = cci_signals(
        [1.0, 1.0, 1.0, 1.0, 3.0], period=5
    )
    assert values[-1] == pytest.approx(100.0 / 0.6)
    assert long_signals[-1] is True
    assert short_signals[-1] is False

    _, long_signals, short_signals = cci_signals(
        [3.0, 3.0, 3.0, 3.0, 1.0], period=5
    )
    assert long_signals[-1] is False
    assert short_signals[-1] is True


def test_cci_zero_mean_deviation_is_unavailable_not_zero():
    assert commodity_channel_index([7.0, 7.0, 7.0, 7.0], period=3) == [
        None, None, None, None
    ]


def test_cci_prefix_is_independent_of_future_values():
    source = [10.0, 11.0, 9.0, 13.0, 12.0, 15.0, 14.0]
    complete = commodity_channel_index(source, period=4)
    for stop in range(1, len(source)):
        assert commodity_channel_index(source[:stop], period=4) == complete[:stop]


def test_cci_rejects_invalid_period_source_and_thresholds():
    with pytest.raises(ValueError, match="positive integer"):
        commodity_channel_index([1.0, 2.0], period=0)
    with pytest.raises(ValueError, match="positive integer"):
        commodity_channel_index([1.0, 2.0], period=True)
    with pytest.raises(ValueError, match="finite numeric"):
        commodity_channel_index([1.0, float("inf")], period=1)
    with pytest.raises(ValueError, match="finite numeric"):
        cci_signals([1.0, 2.0], upper_band=float("nan"))
