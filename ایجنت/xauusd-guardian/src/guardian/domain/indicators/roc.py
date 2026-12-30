"""Rate of Change (ROC) signal helper translated from the Pine Builder source.

Inputs are chronological source values from already-closed bars. The helper
returns unavailable values during warm-up and when the lookback denominator is
zero; callers must treat those values as no-signal.
"""
from __future__ import annotations

from math import isfinite
from typing import Sequence


def rate_of_change(
    source: Sequence[float],
    period: int = 9,
) -> list[float | None]:
    """Return 100 * (source[i] - source[i-period]) / source[i-period]."""
    if isinstance(period, bool) or not isinstance(period, int) or period < 1:
        raise ValueError("period must be a positive integer")

    for index, value in enumerate(source):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"source[{index}] must be finite numeric")
        if not isfinite(float(value)):
            raise ValueError(f"source[{index}] must be finite numeric")

    result: list[float | None] = [None] * len(source)
    for index in range(period, len(source)):
        previous = source[index - period]
        if previous == 0:
            result[index] = None
        else:
            result[index] = 100.0 * (source[index] - previous) / previous
    return result


def rate_of_change_signals(
    source: Sequence[float],
    period: int = 9,
) -> tuple[list[float | None], list[bool], list[bool]]:
    """Return ROC values and the source's strict positive/negative signals."""
    values = rate_of_change(source, period)
    long_signals = [value is not None and value > 0 for value in values]
    short_signals = [value is not None and value < 0 for value in values]
    return values, long_signals, short_signals
