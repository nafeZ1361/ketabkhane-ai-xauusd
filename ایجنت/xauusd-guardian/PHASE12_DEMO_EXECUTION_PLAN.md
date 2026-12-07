# PHASE 12 — CONTROLLED DEMO EXECUTION VALIDATION

Status: **TECHNICAL CANDIDATE PASS ON `266e4e45`; OPERATIONAL EXECUTION BLOCKED — A-04 / NUMERIC RISK / CURRENT-HEAD ATTESTATION (2026-12-04)**  
Authority: D-030 + append-only approval A-09. No execution is authorized before all prerequisites pass.  
Prerequisite: Phase 11 accepted under D-056 with independent read-only Inspector PASS (run 46922086061).

## Current gate state

The repository snapshot contains a valid `A-09.json` — its body hashes to its own `record_sha256` and its `prev_sha256` matches `A-08.record_sha256` — and **no `A-04`** authorization record. The execution boundary is frozen in `PHASE12_EXECUTION_BOUNDARY_CONTRACT.md` and `scripts/phase12_boundary.py`. The Phase 12 gate evaluator therefore returns BLOCKED and exit code 2. This is intentional fail-closed behavior; no approval record is synthesized.

A-09 verifies as a record but is **not usable** as execution authorization: it predates the record schema and carries free-text `expires`, prose `phase`, and no `record_type`, `prerequisites` or `single_use` field. The gate reports `EXECUTION_AUTHORIZATION_MISSING` and `EXECUTION_AUTHORIZATION_UNUSABLE` for exactly that reason. Denying it is the honest outcome; a digest is tamper evidence, never proof of consent.



## Subsequent technical verification — D-058 (2026-12-04)

The project state and D-058 record a later technical candidate after the original 2026-12-02 status above:

- Candidate: `266e4e45e4ac95c622249085346e10b84822edcc`.
- Guardian CI: run `47200848349` SUCCESS; push run `47200842047` SUCCESS.
- CI Test & Evidence Gate: run `47200848341` SUCCESS; Python 3.10 and 3.12 each 120/120.
- Phase 11 readiness evidence: run `47200848350` SUCCESS.
- Phase 11 Inspector: run `47200848348` SUCCESS.
- Phase 12 Inspector: run `47200848344` SUCCESS; recorded result 364/0/0/0, independence established, manifest and mutation probes PASS.
- D-058 added an isolated experimental ATR-SMA stop replay with gross/cost/net R output. The accepted reference backtest engine remains unchanged.
- The repository does not yet contain a validated historical XAUUSD dataset for market-based risk ranking. No strategy/risk ranking or profitability conclusion is made.
- Current-head Trusted Attestation has not been rerun after subsequent documentation/research changes.

This supersedes only the stale phrase that Phase 12 independent technical inspection was still pending. It does **not** supersede any operational blocker below: A-04 remains absent, the hybrid numeric risk policy remains unapproved, historical A-09 is unusable under the current record schema, DEMO remains disabled, and no account read or execution is authorized. Technical candidate PASS and operational authorization BLOCKED must remain separate states.

## Phase 12 engineering artefacts (boundary v2, 2026-12-02)

| Artefact | Role |
|---|---|
| `scripts/phase12_boundary.py` | pure admissibility contract; recomputes approval evidence instead of trusting booleans |
| `scripts/phase12_records.py` | append-only record schema: digest, chain, use authorization, replay ledger |
| `scripts/phase12_gate.py` | non-executing gate; derives every prerequisite from repository state, takes a path and never a verdict |
| `scripts/phase12_manifest.py` | deterministic artifact/risk manifest builder and `--check` verifier |
| `evidence/phase12/risk-manifest.json` | frozen manifest: artifact digests, chain digest, risk-path state |
| `RISK_MANIFEST_PHASE12.md` | what the manifest pins, and what it refuses to imply |
| `A04_MINIMUM_FIELD_PROPOSAL.md` | path A proposal — PROPOSED, NOT GRANTED |
| `RISK_CONTRACT_FIXED_VOLUME_PROPOSAL.md` | path B proposal — PROPOSED, NOT ACCEPTED |
| `tests/unit/test_phase12_*.py` | 181 focused cases including 13 mutation probes |

The evaluator performs no MT5 import, account read, order construction, or order submission. Its tests cover the blocker paths, chain integrity of the real approval chain, tampered and replayed records, malformed input that must deny rather than raise, and one mutation probe per guard.

## Hard boundary

- DEMO account only; LIVE and CONTEST modes are forbidden.
- Approved terminal path and server must match the owner-approved broker profile.
- Exact instrument: XAUUSD.; no symbol fallback.
- All order request construction, pre-checks and submission remain inside the independently isolated firewall process.
- The existing read-only MT5 adapter must remain read-only.
- No trade outside the test window; no continuation or restart after shutdown without a new authorization.
- No martingale, grid, averaging-down, unbounded stacking or risk escalation.
- Stop immediately on account-mode uncertainty, server/company mismatch, stale or invalid market data, clock uncertainty, spread breach, missing SL, risk drift, kill-switch failure, audit failure, IPC/authentication failure, or any unexpected execution response.
- The system must never fall back to LIVE, SIMULATED or a different account after a DEMO guard failure.

## Authorization and account-data prerequisites

1. Verify the existing append-only approvals/A-09.json against its record hash and previous A-08 hash. It authorizes autonomous trades only after Phase 11 PASS, for the exact duration, symbol, account mode and risk limits in the final test manifest. Do not rewrite historical approval records.
2. A-04 is still absent. Do not read balance, equity, margin or profit until A-04 is explicitly granted. Because the current Phase 4 sizing function requires equity, execution remains BLOCKED until either:
   - A-04 is explicitly granted for the minimum fields strictly required for sizing; or
   - a separately accepted, fixed-volume risk contract is implemented and proven not to require account financial fields.
3. Do not assume the meaning of the existing 0.25 risk setting. Resolve its unit and calculation path from code/config and freeze it in the test manifest before execution. Never increase it.
4. No credentials or account identifiers may be written to evidence or logs.

## Required engineering before this phase

- Phase 5 F1–F8 independently accepted; execution boundary and Kill Switch are proven.
- Phase 6 backtest and Phase 7 monitoring independently accepted.
- Phase 8 integration independently accepted.
- Phase 9 audit has no unresolved blocker; Phase 10 remediation accepted.
- Phase 11 DEMO readiness independently accepted.
- Resolve the current policy conflict: MetaTrader5 imports are confined to approved adapter code, while order-request construction and order submission are confined to the firewall process. Freeze one enforceable boundary and prove it with AST/negative tests before implementation.
- Do not add PyTorch to this validation path. The test evaluates the accepted deterministic Guardian strategy; Second Brain/ML remains a later shadow-only extension.

## Frozen test protocol

- Duration: exactly 4 hours 30 minutes from a recorded UTC start.
- One broker, one approved DEMO account, one exact symbol.
- Record each closed-bar signal, market snapshot, strategy version, risk decision, order request hash, broker retcode, fill, SL/TP, modification, closure, costs, slippage and latency.
- Use broker-native server time evidence plus UTC-normalized timestamps; do not infer clock offset from a fixed assumption.
- A signal is not an order authorization: every proposed trade must pass independent firewall validation of account, symbol, freshness, spread, stop distance, lot step, per-trade risk, aggregate exposure and kill-switch state.
- No parameter tuning or strategy changes during the test.
- If no valid signal occurs, record zero trades; do not force trades to make the test appear useful.
- At the end of the window, stop new entries and follow the pre-tested shutdown policy for test-owned positions. Do not silently leave positions unmanaged.

## Evaluation

Report signal precision/false positives, missed valid opportunities where measurable, realized and unrealized P&L, expectancy, win/loss distribution, maximum adverse/favourable excursion, drawdown, exposure, holding time, spread, commission, swap, slippage, latency, rejected requests, safety stops and reconciliation discrepancies. Separate strategy quality from execution quality. A 4h30m sample is operational evidence only; it cannot establish statistical profitability.

## Acceptance and evidence

- Full positive/negative, mutation, boundary and failure-injection tests.
- Exact commands, exit codes, environment fingerprint and frozen source revision.
- Hash-linked run manifest and append-only order/event ledger with secrets/account identifiers redacted.
- Broker history reconciled against Guardian events; every discrepancy explained.
- Independent read-only Inspector PASS on the frozen implementation and final test evidence.
- Verdict: PASS / FAIL / BLOCKED / INDEPENDENCE_NOT_ESTABLISHED.
- No developer self-approval.

## Prohibitions

No LIVE trading, no live-mode implementation, no credentials in repository, no force-push, no history rewrite, no destructive cleanup, no unapproved dependency, no per-trade risk increase, and no execution before all prerequisites pass.