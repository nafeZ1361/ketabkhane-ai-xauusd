import pytest

from guardian.domain.indicators.roc import rate_of_change, rate_of_change_signals


def test_roc_warmup_percent_change_and_strict_signals():
    source = [100.0, 102.0, 105.0, 90.0, 110.0, 110.0]
    values, long_signals, short_signals = rate_of_change_signals(source, period=2)

    assert values[:2] == [None, None]
    assert values[2:] == pytest.approx([5.0, 100.0 * (90.0 - 102.0) / 102.0,
                                      100.0 * (110.0 - 105.0) / 105.0,
                                      100.0 * (110.0 - 90.0) / 90.0])
    assert long_signals == [False, False, True, False, True, True]
    assert short_signals == [False, False, False, True, False, False]


def test_roc_zero_change_is_neither_long_nor_short():
    values, long_signals, short_signals = rate_of_change_signals(
        [10.0, 10.0, 10.0], period=1
    )
    assert values == pytest.approx([None, 0.0, 0.0])
    assert long_signals == [False, False, False]
    assert short_signals == [False, False, False]


def test_roc_zero_lookback_denominator_is_unavailable_not_infinite():
    values = rate_of_change([0.0, 1.0, 2.0], period=1)
    assert values == [None, None, 100.0]


def test_roc_prefix_is_independent_of_future_values():
    source = [100.0, 102.0, 105.0, 90.0, 110.0, 108.0]
    complete = rate_of_change(source, period=2)
    for stop in range(1, len(source)):
        assert rate_of_change(source[:stop], period=2) == complete[:stop]


def test_roc_rejects_invalid_period_and_non_finite_values():
    with pytest.raises(ValueError, match="positive integer"):
        rate_of_change([1.0, 2.0], period=0)
    with pytest.raises(ValueError, match="positive integer"):
        rate_of_change([1.0, 2.0], period=True)
    with pytest.raises(ValueError, match="finite numeric"):
        rate_of_change([1.0, float("nan")], period=1)
