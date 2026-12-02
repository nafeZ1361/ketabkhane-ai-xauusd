# A-04 — P12 MINIMUM-FIELD AUTHORIZATION PROPOSAL (PATH A)

Status: **PROPOSED — NOT APPROVED — NOT GRANTED**
Author: **agent (automation), not the owner**
Date: 2026-12-02
Applies to: Phase 12 controlled DEMO validation (`PHASE12_DEMO_EXECUTION_PLAN.md`)
Related: `phase12.execution_boundary.v1` (`PHASE12_EXECUTION_BOUNDARY_CONTRACT.md`, FROZEN)
Alternative path: `RISK_CONTRACT_FIXED_VOLUME_PROPOSAL.md` (path B)

Only the owner can grant an approval record. No agent, session or script may self-approve, and nothing
in this document is, implies or substitutes for an approval. This file proposes a *narrower* A-04 than
the one currently recorded as NOT REQUESTED; it does not create `approvals/A-04.json`.

Citation basis: denial codes are cited from the FROZEN contract document
`PHASE12_EXECUTION_BOUNDARY_CONTRACT.md`, which is clean in Git. Both `scripts/phase12_boundary.py` and
`scripts/phase12_gate.py` were **modified in the worktree by another process while this document was
being written** (`git status` showed `M` on both). Script line numbers below are pinned to the snapshot
`2026-12-02T17:38Z` and must be re-verified once those files stabilise; symbol names in the same rows
are the durable reference.

---

## 1. Purpose and the exact blocker it resolves

Phase 12 is BLOCKED on account-data authority for the sizing path:

- `PHASE12_DEMO_EXECUTION_PLAN.md:28` — "A-04 is still absent. Do not read balance, equity, margin or
  profit until A-04 is explicitly granted. Because the current Phase 4 sizing function requires equity,
  execution remains BLOCKED until either" A-04 is granted for the minimum fields required for sizing,
  or an accepted fixed-volume risk contract exists.
- `PHASE12_EXECUTION_BOUNDARY_CONTRACT.md:37` — risk data must be authorized: `RISK_DATA_UNAUTHORIZED`
  unless A-04 or an accepted fixed-volume contract exists.
- `PHASE12_EXECUTION_BOUNDARY_CONTRACT.md:66` — gate blocker `RISK_DATA_CONTRACT_MISSING`.
- `approvals/README.md:27` — A-04 currently reads `read balance/equity` / `NOT REQUESTED`.
- `DECISIONS_LOG.md:460` (D-030, account-data boundary) — "A-04 remains NOT GRANTED … If the existing
  sizing model requires equity, Phase 12 remains BLOCKED until A-04 is separately granted or a
  separately accepted fixed-volume risk contract is implemented and inspected."

The recorded scope ("balance/equity", `approvals/README.md:27`) is broader than what the code consumes.
This proposal narrows the request to the single field the existing sizing path actually reads, and
nothing else, so that the owner can authorize the minimum and only the minimum.

## 2. Minimum field set proposed for authorization

| # | Field | Type | Where the sizing path consumes it | Status |
|---|---|---|---|---|
| 1 | `equity` (account equity in account currency, single snapshot) | finite `Decimal`, > 0 | `src/guardian/domain/risk/sizing.py:71` (parameter), `:82` (type gate), `:85` (positivity gate), `:90` (`risk_amount = equity * spec.risk_fraction`); re-validated at `src/guardian/firewall/risk.py:33`, `:76` (`position_size(equity, …)`), `:90` (`risk_budget = equity * spec.risk_fraction`) | REQUIRED |

`equity` is the **only** account financial field in the set. Justification is by consumption, not by
convention: the risk amount in `position_size` is defined as `equity × risk_fraction`
(`sizing.py:90`), and the firewall re-check recomputes the same product against the same input
(`risk.py:90`). No other account financial value appears in either function.

Deliberately excluded, with reasons:

- `balance` — the sizing path contains no reference to balance (`sizing.py` entire module; `risk.py`
  entire module). Requesting it would exceed the need.
- `margin`, `free margin`, `margin level`, `profit`, `credit` — not referenced by `sizing.py` or
  `firewall/risk.py`; the aggregate-exposure guard uses lot counts, not margin
  (`scripts/phase12_boundary.py:117`, `RiskLimits` is denominated in lots, not currency).
- Account identity fields `trade_mode`, `server`, `company`, `currency`, `leverage` are already read
  outside A-04 by `src/guardian/adapters/mt5_readonly.py:135-146`. They are identity/metadata, not
  account financial values, and this proposal does **not** widen or alter that adapter.
- `value_per_point_lot`, `lot_step`, `min_lot`, `max_lot` — these are `RiskSpec` fields
  (`sizing.py:39-68`), i.e. symbol/broker economics and caller-supplied limits, not account financial
  fields. They are out of A-04 scope.

### 2.1 Provenance of `equity` — partially UNVERIFIED

- The read point that would supply `equity` into `revalidate_proposed_size` **does not exist in this
  snapshot**. A repository search over `src/` and `scripts/` for `revalidate_proposed_size` and
  `position_size(` returns only the definitions (`src/guardian/firewall/risk.py:33`,
  `src/guardian/domain/risk/sizing.py:71`) and tests; there is no production caller. The exact future
  call site, and therefore the exact single read operation, is **UNVERIFIED**.
- The adapter that holds the only `MetaTrader5` import explicitly refuses financial reads today:
  `src/guardian/adapters/mt5_readonly.py:5-6` ("It never reads balance, equity, margin or profit") and
  `:136` ("Minimum identity fields only."). A-04 would require a **separate, newly written and
  independently inspected** read path; this proposal does not claim one exists.
- The unit/meaning of `[risk].risk_percent = 0.25` (`configs/config.toml:33`) is unresolved and must not
  be assumed (`PHASE12_DEMO_EXECUTION_PLAN.md:31`). Note the adjacent constraint: the loader accepts a
  *percent* in `(0, 5]` (`src/guardian/config/settings.py:379-380`), while `RiskSpec.risk_fraction` must
  be a *fraction* strictly inside `(0, 1)` (`sizing.py:57`). The conversion between them is
  **UNVERIFIED** and is a prerequisite for reading any equity value meaningfully.

## 3. What is NOT requested

- No balance, margin, free margin, margin level, credit, profit, or floating P&L read.
- No account number, login, server password, investor password, or terminal credential in any form.
- No write, no order, no position, no history access beyond the read-only identity path already in use.
- No change to `src/guardian/adapters/mt5_readonly.py`'s stated read-only contract, to `A-05` (which
  remains NOT GRANTED, `approvals/README.md:28`), or to `A-08`/`A-09`.
- No LIVE or CONTEST authority of any kind (`PHASE12_DEMO_EXECUTION_PLAN.md:15`).

## 4. Retention and redaction rules (proposed, binding on any future implementation)

| Rule | Requirement |
|---|---|
| R1 | The raw equity value is used in-memory for one sizing decision and is **not** written to evidence, logs, JSON reports or the order ledger. |
| R2 | Where a persisted trace is required, persist a derived, non-reversible artefact only: the lot size actually produced, the stop distance, and a salted SHA-256 of the equity snapshot with the salt stored outside the repository. |
| R3 | Logging redaction stays enabled (`configs/config.toml:40`, `redact = true`); any equity field must be on the redaction list before the read path is merged. |
| R4 | No account identifiers in evidence or logs, per `PHASE12_DEMO_EXECUTION_PLAN.md:32`. |
| R5 | Retention: derived artefacts follow the Phase 12 evidence retention; the raw value is not retained at all. |

## 5. Expiry and revocation

- **Expiry (proposed):** single use, tied to the same one-time 4h30m window as `A-09`
  (`approvals/A-09.json`, `expires`), and automatically void on: window end, any safety-gate change, any
  Phase 12 revision that changes the sizing call path, or issuance of a fixed-volume contract under path B.
- **Revocation:** append-only. The owner issues a new record that revokes; the existing record is never
  edited (`approvals/README.md:17-18`). An expired or revoked record is not an approval
  (`approvals/README.md:17`).
- **Dependency:** A-04 alone authorizes no execution. Execution additionally requires `A-09`
  (`approvals/README.md:29`), the frozen boundary (`PHASE12_EXECUTION_BOUNDARY_CONTRACT.md:4`), a frozen
  risk manifest (`:67`), and an independent Inspector PASS (`:68`).

## 6. Fail-closed behaviour when A-04 is absent

1. No account financial field is read; the sizing input is unavailable, so no lot size is produced.
2. `AuthorizationEvidence.risk_data_authorized` remains `False` → the boundary returns
   `RISK_DATA_UNAUTHORIZED` (`PHASE12_EXECUTION_BOUNDARY_CONTRACT.md:37`).
3. The Phase 12 gate appends `RISK_DATA_CONTRACT_MISSING`
   (`scripts/phase12_gate.py:216`) and reports `BLOCKED` with exit code 2
   (`scripts/phase12_gate.py:47`, `PHASE12_DEMO_EXECUTION_PLAN.md:9`).
4. No substitution is permitted: absence of A-04 never falls back to a cached, estimated, defaulted or
   previously observed equity value, and never widens to balance or margin. Unknown state denies.

## 7. Rule-to-denial-code mapping

| # | Rule in this proposal | Boundary code | Source |
|---|---|---|---|
| M1 | A-04 record absent or unverifiable ⇒ risk data unauthorized | `RISK_DATA_UNAUTHORIZED` | `PHASE12_EXECUTION_BOUNDARY_CONTRACT.md:37` |
| M2 | A-04 granted but expired/revoked ⇒ treated as absent | `RISK_DATA_UNAUTHORIZED` | `PHASE12_EXECUTION_BOUNDARY_CONTRACT.md:37`; `approvals/README.md:17` |
| M3 | Gate-level absence of any risk-data authority ⇒ blocked | `RISK_DATA_CONTRACT_MISSING` | `scripts/phase12_gate.py:216` |
| M4 | Equity used from an unauthorized source or widened field set ⇒ unauthorized | `RISK_DATA_UNAUTHORIZED` | `PHASE12_EXECUTION_BOUNDARY_CONTRACT.md:37` |
| M5 | Derived per-trade risk above the frozen cap | `RISK_ESCALATION` | `PHASE12_EXECUTION_BOUNDARY_CONTRACT.md:28` |
| M6 | Aggregate exposure above the frozen cap | `RISK_ESCALATION` | `PHASE12_EXECUTION_BOUNDARY_CONTRACT.md:28` |
| M7 | Missing/invalid A-09 chain | `AUTHORIZATION_MISSING`, `AUTHORIZATION_HASH_INVALID` | `PHASE12_EXECUTION_BOUNDARY_CONTRACT.md:27` |
| M8 | Any attempt to reach LIVE/CONTEST to obtain the value | `LIVE_MODE_FORBIDDEN` | `PHASE12_EXECUTION_BOUNDARY_CONTRACT.md:25` |
| M9 | Unreadable/malformed request carrying the value | `MALFORMED_REQUEST` | `scripts/phase12_boundary.py:367` (snapshot 2026-12-02T17:38Z) |

## 8. What remains for the owner

The owner must make exactly one decision: **grant, narrow or refuse a single-field A-04 limited to
`equity`, for the one Phase 12 window.** Only the owner can write it.

- Option 1 — grant as proposed (recommended if path B is not chosen).
- Option 2 — refuse, forcing path B (`RISK_CONTRACT_FIXED_VOLUME_PROPOSAL.md`).
- Option 3 — request a different field set; any addition must be justified by a call site, not by habit.

If granted, the record must be created with `scripts/record_approval.py` as a **new** id (never by
rewriting `A-04`-history or any existing file, `approvals/README.md:18`), with these exact fields
(schema at `scripts/record_approval.py:53-63`):

| Field | Exact required wording |
|---|---|
| `approval_id` | `A-04` (or `A-10` if `A-04` is already occupied — a new id, never an overwrite) |
| `action` | `read account equity only, for Phase 12 DEMO sizing` |
| `scope` | `Single account financial field: account equity. One read per sizing decision, in memory only. No balance, margin, free margin, margin level, profit or credit. DEMO only. No persistence of the raw value. Expires with the Phase 12 window or on any safety-gate change. Authorizes no order, no LIVE/CONTEST, and no execution without A-09, the frozen boundary, a frozen risk manifest and an independent Inspector PASS.` |
| `phase` | `12` |
| `approver` | owner's own name/identifier — never an agent |
| `expires` | `Single use; expires at the end of the authorized 4h30m window or upon any safety-gate change or revocation` |
| `note` | `Narrows the previously recorded 'read balance/equity' scope to equity only. Hash chain is tamper evidence, not a cryptographic signature.` |
| `granted_utc`, `prev_sha256`, `record_sha256` | generated by the tool; do not hand-edit |

Then `approvals/README.md` gains a row and the gate is re-evaluated. Neither this document nor any agent
may pre-fill, sign or simulate that record.

## 9. Do not weaken

- Acceptance of any part of this proposal never changes an existing gate to `pass`.
- It never edits or replaces historical `A-08` or `A-09` records, and never rewrites an existing
  approval file (`approvals/README.md:18`).
- It never authorizes LIVE, CONTEST or SIMULATED execution (`PHASE12_EXECUTION_BOUNDARY_CONTRACT.md:25`).
- It never raises a cap, lowers a threshold, removes a stop, relaxes redaction, or converts
  `RISK_DATA_UNAUTHORIZED` into an allow.
- A record that exists is evidence of a record, not of execution authority for a revision
  (`PHASE12_EXECUTION_BOUNDARY_CONTRACT.md:70-71`).
