"""Chaikin Money Flow helper translated from the Pine Builder source.

Inputs are chronological high/low/close/volume arrays for closed bars.
"""
from __future__ import annotations

from math import fsum, isfinite
from typing import Sequence


def chaikin_money_flow(
    highs: Sequence[float],
    lows: Sequence[float],
    closes: Sequence[float],
    volumes: Sequence[float],
    period: int = 20,
) -> list[float | None]:
    """Return rolling sum(AD) / rolling sum(volume), with Pine's AD formula."""
    if isinstance(period, bool) or not isinstance(period, int) or period < 1:
        raise ValueError("period must be a positive integer")
    if not (len(highs) == len(lows) == len(closes) == len(volumes)):
        raise ValueError("OHLCV series length mismatch")

    for name, values in (
        ("highs", highs), ("lows", lows), ("closes", closes), ("volumes", volumes)
    ):
        for index, value in enumerate(values):
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError(f"{name}[{index}] must be finite numeric")
            if not isfinite(float(value)):
                raise ValueError(f"{name}[{index}] must be finite numeric")

    accumulation_distribution: list[float] = []
    for index, (high, low, close, volume) in enumerate(zip(highs, lows, closes, volumes)):
        if high < low:
            raise ValueError(f"highs[{index}] is below lows[{index}]")
        if close < low or close > high:
            raise ValueError(f"closes[{index}] is outside the high/low range")
        if volume < 0:
            raise ValueError(f"volumes[{index}] must be non-negative")
        multiplier = 0.0 if high == low else (2.0 * close - low - high) / (high - low)
        accumulation_distribution.append(multiplier * volume)

    result: list[float | None] = [None] * len(highs)
    for index in range(period - 1, len(highs)):
        start = index - period + 1
        volume_sum = fsum(volumes[start : index + 1])
        if volume_sum == 0:
            continue
        result[index] = fsum(accumulation_distribution[start : index + 1]) / volume_sum
    return result


def chaikin_money_flow_signals(
    highs: Sequence[float],
    lows: Sequence[float],
    closes: Sequence[float],
    volumes: Sequence[float],
    period: int = 20,
) -> tuple[list[float | None], list[bool], list[bool]]:
    """Return CMF values and strict positive/negative signal arrays."""
    values = chaikin_money_flow(highs, lows, closes, volumes, period)
    long_signals = [value is not None and value > 0 for value in values]
    short_signals = [value is not None and value < 0 for value in values]
    return values, long_signals, short_signals
