"""Meta-Labeling and Triple Barrier Method for XAUUSD.

Reverse-engineered from Marcos Lopez de Prado (Advances in Financial Machine Learning).
Filters primary signals to eliminate low-probability trades and reduce spread friction.
"""
from __future__ import annotations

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
                        max_holding_bars=1440, point_size=0.01,
                        assume_intrabar="sl_first"):
    """Applies horizontal profit-taking, horizontal stop-loss, and vertical time-limit barriers.

    Next-bar execution rule strictly observed.

    When a single bar's range touches BOTH barriers (high >= PT and low <= SL),
    the intrabar path is unknown from OHLC data. ``assume_intrabar`` selects the
    conservative convention:
      - "sl_first" (default): the stop-loss is assumed hit first -> label 0;
      - "pt_first": the profit-take is assumed hit first -> label 1 (optimistic;
        the historical behaviour of this function, kept only for explicit opt-in).

    ``point_size`` must come from the broker profile (do not rely on the 0.01
    XAUUSD default for other instruments).
    """
    if assume_intrabar not in ("sl_first", "pt_first"):
        raise ValueError("assume_intrabar must be 'sl_first' or 'pt_first'")
    out = []
    for idx in events_indices:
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
            hits_pt = c.high >= pt_price
            hits_sl = c.low <= sl_price
            if hits_pt and hits_sl:
                if assume_intrabar == "pt_first":
                    hit, exit_idx, exit_price, label = 'profit_take', cur, pt_price, 1
                else:
                    hit, exit_idx, exit_price, label = 'stop_loss', cur, sl_price, 0
                break
            if hits_pt:
                hit = 'profit_take'
                exit_idx = cur
                exit_price = pt_price
                label = 1
                break
            if hits_sl:
                hit = 'stop_loss'
                exit_idx = cur
                exit_price = sl_price
                label = 0
                break

        out.append(BarrierEvent(idx + 1, exit_idx, entry_price, exit_price, hit, label))
    return out
