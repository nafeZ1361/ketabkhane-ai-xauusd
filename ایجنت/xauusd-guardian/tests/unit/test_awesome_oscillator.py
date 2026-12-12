import pytest

from guardian.domain.indicators.awesome_oscillator import awesome_oscillator_signals


def test_ao_zero_line_mode_uses_fixed_five_and_thirty_four_periods():
    rising = [float(value) for value in range(1, 50)]
    ao, ac, long_signals, short_signals = awesome_oscillator_signals(rising)

    assert all(value is None for value in ao[:33])
    assert ao[33] == pytest.approx(14.5)
    assert long_signals[:33] == [False] * 33
    assert long_signals[33:] == [True] * (len(rising) - 33)
    assert short_signals == [False] * len(rising)
    assert ac[0] is None


def test_ac_modes_preserve_the_source_predicates():
    hl2 = [0.0, 0.0, 0.0, 0.0, 10.0, 10.0, 10.0, 10.0, 0.0, 0.0, 0.0]

    _, ac, long_signals, short_signals = awesome_oscillator_signals(
        hl2, mode="AC Zero Line Cross", fast_period=2, slow_period=3
    )
    assert ac[3:] == pytest.approx([
        0.0, 5.0 / 6.0, 5.0 / 6.0, -5.0 / 3.0, 0.0,
        -5.0 / 6.0, -5.0 / 6.0, 5.0 / 3.0
    ])
    assert long_signals[4] is True and long_signals[10] is True
    assert short_signals[6] is True and short_signals[8] is True

    _, _, momentum_long, momentum_short = awesome_oscillator_signals(
        hl2, mode="AC Momentum Bar", fast_period=2, slow_period=3
    )
    assert momentum_long[4] is True
    assert momentum_long[7] is True
    assert momentum_long[10] is True
    assert momentum_short[6] is True
    assert momentum_short[8] is True


def test_ao_and_ac_prefixes_are_independent_of_future_values():
    hl2 = [2.0, 3.0, 4.0, 8.0, 5.0, 9.0, 7.0, 10.0, 6.0, 11.0, 12.0, 5.0]
    complete = awesome_oscillator_signals(
        hl2, mode="AC Momentum Bar", fast_period=2, slow_period=3
    )
    for stop in range(1, len(hl2)):
        prefix = awesome_oscillator_signals(
            hl2[:stop], mode="AC Momentum Bar", fast_period=2, slow_period=3
        )
        assert prefix == tuple(series[:stop] for series in complete)


def test_ao_rejects_invalid_modes_periods_and_market_values():
    with pytest.raises(ValueError, match="mode must be one of"):
        awesome_oscillator_signals([1.0, 2.0], mode="unknown")
    with pytest.raises(ValueError, match="positive integer"):
        awesome_oscillator_signals([1.0, 2.0], fast_period=0)
    with pytest.raises(ValueError, match="positive integer"):
        awesome_oscillator_signals([1.0, 2.0], slow_period=True)
    with pytest.raises(ValueError, match="finite numeric"):
        awesome_oscillator_signals([1.0, float("nan")])
