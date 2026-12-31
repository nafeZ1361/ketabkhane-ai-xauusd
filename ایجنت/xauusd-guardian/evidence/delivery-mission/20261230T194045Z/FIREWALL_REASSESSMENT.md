# FIREWALL_REASSESSMENT — Stage 3 (F1–F8, static read of candidate `409a5fcf…`)

Historical acceptances in PROJECT_STATE (F1 10/10 … F8 8/8, Phase 5 100/100) are recorded as HISTORY ONLY — not generalized to HEAD per mission §1/§3.

| ID | Claim basis | Static evidence this stage | Verdict |
|---|---|---|---|
| F1 Config integrity | strict fields in contracts/firewall | code present, not executed | NOT_VERIFIED |
| F2 Policy execution | `firewall/policy.py` single source | present; bypass paths NOT_EXECUTED | NOT_VERIFIED |
| F3 Risk execution | `domain/risk/sizing.py`, Decimal policy proposal UNAPPROVED | owner-approved numeric policy absent → BLOCKED component | BLOCKED (policy) |
| F4 Worker/IPC | `ipc.py`, `worker_security.py` (11,862 B) | replay/auth code present, not fuzzed here | NOT_VERIFIED |
| F5 Kill Switch | `kill_switch.py` read lines 1-205+ | fail-closed logic OBSERVED (see matrix); PR #40 delta NOT yet reconciled on frozen candidate | NOT_VERIFIED (+P0 task) |
| F6 Execution boundary | execution-disabled tests; phase12_gate never imports MT5 | consistent with EXECUTION_AUTHORITY=NONE | PASS (static design only) |
| F7 Audit/redaction | plan + tests in tree | not executed | NOT_VERIFIED |
| F8 Adversarial | mutation/fuzz suites referenced historically | not re-run | NOT_VERIFIED |

Gate 3: `BLOCKED` — F5/F6 cannot PASS without independent exact-HEAD tests + Inspector (Stages 4/12). No test was weakened or skipped; no code changed.
