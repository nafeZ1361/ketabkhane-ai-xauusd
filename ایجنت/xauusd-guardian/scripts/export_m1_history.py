"""Export the maximum genuinely available M1 history for one symbol.

Read-only. The exporter asks the terminal for bars, writes exactly what it got,
and never fills, interpolates, merges or sorts. The output is an MT5-style TSV
(`<DATE> <TIME> <OPEN> <HIGH> <LOW> <CLOSE> <TICKVOL> <VOL> <SPREAD>`) so the
existing validator can read it unchanged.

Timestamps are the broker's server clock, rendered from the epoch MetaTrader
returns. They are *not* UTC and the exporter does not pretend otherwise; the
timezone question is answered separately, with evidence.

Usage::

    python scripts/export_m1_history.py --symbol XAUUSD. --out data/raw/aronmarkets_xauusd_m1_<range>.tsv
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Sequence

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT / "src") not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT / "src"))

SCHEMA = "guardian.m1_export.v1"
HEADER = "<DATE>\t<TIME>\t<OPEN>\t<HIGH>\t<LOW>\t<CLOSE>\t<TICKVOL>\t<VOL>\t<SPREAD>"
TIMEFRAME_M1 = 1

Provider = Callable[[int, int], Sequence[dict[str, Any]]]


def _utc_stamp(epoch: int) -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(epoch))


def server_stamp(epoch: int) -> tuple[str, str]:
    """Render an MT5 UTC epoch as UTC (no broker-offset conversion)."""

    moment = datetime.fromtimestamp(epoch, tz=timezone.utc)
    return moment.strftime("%Y.%m.%d"), moment.strftime("%H:%M:%S")


def render_row(bar: dict[str, Any], digits: int) -> str:
    day, clock = server_stamp(int(bar["time"]))
    fmt = f"{{:.{digits}f}}"
    return "\t".join(
        [
            day,
            clock,
            fmt.format(float(bar["open"])),
            fmt.format(float(bar["high"])),
            fmt.format(float(bar["low"])),
            fmt.format(float(bar["close"])),
            str(int(bar["tick_volume"])),
            str(int(bar["real_volume"])),
            str(int(bar["spread"])),
        ]
    )


def year_windows(first_year: int, last_year: int) -> list[tuple[int, int, int]]:
    """``(year, start_epoch, end_epoch)`` covering whole years, inclusive."""

    windows = []
    for year in range(first_year, last_year + 1):
        start = int(datetime(year, 1, 1, tzinfo=timezone.utc).timestamp())
        end = int(datetime(year + 1, 1, 1, tzinfo=timezone.utc).timestamp())
        windows.append((year, start, end))
    return windows


def discover_first_year(provider: Provider, now_epoch: int, max_years: int) -> tuple[int, list[dict[str, Any]]]:
    """Walk backwards until a year returns at least one bar.

    Two one-week probes per year (January and July) so a year that only starts in
    summer is not mistaken for empty.
    """

    probes: list[dict[str, Any]] = []
    current = datetime.fromtimestamp(now_epoch, tz=timezone.utc).year
    for year in range(current, current - max_years, -1):
        found = 0
        for month, day in ((1, 2), (7, 2)):
            start = int(datetime(year, month, day, tzinfo=timezone.utc).timestamp())
            end = start + 7 * 86400
            bars = provider(start, end)
            found += len(bars)
            probes.append({"year": year, "probe_start": _utc_stamp(start), "bars": len(bars)})
        if found:
            return year, probes
    return current, probes


def collect(provider: Provider, first_year: int, last_year: int) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Fetch year by year and concatenate without sorting or filling."""

    bars: list[dict[str, Any]] = []
    counts: list[dict[str, Any]] = []
    for year, start, end in year_windows(first_year, last_year):
        chunk = list(provider(start, end))
        counts.append({"year": year, "bars": len(chunk)})
        bars.extend(chunk)
    return bars, counts


def verify_monotonic(bars: Sequence[dict[str, Any]]) -> list[int]:
    """Indices where the sequence fails to increase strictly. Empty means clean."""

    problems: list[int] = []
    previous: int | None = None
    for index, bar in enumerate(bars):
        moment = int(bar["time"])
        if previous is not None and moment <= previous:
            problems.append(index)
        previous = moment
    return problems


def build_output(bars: Sequence[dict[str, Any]], digits: int) -> str:
    lines = [HEADER]
    lines.extend(render_row(bar, digits) for bar in bars)
    return "\r\n".join(lines) + "\r\n"


def summarise(bars: Sequence[dict[str, Any]], *, symbol: str, csv_sha256: str, extra: dict[str, Any]) -> dict[str, Any]:
    first = int(bars[0]["time"]) if bars else None
    last = int(bars[-1]["time"]) if bars else None
    return {
        "schema": SCHEMA,
        "symbol": symbol,
        "rows": len(bars),
        "first_utc_stamp": server_stamp(first) if first else None,
        "last_utc_stamp": server_stamp(last) if last else None,
        "first_epoch": first,
        "last_epoch": last,
        "csv_sha256": csv_sha256,
        "timebase": "UTC Unix timestamps returned by MetaTrader5 Python API; no broker wall-clock conversion",
        "method": "read-only MetaTrader5 copy_rates_range, one calendar year per call, concatenated "
        "in order with no sorting, filling, interpolation or repair",
        **extra,
    }


def month_density(bars: Sequence[dict[str, Any]]) -> list[dict[str, Any]]:
    """Bars per calendar month versus the minutes in that month.

    A genuine M1 feed reaches roughly 0.6-0.7 of a 24/7 month (the market closes
    at weekends). A period far below that is not M1 - terminals sometimes serve
    one daily bar stamped at a fixed clock time for ranges they do not hold, and
    exporting that as M1 would fabricate history.
    """

    buckets: dict[str, list[int]] = {}
    for bar in bars:
        day, _clock = server_stamp(int(bar["time"]))
        buckets.setdefault(day[:7], []).append(int(bar["time"]))
    rows: list[dict[str, Any]] = []
    for month in sorted(buckets):
        year, number = (int(part) for part in month.split("."))
        start = datetime(year, number, 1, tzinfo=timezone.utc)
        end = datetime(year + (number == 12), (number % 12) + 1, 1, tzinfo=timezone.utc)
        minutes = int((end - start).total_seconds() // 60)
        count = len(buckets[month])
        rows.append({"month": month, "bars": count, "density": round(count / minutes, 6)})
    return rows


def density_problems(rows: Sequence[dict[str, Any]], minimum: float) -> list[str]:
    return [
        f"{row['month']}: {row['bars']} bars, density {row['density']:.4f} < {minimum}"
        for row in rows
        if row["density"] < minimum
    ]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Export available M1 history, read-only")
    parser.add_argument("--symbol", default="XAUUSD.")
    parser.add_argument("--out", required=True)
    parser.add_argument("--summary", default="")
    parser.add_argument("--max-years", type=int, default=20)
    parser.add_argument("--digits", type=int, default=2)
    parser.add_argument("--start", default="", help="ISO date to start from (YYYY-MM-DD); default: auto-discover")
    parser.add_argument(
        "--min-month-density",
        type=float,
        default=0.05,
        help="abort if any month falls below this bars-per-minute ratio (placeholder history)",
    )
    args = parser.parse_args(argv)

    from guardian.adapters.mt5_readonly import Mt5ReadOnlyAdapter

    adapter = Mt5ReadOnlyAdapter()
    adapter.attach()
    try:
        terminal = adapter.terminal_details()
        account = adapter.account_identity()
        if not adapter.select_symbol(args.symbol):
            raise SystemExit(f"symbol {args.symbol!r} could not be selected")
        details = adapter.symbol_details(args.symbol)
        digits = int(details["digits"]) if details and details.get("digits") is not None else args.digits

        def provider(start: int, end: int) -> list[dict[str, Any]]:
            return adapter.copy_rates_range(args.symbol, TIMEFRAME_M1, start, end)

        now_epoch = int(time.time())
        if args.start:
            start_dt = datetime.fromisoformat(args.start).replace(tzinfo=timezone.utc)
            first_year = start_dt.year
            probes = [{"manual_start": args.start}]
        else:
            first_year, probes = discover_first_year(provider, now_epoch, args.max_years)
        last_year = datetime.fromtimestamp(now_epoch, tz=timezone.utc).year
        bars, per_year = collect(provider, first_year, last_year)
        if args.start:
            floor_epoch = int(datetime.fromisoformat(args.start).replace(tzinfo=timezone.utc).timestamp())
            bars = [bar for bar in bars if int(bar["time"]) >= floor_epoch]
    finally:
        adapter.detach()

    if not bars:
        print(json.dumps({"error": "terminal returned no M1 bars", "probes": probes}, indent=2))
        return 3

    density = month_density(bars)
    bad = density_problems(density, args.min_month_density)
    if bad:
        print(
            json.dumps(
                {
                    "error": "refusing to export: the terminal does not hold M1 for these months",
                    "months": bad,
                    "hint": "narrow --start to the first month with genuine M1 density; no file was written",
                },
                indent=2,
            )
        )
        return 4

    text = build_output(bars, digits)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8", newline="")
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()

    summary = summarise(
        bars,
        symbol=args.symbol,
        csv_sha256=digest,
        extra={
            "terminal": terminal,
            "account_identity": account,
            "symbol_details": details,
            "digits": digits,
            "probes": probes,
            "per_year": per_year,
            "month_density": density,
            "non_increasing_indices": verify_monotonic(bars),
            "exported_utc": _utc_stamp(now_epoch),
            "output_path": str(out),
            "bytes": len(text.encode("utf-8")),
        },
    )
    summary_path = Path(args.summary) if args.summary else out.with_suffix(".summary.json")
    summary_path.write_text(json.dumps(summary, indent=2, sort_keys=True, default=str) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"rows": len(bars), "sha256": digest, "out": str(out), "summary": str(summary_path)}, indent=2))
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
