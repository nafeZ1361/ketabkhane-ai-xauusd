"""Run a deterministic offline backtest from an existing Guardian SQLite database.

Example:
python scripts/backtest.py --db data/guardian.sqlite3 --as-of 2026-11-20T21:00:00Z \
  --revision <git-sha> --initial-equity 10000 --risk-fraction 0.0025 \
  --value-per-point-lot 1 --lot-step 0.01 --min-lot 0.01 --max-lot 10 \
  --point-size 0.01 --stop-points 300 --reward-multiple 2 \
  --spread-stress-points 0 --slippage-points 1 --fee-per-lot-per-side 0 \
  --output-dir reports/backtest-run-001

The database is opened read-only. The output directory must not already exist.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sqlite3
import sys
import tempfile
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from guardian.application.backtest_service import BacktestService  # noqa: E402
from guardian.contracts.market import Timeframe  # noqa: E402
from guardian.domain.backtest import (  # noqa: E402
    BacktestError,
    BacktestSpec,
    render_markdown_report,
)
from guardian.domain.risk import RiskError, RiskSpec  # noqa: E402


def _decimal_arg(text: str) -> Decimal:
    try:
        value = Decimal(text)
    except InvalidOperation as exc:
        raise argparse.ArgumentTypeError(f"invalid Decimal: {text!r}") from exc
    if not value.is_finite():
        raise argparse.ArgumentTypeError("Decimal must be finite")
    return value


def _aware_arg(text: str) -> datetime:
    try:
        value = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"invalid ISO-8601 timestamp: {text!r}") from exc
    if value.tzinfo is None or value.utcoffset() is None:
        raise argparse.ArgumentTypeError("--as-of must include a UTC offset")
    return value


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run the Guardian research-only Phase 6 backtest.")
    parser.add_argument("--db", required=True, help="existing Guardian SQLite database")
    parser.add_argument("--symbol", default="XAUUSD.")
    parser.add_argument("--as-of", required=True, type=_aware_arg, help="closed-bar cutoff, ISO-8601 with offset")
    parser.add_argument("--revision", required=True, help="exact hexadecimal Git commit SHA")
    parser.add_argument("--initial-equity", required=True, type=_decimal_arg)
    parser.add_argument("--risk-fraction", required=True, type=_decimal_arg)
    parser.add_argument("--value-per-point-lot", required=True, type=_decimal_arg)
    parser.add_argument("--lot-step", required=True, type=_decimal_arg)
    parser.add_argument("--min-lot", required=True, type=_decimal_arg)
    parser.add_argument("--max-lot", required=True, type=_decimal_arg)
    parser.add_argument("--point-size", required=True, type=_decimal_arg)
    parser.add_argument("--stop-points", required=True, type=_decimal_arg)
    parser.add_argument("--reward-multiple", required=True, type=_decimal_arg)
    parser.add_argument("--spread-stress-points", required=True, type=_decimal_arg)
    parser.add_argument("--slippage-points", required=True, type=_decimal_arg)
    parser.add_argument("--fee-per-lot-per-side", required=True, type=_decimal_arg)
    parser.add_argument("--output-dir", required=True, help="new directory; existing paths are never overwritten")
    return parser


def _publish(result, output_dir: Path) -> None:
    target = output_dir.resolve()
    parent = target.parent
    if not parent.is_dir():
        raise BacktestError(f"output parent does not exist: {parent}")
    if target.exists():
        raise BacktestError(f"output directory already exists; refusing overwrite: {target}")

    json_bytes = (json.dumps(result.as_dict(), sort_keys=True, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    markdown_bytes = render_markdown_report(result).encode("utf-8")
    json_hash = hashlib.sha256(json_bytes).hexdigest()
    markdown_hash = hashlib.sha256(markdown_bytes).hexdigest()

    stage = Path(tempfile.mkdtemp(prefix=".guardian-backtest-", dir=str(parent)))
    try:
        (stage / "report.json").write_bytes(json_bytes)
        (stage / "report.md").write_bytes(markdown_bytes)
        (stage / "report.json.sha256").write_text(f"{json_hash}  report.json\n", encoding="ascii")
        (stage / "report.md.sha256").write_text(f"{markdown_hash}  report.md\n", encoding="ascii")
        # Same-volume directory rename publishes the complete package as one unit.
        if target.exists():
            raise BacktestError(f"output directory appeared during run: {target}")
        stage.rename(target)
    except Exception:
        if stage.exists():
            import shutil
            shutil.rmtree(stage, ignore_errors=True)
        raise


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    db_path = Path(args.db).expanduser().resolve()
    if not db_path.is_file():
        print(f"database does not exist: {db_path}", file=sys.stderr)
        return 1

    try:
        risk = RiskSpec(
            risk_fraction=args.risk_fraction,
            value_per_point_lot=args.value_per_point_lot,
            lot_step=args.lot_step,
            min_lot=args.min_lot,
            max_lot=args.max_lot,
        )
        spec = BacktestSpec(
            symbol=args.symbol,
            timeframe=Timeframe.M5,
            as_of_utc=args.as_of,
            source_revision=args.revision.lower(),
            initial_equity=args.initial_equity,
            risk_spec=risk,
            point_size=args.point_size,
            stop_points=args.stop_points,
            reward_multiple=args.reward_multiple,
            spread_stress_points=args.spread_stress_points,
            slippage_points=args.slippage_points,
            fee_per_lot_per_side=args.fee_per_lot_per_side,
        )
        uri = db_path.as_posix()
        conn = sqlite3.connect(f"file:{uri}?mode=ro", uri=True)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA query_only = ON")
        try:
            result = BacktestService(conn).run(spec)
        finally:
            conn.close()
        _publish(result, Path(args.output_dir))
        print(json.dumps({
            "status": "OK",
            "report_sha256": result.report_sha256,
            "bars": result.bars_count,
            "trades": result.metrics["trade_count"],
            "output_dir": str(Path(args.output_dir).resolve()),
        }, sort_keys=True))
        return 0
    except (BacktestError, RiskError, sqlite3.Error, OSError, ValueError) as exc:
        print(f"BACKTEST_BLOCKED: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
