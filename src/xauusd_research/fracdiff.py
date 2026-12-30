"""Fractional Differentiation for Financial Time Series.

Achieves stationarity while preserving memory and long-term trend features.

Warmup contract: outputs are ``None`` until a complete fixed-width window of
retained weights is available. Inputs are validated (audit F11): ``d`` must
be finite and within [0, 1], the threshold must lie in (0, 1], and a series
too short for one full window yields leading ``None`` values by design —
never fabricated numbers.
"""
from __future__ import annotations

import math


def _validate_d(d: float) -> None:
    if not isinstance(d, (int, float)) or not math.isfinite(d):
        raise ValueError("d must be a finite number")
    if d < 0 or d > 1:
        raise ValueError("d must be within [0, 1] for fractional differentiation here")


def get_weights(d: float, size: int) -> list[float]:
    """Generates binomial series weights for memory order d."""
    _validate_d(d)
    if not isinstance(size, int) or isinstance(size, bool) or size < 1:
        raise ValueError("size must be a positive integer")
    w = [1.0]
    for k in range(1, size):
        w.append(-w[-1] / k * (d - k + 1))
    return w


def frac_diff_ffd(series: list[float], d: float, thres: float = 1e-4) -> list[float | None]:
    """Fixed-width window fractional differentiation.

    The effective window is the number of binomial weights whose magnitude is
    at least ``thres``; the first ``window - 1`` outputs are ``None``.
    """
    _validate_d(d)
    if not isinstance(thres, (int, float)) or not math.isfinite(thres) or not (0 < thres <= 1):
        raise ValueError("thres must be finite and within (0, 1]")
    if len(series) == 0:
        return []
    weights = get_weights(d, len(series))
    weights = [w for w in weights if abs(w) >= thres]
    k = len(weights)

    out: list[float | None] = [None] * len(series)
    for i in range(k - 1, len(series)):
        val = sum(weights[j] * series[i - j] for j in range(k))
        out[i] = round(val, 6)
    return out
