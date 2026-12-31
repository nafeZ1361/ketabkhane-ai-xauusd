import pytest

from guardian.domain.indicators.choppiness import choppiness_index, choppiness_filter


def test_choppiness_warmup_and_exact_rolling_formula():
    highs = [10.0, 12.0, 11.0, 13.0]
    lows = [0.0, 1.0, 1.0, 2.0]
    closes = [8.0, 2.0, 7.0, 10.0]

    values = choppiness_index(highs, lows, closes, period=3)
    assert values[:2] == [None, None]
    assert values[2:] == pytest.approx([86.3890350114, 89.2789260714])


def test_choppiness_filter_is_strict_and_same_for_both_directions():
    highs = [1.0, 2.0, 3.0]
    lows = [0.0, 1.0, 2.0]
    closes = [0.8, 1.8, 2.8]

    values, allowed = choppiness_filter(highs, lows, closes, period=3, limit=61.8)
    assert values[-1] == pytest.approx(11.3928402445)
    assert allowed == [False, False, True]

    _, equality = choppiness_filter(
        highs, lows, closes, period=3, limit=values[-1]
    )
    assert equality[-1] is False


def test_choppiness_zero_range_and_period_one_fail_closed():
    flat = choppiness_index([5.0] * 4, [5.0] * 4, [5.0] * 4, period=3)
    assert flat == [None] * 4

    one = choppiness_index([2.0, 3.0], [1.0, 2.0], [1.5, 2.5], period=1)
    assert one == [None, None]


def test_choppiness_prefix_is_independent_of_future_bars():
    highs = [10.0, 11.0, 10.0, 12.0, 11.0, 13.0]
    lows = [0.0, 1.0, 0.0, 2.0, 1.0, 3.0]
    closes = [8.0, 2.0, 7.0, 10.0, 3.0, 11.0]
    complete = choppiness_index(highs, lows, closes, period=3)
    for stop in range(1, len(highs)):
        assert choppiness_index(
            highs[:stop], lows[:stop], closes[:stop], period=3
        ) == complete[:stop]


def test_choppiness_rejects_invalid_period_ohlc_and_limit():
    with pytest.raises(ValueError, match="positive integer"):
        choppiness_index([1.0], [0.0], [0.5], period=0)
    with pytest.raises(ValueError, match="positive integer"):
        choppiness_index([1.0], [0.0], [0.5], period=True)
    with pytest.raises(ValueError, match="length mismatch"):
        choppiness_index([1.0], [0.0, 0.0], [0.5])
    with pytest.raises(ValueError, match="finite numeric"):
        choppiness_index([1.0], [0.0], [float("nan")])
    with pytest.raises(ValueError, match="below"):
        choppiness_index([0.0], [1.0], [0.5])
    with pytest.raises(ValueError, match="finite numeric"):
        choppiness_filter([1.0], [0.0], [0.5], limit=float("nan"))
