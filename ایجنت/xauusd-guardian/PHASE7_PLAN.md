# PHASE 7 — MONITORING

Status: **ACCEPTED — D-049 (2026-11-29); all nine criteria PASS**
Authority: D-029. Implementation starts only after Phase 6 independent acceptance.

## Mission
Build read-only operational monitoring for data quality, signal health, risk-contract health, process liveness and safety-boundary violations. Monitoring must fail closed on unknown/invalid states and must not expose secrets or account financial fields.

## Frozen telemetry contract — D-048 (2026-11-29)

All observations are read-only. The monitor captures one injected UTC `observed_at_utc` per run; every alert timestamp uses that same clock authority. A caller-supplied `--now-utc` supports exact replay. Missing, malformed, stale, or contradictory source data is never treated as healthy.

| Metric | Source | Type / unit | Validity rule |
|---|---|---|---|
| `data_quality` | SQLite `bars` + `feed_runs`; existing `validate_bars` + `SessionCalendar` | status, bars, gaps, UTC timestamps | Latest M5 series must be non-empty, at least the EMA warmup count, monotonic and valid; quarantined runs excluded; latest run must be OK/DEGRADED; existing configured gap/stale thresholds apply; BLOCKED/FAILED or future data blocks |
| `signal_health` | SQLite `signal_runs` + `signals` | status, count, UTC timestamp | Latest `ema_cross_v1` M5 run must be OK, cover at least the strategy warmup, end exactly at the latest closed M5 bar, and have consistent signal count/direction/finite strength |
| `risk_contract` | TOML `[risk]` through strict `load_settings` | percent, ratio, points, boolean | Risk percent and effective-risk ratio must satisfy the existing config bounds; max spread non-negative; `require_stop_loss=true`; no account balance/equity/margin or position sizing reads |
| `process_liveness` | Caller-supplied version-1 worker-state JSON + read-only OS PID probe | PID, seconds, boolean, integrity RID | Required state file; exact schema; PID exists; state RUNNING; heartbeat age no greater than explicit positive CLI timeout; restricted and IPC-authenticated must both be true; integrity RID must be a non-negative integer. Missing producer/state blocks |
| `clock_sync` | SQLite `time_sync` | status, milliseconds, samples, UTC timestamp | Latest row must be present, well-formed, not future-dated; HIGH is healthy, LOW degraded; missing/contradictory data blocks |
| `safety_boundary` | Tamper-evident JSONL audit trail + SQLite `audit_events` | boolean, record/event counts | Audit file must exist, contain records and verify; critical/violation/execution-attempt events block; never emit raw message or payload |
| `storage_health` | SQLite read-only `quick_check`, page count/size, DB/WAL/SHM sizes, filesystem free bytes, configured quota | status, bytes | quick_check must be `ok`; usage must not exceed configured quota; free bytes must be positive; DB must open read-only |

### Worker-state JSON schema v1

Exact keys only: `schema_version=1`, `pid` (positive integer), `state` (`RUNNING` or `STOPPED`), `heartbeat_utc` (timezone-aware ISO-8601), `restricted` (boolean), `integrity_rid` (non-negative integer), `ipc_authenticated` (boolean). Unknown or missing keys block. The monitor only reads this file; the existing worker/supervisor remains the producer. It does not create or mutate worker state.

### Alert and report rules

- Overall states: HEALTHY, DEGRADED, BLOCKED; precedence BLOCKED > DEGRADED > HEALTHY.
- Alert ID is a stable SHA-256 prefix of metric + reason code + severity; identical alerts are deduplicated.
- All alert timestamps equal the one injected UTC observation time.
- Each metric records source, value type, unit, validity rule, state and reason code.
- The report includes a redacted canonical input snapshot and source digests so another process can reproduce the verdict. Account identifiers, credentials, tokens, balance, equity, margin and profit fields are excluded.
- Heartbeat timeout is an explicit positive CLI input; no hidden timeout default. Storage has no invented soft threshold: over-quota or zero free space blocks.

## Frozen acceptance criteria
1. Every monitored metric has an explicit source, type, unit and validity rule.
2. Stale, missing, malformed or contradictory telemetry produces a deterministic degraded/blocked state; never a false healthy state.
3. Alerts are deduplicated and deterministic; timestamps use one documented clock authority.
4. Logs/metrics cannot expose credentials, account identifiers, tokens, or prohibited financial fields; redaction is mandatory.
5. Monitoring cannot enable DEMO/LIVE, construct orders, or call broker order/account APIs.
6. Health status is independently reproducible from recorded inputs.
7. Failure injection covers stale data, process death, malformed telemetry, disk/storage faults and redaction bypass.
8. Full suite + compileall + evidence + SHA-256 sidecars pass.
9. Independent read-only Inspector PASS on a frozen snapshot is required.

## Safety
No LIVE/DEMO activation, no order construction/submission, no account financial-field access, no destructive cleanup, no new dependency without approval.

## Deliverables
Monitoring domain/service, read-only CLI/report, alert contract, tests, failure-injection evidence, state/decision updates, independent inspection package.


## Acceptance record — D-049 (2026-11-29)

**Verdict: ACCEPTED.** All nine frozen Phase 7 acceptance criteria passed on the exact frozen source revision.

- Target commit: `a5efe8e72f78a493fb9d5e82e50a7f1bc816f1f1`.
- Independent workflow: `46291217363` — SUCCESS; freeze job `141435030665`; independent Inspector job `141435100562`.
- Pinned independent Inspector: `d36826eca589056e77ca09242693dae55bcc6884`; distinct non-admin identity; source ACL read-only.
- Source manifest: 270 files; SHA-256 `e94d0e0d1b30de3509ba9f0e17a43fbac6e077b25b3f058f17cec1cedda33255`; before/after identical.
- Focused tests: 57/57; full Guardian suite: 625/625; compileall exit 0.
- Static forbidden findings: 0. Stale-heartbeat and audit-integrity mutations: both detected. Filesystem probe: read allowed, write denied.
- CI: `guardian-ci` run `46291220856` SUCCESS; Python 3.10/3.12 evidence gate run `46291220859` SUCCESS.
- Evidence artifact: `15322630784`; archive SHA-256 `4d1ddf2076ebe32f7bdb7a560adc785f6d87acc770241735fd48671628f4c044`.
- Inspector result JSON SHA-256: `ac80202c5d0534c052da27d597140f2198501554dbaa923a5cdfb71d8dd0728f`.

The monitor is read-only with respect to SQLite and the audit trail. The separate Windows supervisor publishes authenticated worker heartbeat state; the monitor consumes it without modifying it. No broker/MT5 access, account financial reads, order construction/submission, DEMO/LIVE activation, new dependency, destructive cleanup, or PR merge was performed or authorized. PR #17 remains Draft/open/unmerged.
