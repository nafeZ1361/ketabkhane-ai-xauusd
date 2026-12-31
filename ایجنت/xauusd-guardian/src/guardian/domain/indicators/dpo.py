"""Detrended Price Oscillator helper translated from Pine Builder v6."""
from __future__ import annotations

from math import isfinite
from typing import Sequence


def detrended_price_oscillator(
    closes: Sequence[float],
    period: int = 10,
    centered: bool = False,
) -> tuple[list[float | None], list[bool], list[bool]]:
    """Return DPO values and strict positive/negative source signals.

    Pine source:
      barsback = period / 2 + 1
      dpo = centered ? close[barsback] - SMA(close, period)
                     : close - SMA(close, period)[barsback]

    The history offset is converted to an integer using truncation for the
    positive input period, equivalent to period // 2 + 1. This offset
    interpretation still requires a Pine runtime differential fixture.
    """
    if isinstance(period, bool) or not isinstance(period, int) or period < 1:
        raise ValueError("period must be a positive integer")
    if not isinstance(centered, bool):
        raise ValueError("centered must be boolean")
    for index, value in enumerate(closes):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"closes[{index}] must be finite numeric")
        if not isfinite(float(value)):
            raise ValueError(f"closes[{index}] must be finite numeric")

    bars_back = period // 2 + 1
    sma: list[float | None] = [None] * len(closes)
    for index in range(period - 1, len(closes)):
        sma[index] = sum(closes[index - period + 1 : index + 1]) / period

    values: list[float | None] = [None] * len(closes)
    for index in range(len(closes)):
        if centered:
            if index >= bars_back and sma[index] is not None:
                values[index] = closes[index - bars_back] - sma[index]
        else:
            source_index = index - bars_back
            if source_index >= 0 and sma[source_index] is not None:
                values[index] = closes[index] - sma[source_index]

    long_signals = [value is not None and value > 0 for value in values]
    short_signals = [value is not None and value < 0 for value in values]
    return values, long_signals, short_signals
