"""Deterministic smoke backtest on synthetic M5 bars (no market data, no network)."""

from __future__ import annotations

import json
import math
import sys
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src"))

from guardian.contracts.market import MarketBar, Timeframe  # noqa: E402
from guardian.domain.backtest import BacktestSpec, run_backtest  # noqa: E402


def bars(n: int = 400):
    start = datetime(2020, 1, 1, tzinfo=timezone.utc)
    out = []
    for i in range(n):
        price = 1500 + 10 * math.sin(i / 7) + i * 0.01
        out.append(
            MarketBar(
                symbol="XAUUSD.",
                timeframe=Timeframe.M5,
                time_utc=start + timedelta(minutes=5 * i),
                open=price,
                high=price + 1.0,
                low=price - 1.0,
                close=price + 0.2 * math.sin(i / 3),
                tick_volume=100,
                spread_points=20,
                real_volume=0,
            )
        )
    return out


def main() -> int:
    spec = BacktestSpec(
        symbol="XAUUSD.",
        point_size=Decimal("0.01"),
        slippage_points=Decimal("2"),
        commission_per_round_trip=Decimal("0"),
        timeframe=Timeframe.M5,
    )
    first = run_backtest(bars(), spec)
    second = run_backtest(bars(), spec)
    if first.content_sha256 != second.content_sha256:
        print(json.dumps({"status": "FAIL", "error": "non-deterministic"}))
        return 1
    print(json.dumps({"status": "PASS", "trades": len(first.trades), "sha": first.content_sha256[:12]}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
