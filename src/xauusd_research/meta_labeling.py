"""Meta-Labeling and Triple Barrier Method for XAUUSD.

Filters primary signals with conservative, next-bar triple-barrier events.
"""
from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class BarrierEvent:
    entry_index: int
    exit_index: int
    entry_price: float
    exit_price: float
    barrier_hit: str  # 'profit_take', 'stop_loss', 'time_expiry'
    label: int        # 1 if profit_take, 0 otherwise


def get_triple_barriers(candles, events_indices, pt_points=150, sl_points=100,
                        max_holding_bars=1440, point_size=0.01):
    """Apply conservative triple barriers with next-bar execution.

    If a single bar touches both horizontal barriers, the stop-loss is
    resolved first. This avoids optimistic profit labels when intrabar
    ordering is unknown.
    """
    for name, value in (("pt_points", pt_points), ("sl_points", sl_points),
                        ("point_size", point_size)):
        if (isinstance(value, bool) or not isinstance(value, (int, float))
                or not math.isfinite(value) or value < 0):
            raise ValueError(f"{name} must be a non-negative finite number")
    if point_size <= 0:
        raise ValueError("point_size must be positive")
    if (isinstance(max_holding_bars, bool) or not isinstance(max_holding_bars, int)
            or max_holding_bars < 0):
        raise ValueError("max_holding_bars must be a non-negative integer")

    out = []
    for idx in events_indices:
        if isinstance(idx, bool) or not isinstance(idx, int) or idx < 0:
            raise ValueError("event indices must be non-negative integers")
        if idx >= len(candles) - 1:
            continue
        entry_candle = candles[idx + 1]  # Next-bar open
        entry_price = entry_candle.open
        pt_price = entry_price + pt_points * point_size
        sl_price = entry_price - sl_points * point_size

        hit = 'time_expiry'
        exit_idx = min(idx + 1 + max_holding_bars, len(candles) - 1)
        exit_price = candles[exit_idx].close
        label = 0

        for cur in range(idx + 1, exit_idx + 1):
            c = candles[cur]
            # Stop first: the bar's internal high/low ordering is unknown.
            if c.low <= sl_price:
                hit = 'stop_loss'
                exit_idx = cur
                exit_price = sl_price
                label = 0
                break
            if c.high >= pt_price:
                hit = 'profit_take'
                exit_idx = cur
                exit_price = pt_price
                label = 1
                break

        out.append(BarrierEvent(idx + 1, exit_idx, entry_price, exit_price, hit, label))
    return out
