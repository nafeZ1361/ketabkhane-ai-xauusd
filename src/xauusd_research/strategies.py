"""Strategy definitions and moving-average crossover signals."""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class StrategySpec:
    name: str
    fast: int
    slow: int


STRATEGIES = (
    StrategySpec("ma_5_20", 5, 20),
    StrategySpec("ma_10_50", 10, 50),
    StrategySpec("ma_20_100", 20, 100),
    StrategySpec("ma_50_200", 50, 200),
    StrategySpec("ma_100_400", 100, 400),
)
STRATEGY_BY_NAME = {spec.name: spec for spec in STRATEGIES}


def _require_int(name, value):
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} must be an integer, got {type(value).__name__}")


def validate_spec(spec):
    """Fail closed on specs that cannot express a fast/slow MA crossover."""
    _require_int("spec.fast", spec.fast)
    _require_int("spec.slow", spec.slow)
    if spec.fast < 1 or spec.slow <= spec.fast:
        raise ValueError(f"spec requires 1 <= fast < slow, got fast={spec.fast!r} slow={spec.slow!r}")


def validate_trend_window(trend_window):
    if trend_window is None:
        return
    _require_int("trend_window", trend_window)
    if trend_window < 1:
        raise ValueError(f"trend_window must be >= 1, got {trend_window!r}")


def sma(values, window):
    if window <= 0:
        raise ValueError("window must be positive")
    out = [None] * len(values)
    total = 0.0
    for i, value in enumerate(values):
        total += value
        if i >= window:
            total -= values[i - window]
        if i >= window - 1:
            out[i] = total / window
    return out


def signals(candles, spec, trend_window=None):
    """+1 on a bullish cross, -1 on a bearish cross, 0 otherwise.

    With trend_window, a bullish entry is only allowed when the close is above
    the long-term trend average (regime filter).
    """
    validate_spec(spec)
    validate_trend_window(trend_window)
    closes = [c.close for c in candles]
    for i, value in enumerate(closes):
        if not math.isfinite(value):
            raise ValueError(f"non-finite close at index {i}")
    fast = sma(closes, spec.fast)
    slow = sma(closes, spec.slow)
    trend = sma(closes, trend_window) if trend_window else None
    out = [0] * len(closes)
    for i in range(1, len(closes)):
        if fast[i] is None or slow[i] is None or fast[i - 1] is None or slow[i - 1] is None:
            continue
        if fast[i - 1] <= slow[i - 1] and fast[i] > slow[i]:
            if trend is None or trend[i] is None or closes[i] > trend[i]:
                out[i] = 1
        elif fast[i - 1] >= slow[i - 1] and fast[i] < slow[i]:
            out[i] = -1
    return out