"""Read-only Phase 7 monitoring CLI. No broker or execution APIs."""
from __future__ import annotations

import argparse
import hashlib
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
    parser.add_argument("--symbol", type=str, default="XAUUSD.")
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
            observed_at_utc=parse_observation_time(args.now_utc), symbol=args.symbol,
        )
        if not report.verify_integrity():
            raise MonitoringError("report_integrity_verification_failed")
        payload = report.to_dict()
        rendered = json.dumps(payload, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False) + "\n"
        if args.output is not None:
            if args.output.suffix.lower() != ".json":
                raise MonitoringError("report_output_must_be_json")
            markdown_path = args.output.with_suffix(".md")
            json_hash_path = Path(str(args.output) + ".sha256")
            markdown_hash_path = Path(str(markdown_path) + ".sha256")
            destinations = (args.output, markdown_path, json_hash_path, markdown_hash_path)
            if any(path.exists() for path in destinations):
                raise MonitoringError("report_output_exists")
            args.output.parent.mkdir(parents=True, exist_ok=True)
            markdown_lines = [
                "# Guardian monitoring report",
                "",
                f"- Observed UTC: `{payload['observed_at_utc']}`",
                f"- Overall state: **{payload['overall_state']}**",
                f"- Input SHA-256: `{payload['input_sha256']}`",
                f"- Report SHA-256: `{payload['report_sha256']}`",
                "",
                "| Metric | State | Reason | Source |",
                "|---|---|---|---|",
            ]
            for metric in payload["metrics"]:
                markdown_lines.append(
                    f"| {metric['name']} | {metric['state']} | {metric['reason_code']} | {metric['source']} |"
                )
            markdown_lines.extend(["", "## Alerts", ""])
            if payload["alerts"]:
                markdown_lines.extend(
                    f"- {alert['severity']} — {alert['metric']} — {alert['reason_code']} — {alert['alert_id']}"
                    for alert in payload["alerts"]
                )
            else:
                markdown_lines.append("- No alerts")
            markdown_lines.extend([
                "",
                "All source observations are read-only. Alert timestamps share the single observed UTC clock.",
                "The redacted input snapshot and source digests are embedded in report JSON for independent replay.",
                "",
            ])
            markdown = "\n".join(markdown_lines)
            json_bytes = rendered.encode("utf-8")
            markdown_bytes = markdown.encode("utf-8")
            args.output.write_bytes(json_bytes)
            markdown_path.write_bytes(markdown_bytes)
            json_hash = hashlib.sha256(json_bytes).hexdigest()
            markdown_hash = hashlib.sha256(markdown_bytes).hexdigest()
            json_hash_path.write_text(f"{json_hash}  {args.output.name}\n", encoding="ascii")
            markdown_hash_path.write_text(f"{markdown_hash}  {markdown_path.name}\n", encoding="ascii")
        print(rendered, end="")
        return {"HEALTHY": 0, "DEGRADED": 1, "BLOCKED": 2}[report.overall_state]
    except Exception as exc:
        # Do not echo exception text: SQLite/config errors can contain local paths or
        # untrusted telemetry. A stable code is safer than raw diagnostic payload.
        print(json.dumps({"overall_state": "BLOCKED", "error": type(exc).__name__}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
