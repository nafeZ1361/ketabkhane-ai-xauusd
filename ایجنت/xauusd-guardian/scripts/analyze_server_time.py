"""Verify MT5 UTC timestamp semantics and keep broker wall-clock calibration separate.

The analysis has two independent halves:

* **Historical bars** - MT5 Python API bar timestamps are UTC Unix epochs. The
  exported date/time columns are therefore UTC, not the broker's displayed
  wall clock. DST seam analysis on those UTC columns cannot identify broker DST.
* **Present** - the optional Python probe reports tick UTC timestamp/feed age
  only. The MQL5 script tools/mt5/GuardianServerClockProbe.mq5 measures
  TimeTradeServer against TimeGMT and TimeLocal for broker wall-clock offset.

The output is evidence, so the exit code reflects whether the analysis ran, not
whether the answer was pleasing: a MIXED verdict exits 0 and records the
blocker.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT / "src") not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT / "src"))

from guardian.domain.market import server_time_rules as rules  # noqa: E402

SCHEMA = "guardian.server_time_analysis.v2"


def first_hour_by_day(path: Path) -> dict[str, int]:
    """First bar hour for each calendar day, streamed; the file is never modified."""

    seen: dict[str, int] = {}
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        handle.readline()
        for line in handle:
            if not line.strip():
                continue
            head = line.split("\t", 2)
            if len(head) < 3:
                continue
            day, clock = head[0], head[1]
            if day not in seen:
                seen[day] = int(clock[0:2])
    return seen


def probe_live(symbol: str) -> dict | None:
    try:
        from guardian.adapters.mt5_readonly import Mt5ReadOnlyAdapter
    except Exception:  # pragma: no cover - import guard for environments without MT5
        return None
    adapter = Mt5ReadOnlyAdapter()
    try:
        adapter.attach()
        return adapter.server_time_probe(symbol)
    except Exception as error:  # pragma: no cover - live environment only
        return {"error": str(error)}
    finally:
        try:
            adapter.detach()
        except Exception:  # pragma: no cover
            pass


def week_open_days(hours: dict[str, int], *, max_gap_days: int = 2) -> dict[str, int]:
    """Only the days that start a trading stretch.

    A calendar day that continues a session which ran past midnight begins with
    a ``00:xx`` bar for reasons that have nothing to do with a DST seam. The
    session open is only visible on days whose predecessors had no bars, so the
    seam and model tests use this subset and the unfiltered histogram is kept
    alongside for transparency.
    """

    ordered = sorted((_parse(text), text, hour) for text, hour in hours.items())
    if not ordered:
        return {}
    openers: dict[str, int] = {}
    previous: object | None = None
    for day, text, hour in ordered:
        if previous is None or (day - previous).days > max_gap_days:  # type: ignore[operator]
            openers[text] = hour
        previous = day
    return openers


def _parse(text: str):
    from datetime import date

    parts = text.replace("-", ".").split(".")
    return date(int(parts[0]), int(parts[1]), int(parts[2]))


def analyse(path: Path, live_probe: dict | None = None) -> dict:
    """Report UTC input semantics; do not infer broker DST from UTC bar dates."""
    rows = first_hour_by_day(path)
    return {
        "schema": "guardian.server_time_analysis.v2",
        "analysed_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "input": {
            "path": str(path),
            "sha256": _sha256(path),
            "days": len(rows),
        },
        "timestamp_semantics": {
            "state": "UTC_BY_MT5_PYTHON_API_CONTRACT",
            "source": "MetaTrader5 Python copy_rates_* time field",
            "meaning": "UTC Unix epoch; exporter renders it in UTC without broker offset",
        },
        "broker_wall_clock": {
            "state": "REQUIRES_MQL5_PROBE",
            "probe": "tools/mt5/GuardianServerClockProbe.mq5",
            "historical_dst": "NOT_INFERABLE_FROM_UTC_BAR_TIMESTAMPS_ALONE",
        },
        "python_tick_probe": live_probe,
        "limits": [
            "tick.time is UTC; its difference from local time.time() is feed age or clock skew, not broker timezone",
            "TimeGMT in MQL5 depends on the computer clock/timezone configuration; verify Windows time synchronization",
            "a live wall-clock probe measures the current offset only; it does not prove historical effective dates",
            "the broker's public seasonal-offset statement is contextual evidence, not proof for every historical server configuration",
        ],
    }

def _histogram(hours: dict[str, int]) -> dict[str, int]:
    counts: dict[int, int] = {}
    for hour in hours.values():
        counts[hour] = counts.get(hour, 0) + 1
    return {str(hour): count for hour, count in sorted(counts.items())}


def _modal(hours: dict[str, int]) -> int:
    counts: dict[int, int] = {}
    for hour in hours.values():
        counts[hour] = counts.get(hour, 0) + 1
    return max(sorted(counts), key=lambda hour: (counts[hour], hour))


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify UTC MT5 timestamps; broker wall-clock is calibrated separately")
    parser.add_argument("path")
    parser.add_argument("--out", default=str(PROJECT_ROOT / "evidence" / "data" / "server_time_analysis.json"))
    parser.add_argument("--probe-mt5", action="store_true")
    parser.add_argument("--symbol", default="XAUUSD.")
    args = parser.parse_args(argv)

    source = Path(args.path)
    if not source.is_file():
        print(json.dumps({"schema": SCHEMA, "error": "missing file"}))
        return 3

    probe = probe_live(args.symbol) if args.probe_mt5 else None
    report = analyse(source, probe)
    text = json.dumps(report, indent=2, sort_keys=True) + "\n"
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8", newline="\n")
    print(json.dumps({"timestamp_state": report["timestamp_semantics"]["state"], "broker_wall_clock": report["broker_wall_clock"]["state"], "out": str(out)}))
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
