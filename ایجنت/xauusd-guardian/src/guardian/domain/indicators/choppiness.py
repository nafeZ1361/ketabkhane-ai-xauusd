"""Choppiness Index confirmation filter translated from Pine Builder v6.

Inputs are chronological high/low/close values from already-closed bars.
"""
from __future__ import annotations

from math import fsum, isfinite, log10
from typing import Sequence


def choppiness_index(
    highs: Sequence[float],
    lows: Sequence[float],
    closes: Sequence[float],
    period: int = 14,
) -> list[float | None]:
    """Return 100*log10(sum(TR, period)/(highest(high)-lowest(low)))/log10(period).

    Pine uses ta.atr(1) in the rolling numerator; ATR(1) is the one-bar true
    range. A period of one or a zero price range makes the formula undefined
    and returns None.
    """
    if isinstance(period, bool) or not isinstance(period, int) or period < 1:
        raise ValueError("period must be a positive integer")
    if not (len(highs) == len(lows) == len(closes)):
        raise ValueError("OHLC series length mismatch")

    for name, values in (("highs", highs), ("lows", lows), ("closes", closes)):
        for index, value in enumerate(values):
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError(f"{name}[{index}] must be finite numeric")
            if not isfinite(float(value)):
                raise ValueError(f"{name}[{index}] must be finite numeric")

    for index, (high, low, close) in enumerate(zip(highs, lows, closes)):
        if high < low:
            raise ValueError(f"highs[{index}] is below lows[{index}]")
        if close < low or close > high:
            raise ValueError(f"closes[{index}] is outside the high/low range")

    true_ranges: list[float] = []
    for index, (high, low) in enumerate(zip(highs, lows)):
        if index == 0:
            true_ranges.append(high - low)
        else:
            previous_close = closes[index - 1]
            true_ranges.append(max(
                high - low,
                abs(high - previous_close),
                abs(low - previous_close),
            ))

    result: list[float | None] = [None] * len(highs)
    if period == 1:
        return result

    log_period = log10(period)
    for index in range(period - 1, len(highs)):
        start = index - period + 1
        tr_sum = fsum(true_ranges[start : index + 1])
        price_range = max(highs[start : index + 1]) - min(lows[start : index + 1])
        if tr_sum <= 0 or price_range <= 0:
            continue
        result[index] = 100.0 * log10(tr_sum / price_range) / log_period
    return result


def choppiness_filter(
    highs: Sequence[float],
    lows: Sequence[float],
    closes: Sequence[float],
    period: int = 14,
    limit: float = 61.8,
) -> tuple[list[float | None], list[bool]]:
    """Return Choppiness Index and the source's strict ci_index < ci_limit filter."""
    if isinstance(limit, bool) or not isinstance(limit, (int, float)):
        raise ValueError("limit must be finite numeric")
    if not isfinite(float(limit)):
        raise ValueError("limit must be finite numeric")
    values = choppiness_index(highs, lows, closes, period)
    return values, [value is not None and value < limit for value in values]
