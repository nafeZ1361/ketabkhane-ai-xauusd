"""Awesome Oscillator / Accelerator Oscillator signal helpers from Pine Builder v6.

Inputs are chronological hl2 values from already-closed bars.
"""
from __future__ import annotations

from math import isfinite
from typing import Sequence


_MODES = {"Zero Line Cross", "AC Zero Line Cross", "AC Momentum Bar"}


def _sma(values: Sequence[float | None], period: int) -> list[float | None]:
    result: list[float | None] = [None] * len(values)
    for index in range(period - 1, len(values)):
        window = values[index - period + 1 : index + 1]
        if any(value is None for value in window):
            continue
        result[index] = sum(float(value) for value in window if value is not None) / period
    return result


def awesome_oscillator_signals(
    hl2: Sequence[float],
    mode: str = "Zero Line Cross",
    fast_period: int = 5,
    slow_period: int = 34,
) -> tuple[list[float | None], list[float | None], list[bool], list[bool]]:
    """Return standard AO, AC residual (nRes), and source-mode long/short flags.

    The Pine source's standard AO is always SMA(hl2, 5) - SMA(hl2, 34).
    Its AC residual uses configurable fast/slow lengths:
    (SMA(hl2, fast) - SMA(hl2, slow))
      - SMA(SMA(hl2, fast) - SMA(hl2, slow), fast).

    The source calls two modes "Zero Line Cross", but implements strict
    level/momentum predicates rather than a cross-event test. Those exact
    predicates are preserved here.
    """
    if mode not in _MODES:
        raise ValueError(f"mode must be one of {sorted(_MODES)}")
    for name, value in (("fast_period", fast_period), ("slow_period", slow_period)):
        if isinstance(value, bool) or not isinstance(value, int) or value < 1:
            raise ValueError(f"{name} must be a positive integer")

    for index, value in enumerate(hl2):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"hl2[{index}] must be finite numeric")
        if not isfinite(float(value)):
            raise ValueError(f"hl2[{index}] must be finite numeric")

    ao_fast = _sma(hl2, 5)
    ao_slow = _sma(hl2, 34)
    ao_values = [
        None if fast is None or slow is None else fast - slow
        for fast, slow in zip(ao_fast, ao_slow)
    ]

    ac_fast = _sma(hl2, fast_period)
    ac_slow = _sma(hl2, slow_period)
    ac_difference = [
        None if fast is None or slow is None else fast - slow
        for fast, slow in zip(ac_fast, ac_slow)
    ]
    ac_average = _sma(ac_difference, fast_period)
    ac_values = [
        None if difference is None or average is None else difference - average
        for difference, average in zip(ac_difference, ac_average)
    ]

    long_signals = [False] * len(hl2)
    short_signals = [False] * len(hl2)
    for index in range(1, len(hl2)):
        current_ao = ao_values[index]
        current_ac = ac_values[index]
        previous_ac = ac_values[index - 1]

        if mode == "Zero Line Cross":
            long_signals[index] = current_ao is not None and current_ao > 0
            short_signals[index] = current_ao is not None and current_ao < 0
        elif current_ac is not None and previous_ac is not None:
            if mode == "AC Zero Line Cross":
                long_signals[index] = current_ac > previous_ac and current_ac > 0
                short_signals[index] = current_ac < previous_ac and current_ac < 0
            else:  # AC Momentum Bar
                long_signals[index] = current_ac > previous_ac
                short_signals[index] = current_ac < previous_ac

    return ao_values, ac_values, long_signals, short_signals
