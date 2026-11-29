"""Read-only Phase 7 monitoring CLI. No broker or execution APIs."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from guardian.monitoring import MonitoringError, parse_observation_time, run_monitoring  # noqa: E402


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Read-only Guardian operational monitoring")
    parser.add_argument("--db", type=Path, default=ROOT / "data" / "guardian.sqlite3")
    parser.add_argument("--config", type=Path, default=ROOT / "configs" / "config.toml")
    parser.add_argument("--worker-state", type=Path, required=True,
                        help="Supervisor-produced version-1 worker-state JSON (read-only)")
    parser.add_argument("--audit", type=Path, required=True,
                        help="Existing tamper-evident audit JSONL file (read-only)")
    parser.add_argument("--heartbeat-timeout-seconds", type=int, required=True,
                        help="Explicit positive heartbeat age limit; no implicit default")
    parser.add_argument("--now-utc", type=str, default=None,
                        help="Optional timezone-aware ISO-8601 clock for deterministic replay")
    parser.add_argument("--output", type=Path, default=None,
                        help="Optional report path; existing files are never overwritten")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        report = run_monitoring(
            db_path=args.db, settings_path=args.config, worker_state_path=args.worker_state,
            audit_path=args.audit, heartbeat_timeout_s=args.heartbeat_timeout_seconds,
            observed_at_utc=parse_observation_time(args.now_utc),
        )
        rendered = json.dumps(report.to_dict(), indent=2, sort_keys=True, ensure_ascii=False)
        if args.output is not None:
            if args.output.exists():
                raise MonitoringError("report_output_exists")
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(rendered + "\\n", encoding="utf-8")
        print(rendered)
        return {"HEALTHY": 0, "DEGRADED": 1, "BLOCKED": 2}[report.overall_state]
    except Exception as exc:
        # Do not echo exception text: SQLite/config errors can contain local paths or
        # untrusted telemetry. A stable code is safer than raw diagnostic payload.
        print(json.dumps({"overall_state": "BLOCKED", "error": type(exc).__name__}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
