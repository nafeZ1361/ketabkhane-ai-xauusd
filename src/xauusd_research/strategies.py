"""Strategy definitions and moving-average crossover signals."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class StrategySpec:
    name: str
    fast: int
    slow: int
    kind: str = "ma"  # "ma" (fast/slow crossing) or "breakout" (Donchian N=fast, M=slow)


STRATEGIES = (
    StrategySpec("ma_5_20", 5, 20),
    StrategySpec("ma_10_50", 10, 50),
    StrategySpec("ma_20_100", 20, 100),
    StrategySpec("ma_50_200", 50, 200),
    StrategySpec("ma_100_400", 100, 400),
    # Pre-registered family 2 (validation/prereg/a3_grid_rerun.md): Donchian breakout.
    # The nine locked combinations are built by ``breakout_specs()``.
)
BREAKOUT_NS = (20, 50, 100)
BREAKOUT_MS = (10, 20, 50)


def breakout_specs():
    """The 9 pre-registered Donchian breakout specs (N in {20,50,100}, M in {10,20,50})."""
    return tuple(
        StrategySpec(f"bo_{n}_{m}", n, m, kind="breakout")
        for n in BREAKOUT_NS for m in BREAKOUT_MS
    )


STRATEGY_BY_NAME = {spec.name: spec for spec in STRATEGIES}
STRATEGY_BY_NAME.update({spec.name: spec for spec in breakout_specs()})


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

    For ``spec.kind == "breakout"`` the Donchian rule of the locked
    pre-registration (validation/prereg/a3_grid_rerun.md) applies:
      entry (+1) when close > highest HIGH of the previous N candles (N=fast),
      exit  (-1) when close < lowest LOW of the previous M candles (M=slow).
    """
    if spec.kind == "breakout":
        return breakout_signals(candles, spec, trend_window)
    closes = [c.close for c in candles]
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


def breakout_signals(candles, spec, trend_window=None):
    """Donchian breakout signals over the previous N highs / M lows (long-only)."""
    n, m = spec.fast, spec.slow
    if n <= 0 or m <= 0:
        raise ValueError("breakout lookbacks N and M must be positive")
    highs = [c.high for c in candles]
    lows = [c.low for c in candles]
    closes = [c.close for c in candles]
    trend = sma(closes, trend_window) if trend_window else None
    out = [0] * len(closes)
    for i in range(len(closes)):
        if i >= n:
            channel_high = max(highs[i - n:i])
            if closes[i] > channel_high:
                if trend is None or trend[i] is None or closes[i] > trend[i]:
                    out[i] = 1
        if i >= m:
            channel_low = min(lows[i - m:i])
            if closes[i] < channel_low:
                out[i] = -1
    return out