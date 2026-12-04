"""Establish, or refuse to establish, the server timezone of an M1 export.

The analysis has two independent halves:

* **Historical** - read every day's first-bar hour from the export, group the days
  whose hour breaks the series' own modal pattern, and test each such seam
  against the EU and US daylight-saving calendars. If every seam matches one
  calendar the export plausibly followed that rule; if seams match different
  calendars in different years the export is a mixture and no single rule
  applies.
* **Present** - optionally probe the live terminal clock once and record the
  offset observed now. That is an observation, not a historical rule.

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

SCHEMA = "guardian.server_time_analysis.v1"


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
    hours = first_hour_by_day(path)
    openers = week_open_days(hours)
    seams = rules.detect_seams(openers)
    classification = rules.classify_seams(seams)
    anchor_model = rules.session_anchor_agreement(openers)

    verdict = classification["verdict"]
    if verdict in ("EU_DST", "US_DST"):
        timezone_state = "PLAUSIBLE_UNVERIFIED"
        reason = (
            "every detected seam lands on the same daylight-saving calendar, which is consistent "
            "with that server rule, but an export alone cannot prove it and no broker document was "
            "available to confirm it"
        )
    elif verdict == "MIXED":
        if anchor_model["verdict"] in ("SUPPORTED", "PARTIAL"):
            timezone_state = "PLAUSIBLE_UNVERIFIED"
            reason = (
                "seams match different calendars, but they coincide exactly with the windows where "
                "a US-anchored session and an EU server clock disagree; that model explains "
                f"{anchor_model['agreement']:.3%} of observed days, which supports the EU server rule "
                "without proving it - no broker document was available and the file carries no offset"
            )
        else:
            timezone_state = "UNVERIFIED"
            reason = (
                "seams match different daylight-saving calendars in different periods, so no single "
                "historical server rule explains the whole file"
            )
    elif verdict == "NO_SEAMS":
        timezone_state = "UNVERIFIED"
        reason = "no seam was detected, so the data contains no clock evidence to classify"
    else:
        timezone_state = "UNVERIFIED"
        reason = "seams exist but do not match either modelled calendar"

    return {
        "schema": SCHEMA,
        "analysed_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "input": {
            "path": str(path),
            "sha256": _sha256(path),
            "days": len(hours),
        },
        "modal_first_hour": _modal(openers),
        "day_universe": {
            "calendar_days": len(hours),
            "week_open_days": len(openers),
            "all_days_first_hour": _histogram(hours),
        },
        "seam_analysis": classification,
        "session_anchor_model": anchor_model,
        "timezone": {
            "state": timezone_state,
            "reason": reason,
            "disallowed_until_resolved": [
                "converting bar timestamps to UTC",
                "evidence-grade reference backtests",
                "any result whose validity depends on the session boundary",
            ],
        },
        "live_probe": live_probe,
        "limits": [
            "the export carries no offset, so only the shape of its clock is observable",
            "a live probe measures the offset now, not the offset during 2016-2026",
            "broker documentation for the correct server would be the authoritative source",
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
    parser = argparse.ArgumentParser(description="Server-time rule analysis for an M1 export")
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
    print(json.dumps({"verdict": report["seam_analysis"]["verdict"], "timezone": report["timezone"]["state"], "out": str(out)}))
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
