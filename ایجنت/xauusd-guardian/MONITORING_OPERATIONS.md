# Phase 7 — Monitoring Operations

## 1. Start the restricted worker supervisor (Windows only)

Run from the Guardian project directory:

```powershell
python scripts/worker_supervisor.py --state data/worker-state.json --heartbeat-interval-seconds 5
```

The supervisor launches only the existing F4 restricted worker. It sends an authenticated heartbeat, accepts only the worker's explicit no-execution response, and atomically publishes the exact worker-state schema v1. The F4 worker is rotated after 31 heartbeats because its IPC request budget is bounded at 32; the final request performs an authenticated shutdown. The supervisor then starts a new restricted worker.

Do not create or edit the worker-state JSON manually. A missing, stale, malformed, unauthenticated, or stopped worker state must remain BLOCKED.

## 2. Run read-only monitoring

In a second terminal:

```powershell
python scripts/monitor.py `
  --db data/guardian.sqlite3 `
  --config configs/config.toml `
  --worker-state data/worker-state.json `
  --audit <existing-tamper-evident-audit.jsonl> `
  --heartbeat-timeout-seconds 30 `
  --output artifacts/monitoring/report.json
```

Replace the audit placeholder with the path to the existing tamper-evident JSONL audit trail. The monitor never creates an audit trail or worker state. The heartbeat timeout is mandatory and must be greater than the configured heartbeat interval plus expected scheduling delay.

For deterministic replay, supply a timezone-aware clock:

```powershell
--now-utc 2026-11-29T17:30:00Z
```

Omit `--now-utc` during normal operation; the monitor captures one UTC observation time per run.

## 3. Outputs and exit codes

The output path creates four files without overwriting existing files:

- `report.json` — canonical redacted report, input snapshot, source digests and report digest
- `report.md` — human-readable metric and alert summary
- `report.json.sha256` — JSON report checksum
- `report.md.sha256` — Markdown report checksum

| Exit code | Meaning |
|---:|---|
| 0 | HEALTHY |
| 1 | DEGRADED |
| 2 | BLOCKED or invalid invocation |

A BLOCKED report is an expected fail-closed outcome when any required source is missing or invalid. Do not treat it as a successful health check.

## 4. Safety boundary

- SQLite opens with `mode=ro` and `PRAGMA query_only=ON`; monitoring performs no database writes or migrations.
- The audit trail is verified read-only. Raw audit messages and payloads are never included in reports.
- Worker state is produced only by the authenticated restricted-worker supervisor; the monitor only reads it.
- No MT5 import, broker connection, account financial read, order construction/submission, DEMO activation, or LIVE capability is used.
- The monitor does not infer missing values, repair telemetry, delete files, or overwrite reports.