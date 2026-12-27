"""Fractional Differentiation for Financial Time Series.

The fixed-width window is derived only from the memory order and threshold.
It never depends on the total length of the input series, so appending future
observations cannot rewrite earlier features.
"""

from __future__ import annotations

import math


def get_weights(d: float, size: int) -> list[float]:
    """Generates binomial series weights for memory order d."""
    w = [1.0]
    for k in range(1, size):
        w.append(-w[-1] / k * (d - k + 1))
    return w


def _fixed_width_weights(d: float, thres: float) -> list[float]:
    if isinstance(d, bool) or not isinstance(d, (int, float)) or not math.isfinite(d) or not 0.0 <= d <= 1.0:
        raise ValueError("d must be a finite number between 0 and 1")
    if isinstance(thres, bool) or not isinstance(thres, (int, float)) or not math.isfinite(thres) or thres <= 0:
        raise ValueError("thres must be a positive finite number")

    weights = [1.0]
    k = 1
    # A hard cap turns pathological parameters into an explicit error rather
    # than an unbounded loop or a future-length-dependent window.
    while k <= 100000:
        next_weight = -weights[-1] / k * (d - k + 1)
        if abs(next_weight) < thres:
            return weights
        weights.append(next_weight)
        k += 1
    raise ValueError("fractional-differentiation window exceeds 100000 weights")


def frac_diff_ffd(series: list[float], d: float, thres: float = 1e-4) -> list[float | None]:
    """Fixed-width fractional differentiation with causal, prefix-stable output."""
    weights = _fixed_width_weights(d, thres)
    k = len(weights)
    out: list[float | None] = [None] * len(series)
    for i in range(len(series)):
        # Warm-up uses only weights available at this bar. In particular, a
        # short prefix does not change any earlier value when future bars are
        # appended. With more than one weight, bar zero is not yet defined.
        width = min(i + 1, k)
        if width < 2 and k > 1:
            continue
        val = sum(weights[j] * series[i - j] for j in range(width))
        if not math.isfinite(val):
            raise ValueError("fractional differentiation produced a non-finite value")
        out[i] = round(val, 6)
    return out
