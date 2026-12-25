"""Command line entry point."""

from __future__ import annotations

import argparse
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

from .backtest import run_backtest
from .costs import BrokerProfile
from .report import write_manifest, write_summary, write_trades
from .schema import SchemaError, iter_candles, load_candles
from .strategies import STRATEGY_BY_NAME
from .stream import StreamingBacktester
from .timezones import POLICIES
from .validation import StreamingValidator, validate

STREAM_THRESHOLD_BYTES = 64 * 1024 * 1024
DATE_BOUND_FORMAT = "%Y-%m-%d"


def build_parser():
    parser = argparse.ArgumentParser(prog="xauusd-research", description="MVP-1 research pipeline")
    sub = parser.add_subparsers(dest="command", required=True)
    run = sub.add_parser("run", help="validate data, run strategy, write trades")
    run.add_argument("--csv", required=True, help="input CSV/TSV path")
    run.add_argument("--out", required=True, help="output directory")
    run.add_argument("--strategy", default="ma_5_20", choices=sorted(STRATEGY_BY_NAME))
    run.add_argument("--server-tz", default="eu-dst", choices=list(POLICIES),
                     help="broker server timezone policy (default: eu-dst for Europe/Kyiv)")
    run.add_argument("--mode", default="auto", choices=["auto", "stream", "memory"],
                     help="auto streams files larger than 64 MB")
    run.add_argument("--broker-profile", default=None,
                     help="JSON broker profile; enables cost-aware results")
    run.add_argument("--trend-window", type=int, default=None,
                     help="optional long-term trend filter window")
    run.add_argument("--start", default=None,
                     help="first UTC date to trade (YYYY-MM-DD, inclusive)")
    run.add_argument("--end", default=None,
                     help="last UTC date to trade (YYYY-MM-DD, inclusive)")
    return parser


def parse_bound(text, name):
    """Parse a YYYY-MM-DD bound into an aware UTC datetime, or None."""
    if text is None:
        return None
    try:
        naive = datetime.strptime(text.strip(), DATE_BOUND_FORMAT)
    except ValueError:
        raise SchemaError(f"--{name} must be YYYY-MM-DD, got {text!r}")
    return naive.replace(tzinfo=timezone.utc)


def select_range(candles, start=None, end=None):
    """Filter candles to the requested inclusive UTC date range."""
    if start is None and end is None:
        return candles
    stop = end + timedelta(days=1) if end is not None else None
    out = []
    for candle in candles:
        if start is not None and candle.time < start:
            continue
        if stop is not None and candle.time >= stop:
            continue
        out.append(candle)
    return out


def in_range(candle, start=None, end=None):
    if start is not None and candle.time < start:
        return False
    if end is not None and candle.time >= end + timedelta(days=1):
        return False
    return True


def run_pipeline(csv_path, out_dir, strategy_name, server_tz="eu-dst", mode="auto", broker_profile=None,
                 trend_window=None, start=None, end=None):
    started = time.perf_counter()
    path = Path(csv_path)
    if not path.is_file():
        raise SchemaError(f"input file not found: {path}")
    start_bound = parse_bound(start, "start")
    end_bound = parse_bound(end, "end")
    if start_bound is not None and end_bound is not None and end_bound < start_bound:
        raise SchemaError("--end is before --start")
    streaming = mode == "stream" or (mode == "auto" and path.stat().st_size > STREAM_THRESHOLD_BYTES)
    profile = BrokerProfile.load(broker_profile) if broker_profile else None
    spec = STRATEGY_BY_NAME[strategy_name]

    if streaming:
        engine = StreamingBacktester(spec, profile, trend_window)
        validator = StreamingValidator()
        for candle in iter_candles(path, server_tz):
            if not in_range(candle, start_bound, end_bound):
                continue
            validator.feed(candle)
            engine.feed(candle)
        report = validator.report()
        result = engine.finish() if not report.fatal else None
    else:
        candles = select_range(load_candles(path, tz_policy=server_tz), start_bound, end_bound)
        report = validate(candles)
        result = None if report.fatal else run_backtest(candles, spec, profile, trend_window)

    if report.fatal:
        return 2, {"status": "INVALID_DATA",
                   "issues": [{"code": i.code, "message": i.message} for i in report.issues],
                   "rows": report.rows,
                   "resolution": report.resolution}

    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    trades_path = write_trades(result, out / "trades.csv")
    date_range = {"start": start, "end": end}
    summary_path = write_summary(result, report, out / "summary.json", input_path=path,
                                 server_tz=server_tz, profile=profile.describe() if profile else None,
                                 date_range=date_range)
    manifest_path = write_manifest([path], [trades_path, summary_path], out / "manifest.json")
    return 0, {
        "status": "OK",
        "mode": "stream" if streaming else "memory",
        "strategy": spec.name,
        "server_tz": server_tz,
        "cost_label": result.label,
        "broker_profile": profile.profile_id if profile else None,
        "trend_window": trend_window,
        "date_range": date_range,
        "rows": report.rows,
        "metrics": result.metrics,
        "elapsed_seconds": round(time.perf_counter() - started, 3),
        "trades_csv": str(trades_path),
        "manifest": str(manifest_path),
    }


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        code, payload = run_pipeline(args.csv, args.out, args.strategy, args.server_tz,
                                     args.mode, args.broker_profile, args.trend_window,
                                     args.start, args.end)
    except SchemaError as exc:
        print(f"schema error: {exc}", file=sys.stderr)
        return 2
    except ValueError as exc:
        print(f"broker profile error: {exc}", file=sys.stderr)
        return 3
    print(payload.get("status"))
    if code == 0:
        print(f"mode: {payload['mode']}  costs: {payload['cost_label']}  "
              f"trades: {payload['metrics']['trades']}  net_pnl: {payload['metrics']['net_pnl']}  "
              f"elapsed: {payload['elapsed_seconds']}s")
    else:
        for issue in payload.get("issues", []):
            print(f"  {issue['code']}: {issue['message']}")
    return code
