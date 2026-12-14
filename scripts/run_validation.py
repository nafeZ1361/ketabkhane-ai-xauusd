#!/usr/bin/env python3
"""End-to-end validation runner (A2.5 wiring — DEC-2026-036).

Until this script existed, ``validation/splits.py``, ``validation/stats.py``
and ``config/gates.yaml`` were only exercised by unit tests and nothing in the
repository produced ledger rows under ``scripts/``. This runner wires them:

  1. load candles (CSV/TSV, server time -> UTC),
  2. walk-forward splits with purge/embargo (``validation.splits.walk_forward``),
  3. per split: backtest the *test window* with the training tail as warm-up
     (trades kept only when opened inside the test window — no leakage),
     compute metrics, PSR vs 0, moving-block bootstrap CI for profit factor,
  4. optional PBO via CSCV when ``--returns-matrix`` (JSON T x N) is given,
  5. apply the pre-registered gates (``config/gates.yaml``) via
     ``validation.stats.gates_report``; single-run verdict via
     ``validation.verdict.evaluate`` (thresholds from the same gates file),
  6. append one provenance-carrying row (seed, data_sha256, gates_sha256) to
     the experiment ledger and write a strict-JSON report.

Deterministic for a fixed ``--seed``; stdlib only.
Exit codes: 0 = report written (whatever the verdict), 2 = invalid input.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for entry in (str(ROOT), str(ROOT / "src")):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from validation import ledger as ledger_mod  # noqa: E402
from validation import stats as stats_mod  # noqa: E402
from validation import verdict as verdict_mod  # noqa: E402
from validation.splits import walk_forward  # noqa: E402
from xauusd_research.backtest import run_backtest  # noqa: E402
from xauusd_research.costs import BrokerProfile  # noqa: E402
from xauusd_research.schema import iter_candles  # noqa: E402
from xauusd_research.strategies import STRATEGY_BY_NAME  # noqa: E402


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def pooled_profit_factor(returns):
    if not returns:
        return 0.0
    gains = sum(r for r in returns if r > 0)
    losses = abs(sum(r for r in returns if r < 0))
    if losses > 0:
        return gains / losses
    return None if gains > 0 else 0.0


def _psr(returns, benchmark=0.0):
    if len(returns) >= 2 and any(r != returns[0] for r in returns):
        return stats_mod.psr(returns, benchmark=benchmark)
    return None


def _bootstrap(returns, gates, seed, n_boot=200):
    block = int(gates.get("bootstrap", {}).get("block_size", 60))
    alpha = float(gates.get("bootstrap", {}).get("alpha", 0.05))
    if len(returns) < block or block < 2:
        return None
    low, high = stats_mod.moving_block_bootstrap_ci(
        returns, stat_fn=stats_mod.profit_factor, block_size=block,
        alpha=alpha, n_boot=n_boot, seed=seed)
    return [low, high]


def run_validation(csv_path, strategy="ma_5_20", profile_path=None, trend_window=None,
                   train_size=240, test_size=120, step=120, purge=20, embargo=10,
                   seed=7, n_trials=1, m_families=1, returns_matrix=None,
                   ledger_path=None, out_path=None, gates_path=None):
    csv_path = Path(csv_path)
    if not csv_path.is_file():
        raise FileNotFoundError(f"input file not found: {csv_path}")
    spec = STRATEGY_BY_NAME[strategy]
    profile = BrokerProfile.load(profile_path) if profile_path else None
    gates = stats_mod.load_gates(gates_path)
    if gates.get("bootstrap", {}).get("decision_rule") != "lower_ci_bound":
        raise ValueError("unsupported bootstrap decision_rule in gates.yaml")

    candles = list(iter_candles(csv_path))
    n = len(candles)
    splits = walk_forward(n, train_size, test_size, step=step, purge=purge, embargo=embargo)
    warm_bars = spec.slow + (trend_window or 0)

    windows = []
    all_returns: list[float] = []
    for split in splits:
        test_candles = candles[split.test_start:split.test_stop]
        warm_start = max(split.train_start, split.train_stop - warm_bars)
        warmed = candles[warm_start:split.test_stop]
        result = run_backtest(warmed, spec, profile, trend_window)
        first_test_time = test_candles[0].time
        returns = [t.pnl for t in result.trades if t.entry_time >= first_test_time]
        all_returns.extend(returns)
        windows.append({
            "index": split.index,
            "train": [split.train_start, split.train_stop],
            "test": [split.test_start, split.test_stop],
            "gap": split.gap,
            "trades": len(returns),
            "net_pnl": round(sum(returns), 6),
            "profit_factor": pooled_profit_factor(returns),
            "psr_vs_zero": _psr(returns),
            "pf_ci95": _bootstrap(returns, gates, seed),
        })

    pooled = {
        "trades": len(all_returns),
        "net_pnl": round(sum(all_returns), 6),
        "profit_factor": pooled_profit_factor(all_returns),
        "psr_vs_zero": _psr(all_returns),
        "pf_ci95": _bootstrap(all_returns, gates, seed),
    }

    pbo_value = None
    if returns_matrix:
        pbo_value = stats_mod.pbo_cscv([list(row) for row in returns_matrix], n_splits=8)["pbo"]

    gate_report = stats_mod.gates_report(n_trials=n_trials, m_families=m_families,
                                         pbo_value=pbo_value, gates=gates)
    single_verdict = verdict_mod.evaluate(
        {"trades": pooled["trades"], "profit_factor": pooled["profit_factor"], "max_drawdown": 0.0},
        gates_path=gates_path)

    data_sha = sha256_of(csv_path)
    report = {
        "schema": "validation-report/v1",
        "strategy": spec.name,
        "trend_window": trend_window,
        "profile": profile.describe() if profile else None,
        "data_sha256": data_sha,
        "rows": n,
        "seed": seed,
        "gates_sha256": ledger_mod.gates_sha256(gates_path),
        "split_config": {"train_size": train_size, "test_size": test_size, "step": step,
                         "purge": purge, "embargo": embargo},
        "splits": windows,
        "pooled": pooled,
        "gates": gate_report,
        "verdict": single_verdict,
    }

    record = {
        "spec": spec.name, "family": "walk_forward",
        "metrics": {"trades": pooled["trades"], "net_pnl": pooled["net_pnl"]},
        "verdict": single_verdict, "seed": seed,
        "data_sha256": data_sha, "gates_sha256": report["gates_sha256"],
        "splits": len(splits),
    }
    appended = ledger_mod.append(record, path=ledger_path)
    report["ledger_record_hash"] = appended["record_hash"]

    if out_path is not None:
        out = Path(out_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8")
    return report


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Walk-forward validation runner (A2.5)")
    parser.add_argument("--csv", required=True)
    parser.add_argument("--strategy", default="ma_5_20", choices=sorted(STRATEGY_BY_NAME))
    parser.add_argument("--broker-profile", default=None)
    parser.add_argument("--trend-window", type=int, default=None)
    parser.add_argument("--train", type=int, default=240)
    parser.add_argument("--test", type=int, default=120)
    parser.add_argument("--step", type=int, default=120)
    parser.add_argument("--purge", type=int, default=20)
    parser.add_argument("--embargo", type=int, default=10)
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--n-trials", type=int, default=1)
    parser.add_argument("--m-families", type=int, default=1)
    parser.add_argument("--returns-matrix", default=None, help="JSON file: T x N per-period returns")
    parser.add_argument("--ledger", default=str(ROOT / "docs" / "evidence" / "a4_ledger.jsonl"))
    parser.add_argument("--out", default=None)
    args = parser.parse_args(argv)

    matrix = None
    if args.returns_matrix:
        matrix = json.loads(Path(args.returns_matrix).read_text(encoding="utf-8"))
    try:
        report = run_validation(
            args.csv, strategy=args.strategy, profile_path=args.broker_profile,
            trend_window=args.trend_window, train_size=args.train, test_size=args.test,
            step=args.step, purge=args.purge, embargo=args.embargo, seed=args.seed,
            n_trials=args.n_trials, m_families=args.m_families, returns_matrix=matrix,
            ledger_path=args.ledger, out_path=args.out)
    except (FileNotFoundError, ValueError) as exc:
        print(f"validation runner error: {exc}", file=sys.stderr)
        return 2
    print(json.dumps({"splits": len(report["splits"]), "pooled": report["pooled"],
                      "gates": report["gates"], "verdict": report["verdict"]},
                     ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
