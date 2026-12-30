# PHASE 12 — EXECUTION BOUNDARY CONTRACT

**Contract id:** `phase12.execution_boundary.v2`
**Status:** FROZEN (repository artefact; no execution performed)
**Implementation:** `scripts/phase12_boundary.py` (pure; stdlib only)
**Record schema:** `scripts/phase12_records.py` (pure; stdlib only)
**Gate:** `scripts/phase12_gate.py` (non-executing)
**Manifest:** `evidence/phase12/risk-manifest.json` (deterministic; built by `scripts/phase12_manifest.py`)
**Tests:** `tests/unit/test_phase12_boundary.py`, `test_phase12_boundary_mutation.py`,
`test_phase12_records.py`, `test_phase12_gate.py`, `test_phase12_manifest.py`
**Authority:** D-030 + append-only approval `A-09`. This contract narrows behaviour; it never grants
authorization.

---

## 0. What changed in v2

v1 accepted four caller-supplied booleans as authorization evidence
(`a09_present`, `a09_hash_valid`, `risk_data_authorized`, `demo_window_authorized`). That is a
trust-boundary defect: a caller could assert its own authorization. v2 deletes the booleans.

The request now carries the append-only approval records themselves. The boundary recomputes their
SHA-256 digests, verifies the entire chain, and checks record type, phase, scope, window, expiry,
prerequisites and single-use state against the request. Consequences that must not be lost:

- **Hash integrity is not human identity.** A digest proves the record was not altered after sealing.
  It proves nothing about who wrote it.
- **A caller can still fabricate a record.** It cannot *assert* authorization; the boundary can only
  read what the record actually declares, and anything undeclared is a denial.
- **A-09 is intact but unusable.** It predates this schema: free-text `expires`, prose `phase`, no
  `record_type`, `prerequisites` or `single_use`. It verifies at the integrity level and is refused at
  the use level (`AUTHORIZATION_MISSING`). That is the honest outcome, not a regression.

## 1. What this document freezes

A DEMO execution request is **admissible** only when every condition below holds. The contract is a
pure function of a fully described request: it reads nothing, imports no broker library, constructs no
order and performs no I/O. Its only output is a decision and a stable reason code.

Anything not explicitly admissible is denied. Unknown, missing, malformed or unexpected state is
denied — never defaulted, never repaired. `validate_execution_request` never raises: any internal
comparison error becomes `MALFORMED_REQUEST` rather than an ambiguous absence of a decision.

## 2. The invariants

| # | Invariant | Denial reason | Positive test | Negative test | Mutation probe |
|---|---|---|---|---|---|
| 1 | No LIVE, CONTEST or SIMULATED execution; DEMO only | `LIVE_MODE_FORBIDDEN` | admissible request | mode ∈ {LIVE, CONTEST, SIMULATED}, or a plain `"DEMO"` string | `live_mode_guard` |
| 2 | Exact instrument `XAUUSD.` and exact approved server | `SYMBOL_MISMATCH`, `SERVER_MISMATCH` | admissible request | `XAUUSD` instead of `XAUUSD.`; another broker server | `symbol_guard`, `server_guard` |
| 3 | No execution outside the single authorized window | `OUTSIDE_WINDOW` | admissible request | moment after the window | `window_guard` |
| 4 | Approval chain intact: every record hashes, every link holds | `AUTHORIZATION_HASH_INVALID` | admissible chain | tampered body, broken link, duplicate id | `chain_guard` |
| 5 | Approval usable: right record type, phase 12, GRANTED | `AUTHORIZATION_SCOPE_MISMATCH`, `AUTHORIZATION_WRONG_PHASE`, `AUTHORIZATION_MISSING` | admissible record | risk record used as execution authorization; phase 11; decision DENIED | covered by `test_every_violation_is_denied_by_the_pristine_contract` |
| 6 | Approval within its own scope, window and expiry | `AUTHORIZATION_SCOPE_MISMATCH`, `AUTHORIZATION_WINDOW_MISMATCH`, `AUTHORIZATION_EXPIRED` | admissible record | other symbol/server/mode, narrower approved window, past expiry, expiry without UTC offset | as above |
| 7 | Prerequisites named and present; single use not replayed | `AUTHORIZATION_PREREQUISITE_UNMET`, `AUTHORIZATION_REPLAYED` | admissible record | missing prerequisite record; consumed digest | as above |
| 8 | Risk data authorized by an accepted record named as a prerequisite | `RISK_DATA_UNAUTHORIZED` | admissible request | absent contract, DENIED contract, contract not named in prerequisites | `risk_authorization_guard`, `prerequisite_link_guard` |
| 9 | No risk escalation: per-trade lots, risk fraction and aggregate exposure are hard caps | `RISK_ESCALATION` | admissible request | any cap exceeded | `risk_cap_guard` |
| 10 | No missing-SL path: a positive stop is mandatory and must sit on the correct side | `STOP_LOSS_MISSING`, `STOP_LOSS_INVALID_SIDE` | admissible request | absent, zero, negative, wrong side | `stop_loss_guard` |
| 11 | Stale data fails closed | `STALE_DATA` | admissible request | `STALE`, `UNKNOWN` | `freshness_guard` |
| 12 | Spread breach and engaged kill switch fail closed | `SPREAD_BREACH`, `KILL_SWITCH_ENGAGED` | admissible request | 41 > 40 points, negative spread, non-integer spread, switch on | `spread_guard`, `kill_switch_guard` |
| 13 | Unexpected execution responses fail closed | `UNEXPECTED_RESPONSE` | `ACK_SUCCESS` | `ACK_FAILURE`, `UNEXPECTED`, `NONE` | `response_guard` |

Thirteen guards are pinned by thirteen mutation probes. A guard that survives its own mutation is
treated as untested; a probe that fails is a coverage finding, not a flaky test.

## 3. Ordering

Checks run in a fixed order and stop at the first failure. The order is part of the contract:

1. structural type-shape validation (no field is read before its container is type-checked);
2. mode and account scope (they decide whether execution is conceivable at all);
3. request window;
4. authorization: chain integrity, then record semantics, then the risk-authorization link;
5. risk caps;
6. protective stop;
7. market state;
8. response classification.

## 4. Record schema (`phase12.artifact` fields)

An execution authorization record must carry, at minimum:

| Field | Type | Meaning |
|---|---|---|
| `approval_id` | `A-NN` | canonical record identity |
| `record_type` | `EXECUTION_AUTHORIZATION` \| `RISK_AUTHORIZATION` | what the record authorizes |
| `decision` | `GRANTED` \| `DENIED` \| `ACCEPTED` | execution records must be `GRANTED`; risk records must be `ACCEPTED` |
| `phase` | integer | must equal 12 |
| `scope` | object | `symbol`, `server`, `mode`, `window_start_utc`, `window_end_utc`; `mode` must be `DEMO` |
| `granted_utc`, `expires_utc` | ISO-8601 with UTC offset | `expires_utc > granted_utc`; a naive timestamp is malformed |
| `prerequisites` | list of `A-NN` | each must exist in the chain; the risk contract must be listed |
| `single_use` | boolean | a consumed digest may not be reused |
| `prev_sha256` | digest or `GENESIS` | link to the previous present record |
| `record_sha256` | digest | SHA-256 over every other key, canonical JSON |

Digest form is byte-identical to `scripts/record_approval.py`:
`sha256(json.dumps(body, sort_keys=True))` over the body without `record_sha256`.

Gaps in the numbering are tolerated (A-04 and A-05 legitimately leave no record); a gap is never
bridged by skipping verification of a parent.

## 5. What the contract does not do

- It does not call MT5, open a connection, read balance/equity/margin/profit, or construct an order.
  A source-level test asserts the modules import none of `MetaTrader5`, `socket`, `http`, `urllib`,
  `requests`, `sqlite3`, `subprocess`, `os`, `pathlib`, `shutil`, and contain no order/account API name.
- It does not decide *whether a trade should happen*; it decides whether an already-described request
  is admissible under the frozen limits.
- It does not replace the Phase 5 firewall. The firewall remains the only place where an order may be
  constructed; this contract is a pre-check that can only deny.
- It does not prove the owner's consent. Only the owner can do that; a machine can verify that a
  record exists, is intact, is in scope and has not expired.

## 6. Current gate consequence

`scripts/phase12_gate.py` derives every prerequisite from repository state — it accepts a path, not a
verdict. On this snapshot it reports **BLOCKED**, exit code 2:

- `EXECUTION_AUTHORIZATION_MISSING` — no record declares `record_type: EXECUTION_AUTHORIZATION`; A-09
  predates the schema;
- `EXECUTION_AUTHORIZATION_UNUSABLE` — the newest record cannot be used as execution authorization;
- `RISK_DATA_CONTRACT_MISSING` — no accepted `RISK_AUTHORIZATION` record names phase 12, and A-04 is
  absent (see `A04_MINIMUM_FIELD_PROPOSAL.md` and `RISK_CONTRACT_FIXED_VOLUME_PROPOSAL.md`);
- `INSPECTOR_PASS_MISSING` — no `evidence/phase12/inspector-verdict.json` from an independent run.

`EXECUTION_BOUNDARY_NOT_FROZEN` and `RISK_MANIFEST_NOT_FROZEN` clear only when
`evidence/phase12/risk-manifest.json` re-verifies against the files on disk; a substring check on the
source was rejected because any edited file that still contains the version literal passed it.

Phase 12 is **not authorized**. Nothing in this contract, its tests, the manifest or an Inspector
verdict can grant A-04, accept a risk contract or authorize DEMO execution; only the owner can, and
only by adding a correctly sealed record.
