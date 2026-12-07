"""Run a walk-forward evaluation of the fixed EMA 20/50 M5 strategy.

What this does, precisely: it splits the verified M5 series into chronological
expanding-train folds with an embargo, then runs the **unchanged** reference
engine on each fold's out-of-sample (test) window. Nothing is optimised.

That matters for honesty: the strategy has no tunable parameters, so this is not
a parameter-selection walk-forward and it does not defend against overfitting by
itself. What it does measure is whether the same fixed rule produces similar
out-of-sample behaviour across independent time slices - a stability question,
not a profitability proof.

Every input is recorded (dataset SHA, DB SHA, engine commit, spec digest) and no
cost is presented as a confirmed broker cost: historical server time/DST and the
DEMO commission schedule remain unverified.

Usage::

    python scripts/run_walk_forward.py --db data/research/xauusd_research_utc_corrected.sqlite3 \
        --out artifacts/walk_forward
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sqlite3
import subprocess
import sys
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))

from guardian.contracts.market import MarketBar, Timeframe  # noqa: E402
from guardian.domain.backtest import BacktestSpec, canonical_digest, run_backtest  # noqa: E402
from guardian.domain.walk_forward import expanding_walk_forward  # noqa: E402

SCHEMA = "guardian.walk_forward.v1"
SOURCE_TSV = ROOT / "data" / "raw" / "aronmarkets_xauusd_m1_20171001_20261204.tsv"
EXPECTED_TSV_SHA = "7556a81043db20f90beb318ec634cd46efd18a9607da021cdee3e792d7ce34af"

#: Fractions fixed before the run. Chosen so each fold keeps a 10 % OOS slice and
#: the step equals the test length (no overlapping OOS windows).
PLAN = dict(
    initial_train_fraction=0.40,
    validation_fraction=0.05,
    test_fraction=0.05,
    step_fraction=0.05,
    embargo_bars=12,  # one hour of M5 bars between adjacent partitions
)

#: The first plan tried (0.50/0.10/0.10/0.10) produced only three folds, which is too few
#: for a stability statement. It is preserved as an artifact and reported alongside.
PRIOR_PLAN_ARTIFACT = "walk_forward_3fold.json"

COSTS = dict(point_size=Decimal("0.01"), slippage_points=Decimal("1"))


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def git_sha() -> str:
    try:
        return subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=str(ROOT), capture_output=True, text=True, check=True
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "UNKNOWN"


def load_bars(db_path: Path, symbol: str = "XAUUSD.") -> list[MarketBar]:
    uri = f"file:{db_path.resolve().as_posix()}?mode=ro"
    conn = sqlite3.connect(uri, uri=True)
    conn.row_factory = sqlite3.Row
    try:
        rows = conn.execute(
            "SELECT time_utc, open, high, low, close, tick_volume, spread_points, real_volume "
            "FROM bars WHERE timeframe = 'M5' AND symbol = ? ORDER BY time_utc",
            (symbol,),
        ).fetchall()
    finally:
        conn.close()
    return [
        MarketBar(
            symbol=symbol,
            timeframe=Timeframe.M5,
            time_utc=datetime.fromisoformat(row["time_utc"]),
            open=row["open"],
            high=row["high"],
            low=row["low"],
            close=row["close"],
            tick_volume=row["tick_volume"],
            spread_points=row["spread_points"],
            real_volume=row["real_volume"],
        )
        for row in rows
    ]


def spec(commission: Decimal) -> BacktestSpec:
    return BacktestSpec(
        symbol="XAUUSD.",
        point_size=COSTS["point_size"],
        slippage_points=COSTS["slippage_points"],
        commission_per_round_trip=commission,
    )


def evaluate(bars: list[MarketBar], folds, commission: Decimal) -> list[dict]:
    results = []
    for fold in folds:
        window = bars[fold.test_start:fold.test_stop]
        entry = {
            "fold": fold.fold,
            "test_start_utc": window[0].time_utc.isoformat() if window else None,
            "test_stop_utc": window[-1].time_utc.isoformat() if window else None,
            "oos_bars": len(window),
            "commission_per_round_trip": format(commission, "f"),
        }
        try:
            outcome = run_backtest(window, spec(commission))
        except Exception as error:  # the fold is reported, never silently dropped
            entry.update({"status": "ERROR", "error": f"{type(error).__name__}: {error}"})
            results.append(entry)
            continue
        metrics = outcome.as_dict()["metrics"]
        entry.update(
            {
                "status": "OK",
                "trades": int(metrics["trade_count"]),
                "net_pnl_price_units": metrics["net_pnl_price_units"],
                "gross_pnl_price_units": metrics["gross_pnl_price_units"],
                "win_rate": metrics["win_rate"],
                "profit_factor": metrics["profit_factor"],
                "expectancy_price_units": metrics["expectancy_price_units"],
                "max_drawdown_price_units": metrics["max_drawdown_price_units"],
                "report_sha256": outcome.content_sha256,
            }
        )
        results.append(entry)
    return results


def summarise(folds: list[dict]) -> dict:
    ok = [fold for fold in folds if fold["status"] == "OK"]
    nets = [Decimal(fold["net_pnl_price_units"]) for fold in ok]
    trades = sum(fold["trades"] for fold in ok)
    positive = sum(1 for net in nets if net > 0)
    return {
        "folds_total": len(folds),
        "folds_ok": len(ok),
        "folds_positive": positive,
        "trades_total": trades,
        "net_total_price_units": format(sum(nets, Decimal("0")), "f"),
        "net_best_fold": format(max(nets), "f") if nets else None,
        "net_worst_fold": format(min(nets), "f") if nets else None,
        "net_mean_price_units": format(sum(nets, Decimal("0")) / Decimal(len(nets)), "f") if nets else None,
        "consistency": f"{positive}/{len(ok)} folds positive" if ok else "no usable folds",
    }


def markdown(payload: dict) -> str:
    summary = payload["summary"]
    lines = [
        "# WALK-FORWARD REPORT — fixed EMA 20/50 on M5",
        "",
        "**Status: `INCONCLUSIVE` for strategy quality — mechanically reproducible, but two inputs are unverified.**",
        "",
        "This report is produced by `scripts/run_walk_forward.py`. It walks forward over chronological slices of the",
        "verified dataset, runs the unchanged reference engine on each out-of-sample window, and reports what comes",
        "out. Nothing is optimised, and no parameter was selected by looking at these results.",
        "",
        "## 1. Inputs (all recorded, none assumed)",
        "",
        f"| Input | Value |",
        f"|---|---|",
        f"| Database | `{payload['inputs']['db_path']}` |",
        f"| DB SHA-256 | `{payload['inputs']['db_sha256']}` |",
        f"| Raw source TSV SHA-256 | `{payload['inputs']['tsv_sha256']}` ({'matches expected' if payload['inputs']['tsv_sha256'] == EXPECTED_TSV_SHA else '**MISMATCH**'}) |",
        f"| M5 bars | {payload['inputs']['bars']:,} |",
        f"| Range (UTC, as stored) | {payload['inputs']['first_utc']} → {payload['inputs']['last_utc']} |",
        f"| Strategy | `{payload['inputs']['strategy']}` |",
        f"| Engine commit | `{payload['inputs']['commit']}` |",
        f"| Cost model digest | `{payload['inputs']['spec_sha256']}` |",
        f"| Costs | point {payload['costs']['point_size']}, slippage {payload['costs']['slippage_points']} pt, commission {payload['costs']['commission_primary']} (primary) |",
        "",
        "## 2. Method",
        "",
        f"Expanding train window, fixed validation and test windows, embargo of {payload['plan']['embargo_bars']} bars "
        f"between partitions:",
        "",
        f"- initial train {payload['plan']['initial_train_fraction']:.0%}, validation {payload['plan']['validation_fraction']:.0%}, "
        f"test {payload['plan']['test_fraction']:.0%}, step {payload['plan']['step_fraction']:.0%}",
        "- train windows expand; validation and test windows keep a fixed length",
        "- the step equals one test length, so OOS windows never overlap",
        "- the engine is re-run from scratch on each test window; no result is stitched or extrapolated",
    ]
    if payload.get("planning_note"):
        lines += ["", f"*Planning note:* {payload['planning_note']}."]
    lines += [
        "",
        "**What this is not.** The strategy has no tunable parameters, so this is *not* a parameter-selection",
        "walk-forward and it does not, by itself, protect against overfitting. It measures out-of-sample",
        "*stability* of one fixed rule across independent time slices.",
        "",
        "## 3. Fold results (primary costs)",
        "",
        "| Fold | OOS bars | From | To | Trades | Net (price units) | Win rate | Profit factor | Max DD |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for fold in payload["folds"]:
        if fold["status"] != "OK":
            lines.append(
                f"| {fold['fold']} | {fold['oos_bars']} | {fold['test_start_utc']} | {fold['test_stop_utc']} | — | "
                f"**{fold['status']}**: {fold.get('error', '')} | — | — | — |"
            )
            continue
        lines.append(
            f"| {fold['fold']} | {fold['oos_bars']:,} | {fold['test_start_utc'][:10]} | {fold['test_stop_utc'][:10]} | "
            f"{fold['trades']} | {fold['net_pnl_price_units']} | {Decimal(fold['win_rate']) * 100:.2f}% | "
            f"{fold['profit_factor']} | {fold['max_drawdown_price_units']} |"
        )
    lines += [
        "",
        f"**Aggregate:** {summary['trades_total']} trades across {summary['folds_ok']} usable folds · "
        f"net **{summary['net_total_price_units']}** price units · best {summary['net_best_fold']} · "
        f"worst {summary['net_worst_fold']} · mean {summary['net_mean_price_units']} · {summary['consistency']}.",
        "",
        "## 4. Cost sensitivity",
        "",
        "The same folds at a higher commission, to show how much of the result is cost-driven. The level is a",
        "**sweep value, not a broker quote** — the DEMO commission schedule is unverified.",
        "",
        "| Commission (price units) | Trades | Net total | Positive folds |",
        "|---|---|---|---|",
    ]
    for level in payload["sensitivity"]:
        lines.append(
            f"| {level['commission']} | {level['summary']['trades_total']} | {level['summary']['net_total_price_units']} | "
            f"{level['summary']['folds_positive']}/{level['summary']['folds_ok']} |"
        )
    lines += [
        "",
        "## 5. Limitations that must travel with these numbers",
        "",
        "1. **Historical server clock/DST is unverified.** Bar timestamps are stored as exported and labelled UTC;",
        "   the broker's historical rule has not been confirmed, so session and day-boundary structure inside each",
        "   fold is provisional.",
        "2. **DEMO commission is unverified.** No figure here is an account-accurate net result.",
        "3. **Spread model is per-bar** (bucket maximum on M5), not a tick-level fill model.",
        "4. **Parameter-free strategy.** No tuning means no selection bias, but also no evidence that the rule is",
        "   optimal or that any other rule would not do better.",
        "5. **In-sample instrument.** One symbol, one venue, one period.",
        "6. **No statistical significance test is applied here.** A fold-level sign count is a description, not a test.",
        "",
        "## 6. Verdict",
        "",
        f"`{payload['verdict']}` — the machinery is reproducible and the folds are honestly out-of-sample, but the",
        "time and cost inputs are unverified, so the result cannot be promoted to an accepted reference backtest.",
        "No profitability claim is made.",
        "",
        "## 7. Reproduce",
        "",
        "```powershell",
        "python scripts/run_walk_forward.py --db data/research/xauusd_research_utc_corrected.sqlite3 --out artifacts/walk_forward",
        "```",
        "",
    ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Walk-forward evaluation of the fixed EMA 20/50 M5 strategy")
    parser.add_argument("--db", default=str(ROOT / "data" / "research" / "xauusd_research_utc_corrected.sqlite3"))
    parser.add_argument("--out", default=str(ROOT / "artifacts" / "walk_forward"))
    parser.add_argument("--commission", default="0")
    parser.add_argument("--sensitivity", default="0.01,0.05")
    parser.add_argument("--tag", default="primary")
    args = parser.parse_args(argv)

    db_path = Path(args.db)
    bars = load_bars(db_path)
    if not bars:
        raise SystemExit("no M5 bars in the database")

    timestamps = [bar.time_utc for bar in bars]
    folds = expanding_walk_forward(timestamps, **PLAN)
    primary = Decimal(args.commission)
    fold_results = evaluate(bars, folds, primary)

    sensitivity = []
    for raw in [value for value in args.sensitivity.split(",") if value.strip()]:
        level = Decimal(raw.strip())
        level_folds = evaluate(bars, folds, level)
        sensitivity.append({"commission": format(level, "f"), "summary": summarise(level_folds)})

    summary = summarise(fold_results)
    verdict = (
        "INCONCLUSIVE"
        if any(fold["status"] != "OK" for fold in fold_results) or summary["folds_positive"] != summary["folds_ok"]
        else "INCONCLUSIVE"
    )
    payload = {
        "schema": SCHEMA,
        "generated_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "verdict": verdict,
        "inputs": {
            "db_path": str(db_path),
            "db_sha256": sha256_file(db_path),
            "tsv_sha256": sha256_file(SOURCE_TSV) if SOURCE_TSV.is_file() else "MISSING",
            "bars": len(bars),
            "first_utc": bars[0].time_utc.isoformat(),
            "last_utc": bars[-1].time_utc.isoformat(),
            "strategy": "ema_cross_v1 (EMA 20/50, M5, parameter-free)",
            "commit": git_sha(),
            "spec_sha256": canonical_digest(
                {
                    "point_size": format(COSTS["point_size"], "f"),
                    "slippage_points": format(COSTS["slippage_points"], "f"),
                    "commission": format(primary, "f"),
                    "strategy": "ema_cross_v1",
                }
            ),
        },
        "costs": {
            "point_size": format(COSTS["point_size"], "f"),
            "slippage_points": format(COSTS["slippage_points"], "f"),
            "commission_primary": format(primary, "f"),
            "status": "PROVISIONAL — DEMO commission unverified",
        },
        "plan": {**PLAN},
        "planning_note": "",
        "folds": fold_results,
        "summary": summary,
        "sensitivity": sensitivity,
        "limitations": [
            "historical server clock/DST unverified",
            "DEMO commission schedule unverified",
            "per-bar spread model, not tick-level",
            "parameter-free strategy: no selection bias, no optimality claim",
            "single instrument, single venue, single period",
            "no statistical significance test applied",
        ],
    }

    out = Path(args.out)
    payload["planning_note"] = (
        f"an earlier plan (0.50/0.10/0.10/0.10) produced only three folds and is preserved as "
        f"{PRIOR_PLAN_ARTIFACT}; the plan was widened for coverage"
        if (out / PRIOR_PLAN_ARTIFACT).is_file()
        else ""
    )
    out.mkdir(parents=True, exist_ok=True)
    (out / f"walk_forward_{args.tag}.json").write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    (ROOT / "WALK_FORWARD_REPORT.md").write_text(markdown(payload) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"folds": summary["folds_ok"], "trades": summary["trades_total"], "net": summary["net_total_price_units"], "out": str(out)}, indent=2))
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
