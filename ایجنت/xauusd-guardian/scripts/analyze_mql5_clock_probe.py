"""Validate MQL5 GuardianServerClockProbe.csv output."""
from __future__ import annotations

import argparse
import csv
import json
import statistics
from pathlib import Path


def analyse(path: Path) -> dict:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    if not rows:
        raise ValueError("clock probe contains no samples")
    server = [int(row["server_minus_gmt_seconds"]) for row in rows]
    local = [int(row["local_minus_gmt_seconds"]) for row in rows]
    server_local = [int(row["server_minus_local_seconds"]) for row in rows]
    stable = len(set(server)) == 1
    return {
        "schema": "guardian.mql5_clock_probe_analysis.v1",
        "samples": len(rows),
        "server_minus_gmt_seconds": {
            "values": sorted(set(server)),
            "median": statistics.median(server),
            "stable": stable,
        },
        "local_minus_gmt_seconds": {
            "values": sorted(set(local)),
            "median": statistics.median(local),
        },
        "server_minus_local_seconds": {
            "values": sorted(set(server_local)),
            "median": statistics.median(server_local),
        },
        "verdict": "CURRENT_OFFSET_OBSERVED" if stable else "OFFSET_UNSTABLE_REVIEW_CLOCK_SYNC",
        "limitations": [
            "TimeGMT is derived using the computer's configured clock and timezone; verify Windows time synchronization",
            "TimeTradeServer is an estimated current server time; this probe does not establish historical DST effective dates",
            "the result is a present-time observation, not proof that the same rule applied throughout 2017-2026",
        ],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Analyse read-only MQL5 server clock probe")
    parser.add_argument("input")
    parser.add_argument("--out", required=True)
    args = parser.parse_args(argv)
    try:
        result = analyse(Path(args.input))
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(json.dumps({"status": "OK", "verdict": result["verdict"], "out": str(out)}))
        return 0
    except (OSError, ValueError, KeyError) as exc:
        print(json.dumps({"status": "FAILED", "error": str(exc)}))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
