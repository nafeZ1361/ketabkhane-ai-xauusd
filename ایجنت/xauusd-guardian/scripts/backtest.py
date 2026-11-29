"""Offline, read-only historical backtest CLI (Phase 6).

Example:
  python scripts/backtest.py --db data/guardian.sqlite3 --symbol XAUUSD. \
    --point-size 0.01 --slippage-points 1 --commission-per-round-trip 0.02 \
    --out artifacts/backtest

All costs are mandatory inputs. The SQLite database is opened read-only.
No MT5, account, order, network, or execution-process access.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sqlite3
import subprocess
import sys
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from guardian.contracts.market import MarketBar, Timeframe  # noqa: E402
from guardian.domain.backtest import BacktestError, BacktestSpec, canonical_digest, run_backtest  # noqa: E402

QUARANTINED_RUNS = "SELECT run_id FROM feed_runs WHERE status = 'QUARANTINED'"
ASSUMPTIONS = [
    "Historical MT5 OHLC values are BID prices, matching Mt5MarketAdapter.rates().",
    "A signal is known only after its M5 bar closes and fills no earlier than the next available bar open.",
    "One abstract unit position is simulated; lot size, leverage and account equity are not modelled.",
    "Spread is applied adversely to buys using the stored spread_points and explicit point_size.",
    "Explicit slippage_points is applied adversely to every fill; explicit round-trip commission is deducted at exit.",
    "Open positions at the data boundary are closed at the final bar close and marked END_OF_DATA.",
    "P&L, expectancy and drawdown are raw price units per abstract unit, not account-currency values or R-multiples.",
    "Historical gaps and session closures are not interpolated or converted into synthetic bars.",
    "This is a deterministic research model, not a broker fill simulator, forecast, profitability claim or guarantee.",
]


def _decimal_arg(raw: str) -> Decimal:
    try:
        value = Decimal(raw)
    except InvalidOperation as exc:
        raise argparse.ArgumentTypeError("must be a decimal number") from exc
    if not value.is_finite():
        raise argparse.ArgumentTypeError("must be finite")
    return value


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run a deterministic offline EMA 20/50 M5 backtest.")
    parser.add_argument("--db", default=str(ROOT / "data" / "guardian.sqlite3"))
    parser.add_argument("--symbol", default="XAUUSD.")
    parser.add_argument("--point-size", required=True, type=_decimal_arg)
    parser.add_argument("--slippage-points", required=True, type=_decimal_arg)
    parser.add_argument("--commission-per-round-trip", required=True, type=_decimal_arg)
    parser.add_argument("--out", required=True, help="directory for report.json and report.md")
    return parser


def _load_bars(db_path: Path, symbol: str) -> list[MarketBar]:
    # Keep parity with the existing replay harness while enforcing SQLite URI read-only mode.
    uri_path = quote(str(db_path.resolve()).replace("\\", "/"), safe="/:")
    conn = sqlite3.connect(f"file:{uri_path}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    try:
        rows = conn.execute(
            "SELECT symbol,time_utc,open,high,low,close,tick_volume,spread_points,real_volume "
            "FROM bars WHERE timeframe = ? AND symbol = ? "
            f"AND run_id NOT IN ({QUARANTINED_RUNS}) ORDER BY time_utc",
            (Timeframe.M5.value, symbol),
        ).fetchall()
        bars: list[MarketBar] = []
        for row in rows:
            bars.append(MarketBar(
                symbol=row["symbol"],
                timeframe=Timeframe.M5,
                time_utc=datetime.fromisoformat(row["time_utc"]),
                open=row["open"],
                high=row["high"],
                low=row["low"],
                close=row["close"],
                tick_volume=row["tick_volume"],
                spread_points=row["spread_points"],
                real_volume=row["real_volume"],
            ))
        return bars
    finally:
        conn.close()


def _revision() -> str:
    completed = subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=10,
        check=True,
    )
    revision = completed.stdout.strip()
    if not revision:
        raise BacktestError("could not resolve software revision")
    return revision


def _markdown(report: dict[str, object]) -> str:
    result = report["result"]
    metrics = result["metrics"]
    lines = [
        "# Historical backtest report",
        "",
        f"- generated_utc: `{report['generated_utc']}`",
        f"- software_revision: `{report['software_revision']}`",
        f"- symbol/timeframe: `{result['symbol']}/{result['timeframe']}`",
        f"- input_sha256: `{result['input_sha256']}`",
        f"- content_sha256: `{report['content_sha256']}`",
        "",
        "## Results",
        "",
        "| Metric | Value |",
        "|---|---:|",
    ]
    for key, value in metrics.items():
        lines.append(f"| {key} | {value if value is not None else 'undefined'} |")
    lines.extend(["", "## Assumptions and limitations", ""])
    for item in report["assumptions"]:
        lines.append(f"- {item}")
    lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        spec = BacktestSpec(
            symbol=args.symbol,
            point_size=args.point_size,
            slippage_points=args.slippage_points,
            commission_per_round_trip=args.commission_per_round_trip,
        )
        bars = _load_bars(Path(args.db), args.symbol)
        result = run_backtest(bars, spec)
        report: dict[str, object] = {
            "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "software_revision": _revision(),
            "source": {"database_path": str(Path(args.db)), "read_only": True},
            "specification": {
                "symbol": spec.symbol,
                "strategy_id": spec.strategy_id,
                "strategy_version": spec.strategy_version,
                "timeframe": spec.timeframe.value,
                "point_size": format(spec.point_size, "f"),
                "slippage_points": format(spec.slippage_points, "f"),
                "commission_per_round_trip": format(spec.commission_per_round_trip, "f"),
            },
            "assumptions": ASSUMPTIONS,
            "result": result.as_dict(),
        }
        digest_payload = {key: value for key, value in report.items() if key != "generated_utc"}
        report["content_sha256"] = canonical_digest(digest_payload)
        out = Path(args.out)
        out.mkdir(parents=True, exist_ok=True)
        json_path = out / "report.json"
        markdown_path = out / "report.md"
        json_path.write_text(json.dumps(report, sort_keys=True, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        markdown_path.write_text(_markdown(report), encoding="utf-8")
        print(json.dumps({
            "status": "OK",
            "content_sha256": report["content_sha256"],
            "report_json": str(json_path),
            "report_markdown": str(markdown_path),
            "bars_seen": result.bars_seen,
            "signals_seen": result.signals_seen,
            "trades": len(result.trades),
        }, sort_keys=True))
        return 0
    except (BacktestError, sqlite3.Error, OSError, ValueError, subprocess.SubprocessError) as exc:
        print(json.dumps({"status": "FAILED", "error": type(exc).__name__, "detail": str(exc)}, sort_keys=True))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
