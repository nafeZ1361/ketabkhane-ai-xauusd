"""Descriptive statistics for one deterministic backtest report.

Computes per-trade Sharpe, skew/kurtosis, the probabilistic Sharpe ratio (PSR),
and a seeded bootstrap confidence interval for mean P&L. PBO is deliberately not
computed: the engine exposes a single fixed EMA 20/50 configuration, and a
post-hoc parameter grid would not be a pre-registered CSCV experiment.
"""

from __future__ import annotations

import argparse
import json
import math
import random
import statistics
from pathlib import Path


def _cdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def _moments(values: list[float]) -> tuple[float, float, float, float]:
    n = len(values)
    mean = statistics.fmean(values)
    var = statistics.fmean([(v - mean) ** 2 for v in values])
    sd = math.sqrt(var)
    if sd == 0:
        return mean, sd, 0.0, 3.0
    m3 = statistics.fmean([(v - mean) ** 3 for v in values])
    m4 = statistics.fmean([(v - mean) ** 4 for v in values])
    return mean, sd, m3 / sd**3, m4 / sd**4


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="PSR/DSR and bootstrap CI for one backtest report")
    parser.add_argument("--report", type=Path, required=True)
    parser.add_argument("--json", type=Path, default=None)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--resamples", type=int, default=10000)
    args = parser.parse_args(argv)

    payload = json.loads(args.report.read_text(encoding="utf-8"))
    trades = payload["result"]["trades"]
    pnl = [float(t["net_pnl_price_units"]) for t in trades]
    n = len(pnl)
    if n < 2:
        print(json.dumps({"status": "BLOCKED", "error": "fewer than 2 trades"}))
        return 2

    mean, sd, skew, kurt = _moments(pnl)
    sr = mean / sd if sd else 0.0
    denom = 1.0 - skew * sr + ((kurt - 1.0) / 4.0) * sr**2
    psr = _cdf(sr * math.sqrt(n - 1) / math.sqrt(denom)) if denom > 0 else 0.0

    rng = random.Random(args.seed)
    means = []
    for _ in range(args.resamples):
        means.append(statistics.fmean(rng.choices(pnl, k=n)))
    means.sort()
    lo = means[int(0.025 * (len(means) - 1))]
    hi = means[int(0.975 * (len(means) - 1))]

    out = {
        "trades": n,
        "mean_pnl_price_units": mean,
        "sd_pnl_price_units": sd,
        "per_trade_sharpe": sr,
        "skew": skew,
        "kurtosis": kurt,
        "psr_vs_zero": psr,
        "dsr_trials": 1,
        "dsr": psr,
        "bootstrap": {"resamples": args.resamples, "seed": args.seed, "mean_ci95": [lo, hi]},
        "pbo": "NOT_COMPUTED",
        "pbo_reason": "single fixed EMA 20/50 configuration; CSCV needs >=2 pre-registered configurations",
    }
    text = json.dumps(out, indent=2, ensure_ascii=False) + "\n"
    if args.json:
        args.json.write_text(text, encoding="utf-8", newline="\n")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
