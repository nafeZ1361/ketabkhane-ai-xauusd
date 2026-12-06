"""B2b: pre-registered EMA grid, CSCV/PBO and walk-forward OOS.

The grid and decision rule are frozen in plans/B2b-grid-prereg.md before this
script is run. The accepted backtest engine is reused unchanged; only the EMA
module's FAST/SLOW globals are patched per configuration.
"""

from __future__ import annotations

import argparse
import json
import math
import random
import sqlite3
import statistics
import sys
from bisect import bisect_right
from datetime import datetime
from decimal import Decimal
from itertools import combinations
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from guardian.contracts.market import MarketBar, Timeframe  # noqa: E402
from guardian.domain import backtest as engine  # noqa: E402
from guardian.domain.strategy import ema_cross  # noqa: E402

GRID = [(10, 30), (20, 50), (30, 90), (50, 150)]
BLOCKS = 16
IS_BLOCKS = 4
SEED = 42
RESAMPLES = 10000


def load_bars(db: Path, symbol: str) -> list[MarketBar]:
    uri = quote(str(db.resolve()).replace("\\", "/"), safe="/:")
    conn = sqlite3.connect(f"file:{uri}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    try:
        rows = conn.execute(
            "SELECT symbol,time_utc,open,high,low,close,tick_volume,spread_points,real_volume "
            "FROM bars WHERE timeframe = ? AND symbol = ? ORDER BY time_utc",
            (Timeframe.M5.value, symbol),
        ).fetchall()
        return [
            MarketBar(
                symbol=r["symbol"],
                timeframe=Timeframe.M5,
                time_utc=datetime.fromisoformat(r["time_utc"]),
                open=r["open"],
                high=r["high"],
                low=r["low"],
                close=r["close"],
                tick_volume=r["tick_volume"],
                spread_points=r["spread_points"],
                real_volume=r["real_volume"],
            )
            for r in rows
        ]
    finally:
        conn.close()


def run_config(bars: list[MarketBar], fast: int, slow: int) -> list[tuple[datetime, float]]:
    ema_cross.FAST = fast
    ema_cross.SLOW = slow
    spec = engine.BacktestSpec(
        symbol="XAUUSD.",
        point_size=Decimal("0.01"),
        slippage_points=Decimal("2"),
        commission_per_round_trip=Decimal("0"),
        strategy_id="ema_cross_v1",
        strategy_version="1",
        timeframe=Timeframe.M5,
    )
    result = engine.run_backtest(bars, spec)
    return [(t.exit_time_utc, float(t.net_pnl_price_units)) for t in result.trades]


def block_edges(bars: list[MarketBar], n: int) -> list[datetime]:
    step = len(bars) / n
    return [bars[min(len(bars) - 1, int(k * step))].time_utc for k in range(1, n)]


def to_blocks(trades, edges):
    sums = [0.0] * (len(edges) + 1)
    by_block = [[] for _ in range(len(edges) + 1)]
    for when, pnl in trades:
        idx = min(len(edges), bisect_right(edges, when))
        sums[idx] += pnl
        by_block[idx].append(pnl)
    return sums, by_block


def cscv_pbo(matrix: list[list[float]]) -> dict:
    s = len(matrix)
    t = len(matrix[0])
    half = t // 2
    hits = 0
    total = 0
    for is_idx in combinations(range(t), half):
        is_set = set(is_idx)
        is_sum = [sum(matrix[k][b] for b in is_set) for k in range(s)]
        best = max(range(s), key=lambda k: is_sum[k])
        oos_sum = [sum(matrix[k][b] for b in range(t) if b not in is_set) for k in range(s)]
        rank = 1 + sum(1 for k in range(s) if oos_sum[k] > oos_sum[best])
        omega = rank / (s + 1)
        logit = math.log(omega / (1 - omega))
        hits += 1 if logit <= 0 else 0
        total += 1
    return {"splits": total, "pbo": hits / total if total else None, "configs": s, "blocks": t}


def psr(values: list[float]) -> float:
    n = len(values)
    mean = statistics.fmean(values)
    sd = statistics.pstdev(values)
    if sd == 0:
        return 0.0
    sr = mean / sd
    m3 = statistics.fmean([(v - mean) ** 3 for v in values])
    m4 = statistics.fmean([(v - mean) ** 4 for v in values])
    skew, kurt = m3 / sd**3, m4 / sd**4
    denom = 1 - skew * sr + ((kurt - 1) / 4) * sr**2
    return 0.5 * (1 + math.erf((sr * math.sqrt(n - 1) / math.sqrt(denom)) / math.sqrt(2))) if denom > 0 else 0.0


def bootstrap(values: list[float], rng: random.Random) -> list[float]:
    n = len(values)
    means = sorted(statistics.fmean(rng.choices(values, k=n)) for _ in range(RESAMPLES))
    return [means[int(0.025 * (len(means) - 1))], means[int(0.975 * (len(means) - 1))]]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", type=Path, default=ROOT / "data" / "research" / "xauusd_research.sqlite3")
    parser.add_argument("--out", type=Path, default=ROOT / "research" / "block2b" / "results.json")
    args = parser.parse_args(argv)

    bars = load_bars(args.db, "XAUUSD.")
    edges = block_edges(bars, BLOCKS)
    per_config = []
    matrix = []
    by_block_all = []
    for fast, slow in GRID:
        trades = run_config(bars, fast, slow)
        sums, by_block = to_blocks(trades, edges)
        per_config.append(
            {
                "fast": fast,
                "slow": slow,
                "trades": len(trades),
                "net_pnl": sum(p for _, p in trades),
                "mean_pnl": statistics.fmean([p for _, p in trades]) if trades else 0.0,
            }
        )
        matrix.append(sums)
        by_block_all.append(by_block)

    pbo = cscv_pbo(matrix)

    rng = random.Random(SEED)
    folds = []
    oos_values: list[float] = []
    for start in range(BLOCKS - IS_BLOCKS):
        test = start + IS_BLOCKS
        is_blocks = range(start, start + IS_BLOCKS)
        is_sum = [sum(matrix[k][b] for b in is_blocks) for k in range(len(GRID))]
        best = max(range(len(GRID)), key=lambda k: is_sum[k])
        folds.append({"test_block": test, "selected": GRID[best], "is_pnl": is_sum[best], "oos_pnl": matrix[best][test]})
        oos_values.extend(by_block_all[best][test])

    oos_mean = statistics.fmean(oos_values) if oos_values else 0.0
    oos_sd = statistics.pstdev(oos_values) if len(oos_values) > 1 else 0.0
    oos_psr = psr(oos_values) if len(oos_values) > 2 else 0.0
    ci = bootstrap(oos_values, rng) if len(oos_values) > 2 else [None, None]

    if oos_mean > 0 and oos_psr > 0.95 and pbo["pbo"] is not None and pbo["pbo"] < 0.5:
        verdict = "EDGE_CONFIRMED"
    elif oos_mean <= 0:
        verdict = "NO_EDGE"
    else:
        verdict = "INCONCLUSIVE"

    out = {
        "grid": GRID,
        "bars_m5": len(bars),
        "blocks": BLOCKS,
        "is_blocks": IS_BLOCKS,
        "costs": {"point_size": 0.01, "slippage_points": 2, "commission": 0, "spread": "per_bar"},
        "configs": per_config,
        "cscv": pbo,
        "walk_forward": {"folds": folds, "oos_trades": len(oos_values), "oos_mean": oos_mean, "oos_sd": oos_sd, "oos_psr": oos_psr, "bootstrap_ci95": ci},
        "verdict": verdict,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"verdict": verdict, "pbo": pbo["pbo"], "oos_mean": oos_mean, "oos_psr": oos_psr, "out": str(args.out)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
