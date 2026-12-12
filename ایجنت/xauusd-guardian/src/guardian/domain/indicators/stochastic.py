"""Stochastic oscillator helper translated from Pine Builder v6.

Inputs are chronological high/low/close values from already-closed bars.
The Pine source requests the chart's current timeframe, so no separate MTF
resampling is performed here.
"""
from __future__ import annotations

from collections import deque
from math import fsum, isfinite
from typing import Sequence

_MODES = {"CrossOver", "CrossOver in OB & OS levels", "%K above/below %D"}


def _sma(values: Sequence[float | None], period: int) -> list[float | None]:
    """Pine ta.sma behavior with O(period) auxiliary memory."""
    result: list[float | None] = [None] * len(values)
    observed: deque[float] = deque(maxlen=period)
    for index, value in enumerate(values):
        if value is not None:
            observed.append(float(value))
        if len(observed) == period:
            result[index] = fsum(observed) / period
    return result


def stochastic_signals(
    highs: Sequence[float],
    lows: Sequence[float],
    closes: Sequence[float],
    length: int = 14,
    smooth_k: int = 3,
    smooth_d: int = 3,
    overbought: int = 80,
    oversold: int = 20,
    mode: str = "CrossOver",
) -> tuple[list[float | None], list[float | None], list[bool], list[bool]]:
    """Return smoothed %K, %D, and the source's three signal modes."""
    if mode not in _MODES:
        raise ValueError(f"mode must be one of {sorted(_MODES)}")
    for name, value in (("length", length), ("smooth_k", smooth_k), ("smooth_d", smooth_d)):
        if isinstance(value, bool) or not isinstance(value, int) or value < 1:
            raise ValueError(f"{name} must be a positive integer")
    if isinstance(overbought, bool) or not isinstance(overbought, int):
        raise ValueError("overbought must be an integer from 50 through 90")
    if not 50 <= overbought <= 90:
        raise ValueError("overbought must be an integer from 50 through 90")
    if isinstance(oversold, bool) or not isinstance(oversold, int):
        raise ValueError("oversold must be an integer from 10 through 50")
    if not 10 <= oversold <= 50:
        raise ValueError("oversold must be an integer from 10 through 50")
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

    raw_k: list[float | None] = [None] * len(closes)
    for index in range(len(closes)):
        if index + 1 < length:
            continue
        window_high = max(highs[index - length + 1 : index + 1])
        window_low = min(lows[index - length + 1 : index + 1])
        denominator = window_high - window_low
        if denominator != 0:
            raw_k[index] = 100.0 * (closes[index] - window_low) / denominator

    k_values = _sma(raw_k, smooth_k)
    d_values = _sma(k_values, smooth_d)
    long_signals = [False] * len(closes)
    short_signals = [False] * len(closes)
    for index in range(1, len(closes)):
        current_k, current_d = k_values[index], d_values[index]
        previous_k, previous_d = k_values[index - 1], d_values[index - 1]
        if current_k is None or current_d is None:
            continue
        if mode == "%K above/below %D":
            long_signals[index] = current_k > current_d
            short_signals[index] = current_k < current_d
        elif previous_k is not None and previous_d is not None:
            if mode == "CrossOver":
                long_signals[index] = previous_k < previous_d and current_k > current_d
                short_signals[index] = previous_k > previous_d and current_k < current_d
            else:
                long_signals[index] = (
                    previous_k < previous_d and previous_k < oversold
                    and current_k > current_d and current_k > oversold
                )
                short_signals[index] = (
                    previous_k > previous_d and previous_k > overbought
                    and current_k < current_d and current_k < overbought
                )
    return k_values, d_values, long_signals, short_signals
