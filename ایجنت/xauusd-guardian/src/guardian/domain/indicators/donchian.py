"""Closed-bar Donchian Trend Ribbon signal primitive from the Pine Builder source.

The helper expects chronologically ordered, already-closed OHLC series. It has no
clock or forming-bar context; callers must enforce the Guardian closed-bar rule.
"""
from __future__ import annotations

from math import isfinite
from typing import Sequence


def donchian_trend(
    highs: Sequence[float],
    lows: Sequence[float],
    closes: Sequence[float],
    period: int = 15,
) -> list[int]:
    """Return Pine-compatible Donchian trend state: -1, 0, or 1 per bar.

    The breakout on bar i compares its close with the highest high and lowest
    low of the previous period bars (i-period through i-1). If neither
    breakout occurs, the prior trend state is carried forward. The warm-up
    state is 0, matching nz(trend[1]) while shifted channel values are na.
    """
    if not (len(highs) == len(lows) == len(closes)):
        raise ValueError("OHLC series length mismatch")
    if isinstance(period, bool) or not isinstance(period, int) or period < 1:
        raise ValueError("period must be a positive integer")

    for name, values in (("highs", highs), ("lows", lows), ("closes", closes)):
        for index, value in enumerate(values):
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError(f"{name}[{index}] must be finite numeric")
            if not isfinite(float(value)):
                raise ValueError(f"{name}[{index}] must be finite numeric")

    for index, (high, low) in enumerate(zip(highs, lows)):
        if high < low:
            raise ValueError(f"highs[{index}] is below lows[{index}]")

    trend = 0
    result: list[int] = []
    for index, close in enumerate(closes):
        if index >= period:
            previous_high = max(highs[index - period : index])
            previous_low = min(lows[index - period : index])
            if close > previous_high:
                trend = 1
            elif close < previous_low:
                trend = -1
        result.append(trend)
    return result
