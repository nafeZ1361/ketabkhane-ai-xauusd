"""Volatility Oscillator helper translated from Pine Builder v6."""
from __future__ import annotations

from math import fsum, isfinite, sqrt
from typing import Sequence


def volatility_oscillator(
    opens: Sequence[float],
    closes: Sequence[float],
    period: int = 100,
) -> tuple[list[float], list[float | None], list[bool], list[bool]]:
    """Return candle body, population stdev(body, period), and strict signals.

    Pine calls ta.stdev(spike, volength) with the default biased=True, so the
    population denominator (period), not sample denominator (period - 1), is
    used. The current bar is included in the rolling standard deviation.
    """
    if isinstance(period, bool) or not isinstance(period, int) or period < 1:
        raise ValueError("period must be a positive integer")
    if len(opens) != len(closes):
        raise ValueError("open/close series length mismatch")

    for name, values in (("opens", opens), ("closes", closes)):
        for index, value in enumerate(values):
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError(f"{name}[{index}] must be finite numeric")
            if not isfinite(float(value)):
                raise ValueError(f"{name}[{index}] must be finite numeric")

    spike = [close - open_ for open_, close in zip(opens, closes)]
    deviations: list[float | None] = [None] * len(spike)
    long_signals = [False] * len(spike)
    short_signals = [False] * len(spike)

    for index in range(period - 1, len(spike)):
        window = spike[index - period + 1 : index + 1]
        average = fsum(window) / period
        variance = fsum((value - average) ** 2 for value in window) / period
        deviation = sqrt(variance)
        deviations[index] = deviation
        long_signals[index] = spike[index] > deviation
        short_signals[index] = spike[index] < -deviation

    return spike, deviations, long_signals, short_signals
