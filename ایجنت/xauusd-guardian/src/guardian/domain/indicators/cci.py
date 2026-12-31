"""Commodity Channel Index (CCI) helper translated from Pine Builder v6.

The helper accepts chronological source values from already-closed bars.
"""
from __future__ import annotations

from math import isfinite
from typing import Sequence


def commodity_channel_index(
    source: Sequence[float],
    period: int = 20,
) -> list[float | None]:
    """Return CCI = (source - SMA(source, period)) / (0.015 * mean deviation).

    Mean deviation is the mean absolute distance from the current rolling SMA,
    matching the Pine source's ta.dev(source, period). Warm-up and zero
    mean-deviation values are unavailable (None), not fabricated as zero.
    """
    if isinstance(period, bool) or not isinstance(period, int) or period < 1:
        raise ValueError("period must be a positive integer")

    for index, value in enumerate(source):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"source[{index}] must be finite numeric")
        if not isfinite(float(value)):
            raise ValueError(f"source[{index}] must be finite numeric")

    result: list[float | None] = [None] * len(source)
    for index in range(period - 1, len(source)):
        window = source[index - period + 1 : index + 1]
        average = sum(window) / period
        mean_deviation = sum(abs(value - average) for value in window) / period
        if mean_deviation == 0:
            continue
        result[index] = (source[index] - average) / (0.015 * mean_deviation)
    return result


def cci_signals(
    source: Sequence[float],
    period: int = 20,
    upper_band: float = 100.0,
    lower_band: float = -100.0,
) -> tuple[list[float | None], list[bool], list[bool]]:
    """Return CCI values and the Pine source's strict upper/lower signals."""
    for name, value in (("upper_band", upper_band), ("lower_band", lower_band)):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"{name} must be finite numeric")
        if not isfinite(float(value)):
            raise ValueError(f"{name} must be finite numeric")

    values = commodity_channel_index(source, period)
    long_signals = [value is not None and value > upper_band for value in values]
    short_signals = [value is not None and value < lower_band for value in values]
    return values, long_signals, short_signals
