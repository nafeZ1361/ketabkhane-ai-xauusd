"""Meta-Labeling and Triple Barrier Method for XAUUSD.

Reverse-engineered from Marcos Lopez de Prado (Advances in Financial Machine Learning).
Filters primary signals to eliminate low-probability trades and reduce spread friction.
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


def get_triple_barriers(candles, events_indices, pt_points=150, sl_points=100, max_holding_bars=1440,
                       point_size=0.01):
    """Applies horizontal profit-taking, horizontal stop-loss, and vertical time-limit barriers.

    Next-bar execution rule strictly observed. `point_size` is the price value of one point
    (XAUUSD default 0.01; should come from the broker profile).

    Intrabar ambiguity: when a single bar touches both barriers, the intrabar order is not
    observable from OHLC, so the stop-loss is assumed to fill first (conservative). Checking
    the profit-take first would bias labels upward.
    """
    for _name, _value in (("pt_points", pt_points), ("sl_points", sl_points), ("point_size", point_size)):
        if isinstance(_value, bool) or not isinstance(_value, (int, float)) or not math.isfinite(float(_value)):
            raise ValueError(f"{_name} must be a finite number, got {_value!r}")
    if pt_points < 0 or sl_points < 0:
        raise ValueError("pt_points and sl_points must not be negative")
    if point_size <= 0:
        raise ValueError("point_size must be positive")
    if isinstance(max_holding_bars, bool) or not isinstance(max_holding_bars, int) or max_holding_bars < 1:
        raise ValueError(f"max_holding_bars must be a positive integer, got {max_holding_bars!r}")
    out = []
    for idx in events_indices:
        if isinstance(idx, bool) or not isinstance(idx, int) or idx < 0:
            raise ValueError(f"event index must be a non-negative integer, got {idx!r}")
        if idx >= len(candles) - 1:
            continue
        entry_candle = candles[idx + 1]  # Next-bar open
        entry_price = entry_candle.open
        if not math.isfinite(entry_price):
            raise ValueError(f"non-finite entry price at index {idx + 1}")
        pt_price = entry_price + pt_points * point_size
        sl_price = entry_price - sl_points * point_size

        hit = 'time_expiry'
        exit_idx = min(idx + 1 + max_holding_bars, len(candles) - 1)
        exit_price = candles[exit_idx].close
        label = 0

        for cur in range(idx + 1, exit_idx + 1):
            c = candles[cur]
            if c.low <= sl_price:  # stop checked first: conservative when both are touched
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
