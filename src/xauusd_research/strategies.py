"""Strategy definitions and moving-average crossover signals."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class StrategySpec:
    name: str
    fast: int
    slow: int

    def __post_init__(self) -> None:
        if not isinstance(self.fast, int) or not isinstance(self.slow, int):
            raise TypeError("fast and slow windows must be integers")
        if self.fast <= 0 or self.slow <= 0:
            raise ValueError("fast and slow windows must be positive")
        if self.fast >= self.slow:
            raise ValueError("fast window must be smaller than slow window")


STRATEGIES = (
    StrategySpec("ma_5_20", 5, 20),
    StrategySpec("ma_10_50", 10, 50),
    StrategySpec("ma_20_100", 20, 100),
    StrategySpec("ma_50_200", 50, 200),
    StrategySpec("ma_100_400", 100, 400),
)
STRATEGY_BY_NAME = {spec.name: spec for spec in STRATEGIES}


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
    closes = [c.close for c in candles]
    fast = sma(closes, spec.fast)
    slow = sma(closes, spec.slow)
    trend = sma(closes, trend_window) if trend_window else None
    out = [0] * len(closes)
    for i in range(1, len(closes)):
        if fast[i] is None or slow[i] is None or fast[i - 1] is None or slow[i - 1] is None:
            continue
        if fast[i - 1] <= slow[i - 1] and fast[i] > slow[i]:
            # Fail closed during trend warmup: if a trend window was requested
            # but is not yet defined, no bullish entry is allowed.
            if trend is None or (trend[i] is not None and closes[i] > trend[i]):
                out[i] = 1
        elif fast[i - 1] >= slow[i - 1] and fast[i] < slow[i]:
            out[i] = -1
    return out