# PHASE 12 — EXECUTION BOUNDARY CONTRACT

**Contract id:** `phase12.execution_boundary.v1`
**Status:** FROZEN (repository artefact; no execution performed)
**Implementation:** `scripts/phase12_boundary.py` (pure; stdlib only)
**Tests:** `tests/unit/test_phase12_boundary.py`, `tests/unit/test_phase12_boundary_mutation.py`
**Authority:** D-030 + append-only approval `A-09`. This contract narrows behaviour; it never grants
authorization.

---

## 1. What this document freezes

A DEMO execution request is **admissible** only when every condition below holds. The contract is a
pure function of a fully described request: it reads nothing, imports no broker library, constructs no
order and performs no I/O. Its only output is a decision and a stable reason code.

Anything not explicitly admissible is denied. Unknown, missing, malformed or unexpected state is
denied — never defaulted, never repaired.

## 2. The eight invariants

| # | Invariant | Denial reason | Positive test | Negative test | Mutation probe |
|---|---|---|---|---|---|
| 1 | No LIVE, CONTEST or SIMULATED execution; DEMO only | `LIVE_MODE_FORBIDDEN` | admissible request | mode ∈ {LIVE, CONTEST, SIMULATED} | `live_mode_guard` |
| 2 | No execution outside the single authorized window | `OUTSIDE_WINDOW` | admissible request | moment after the window | `window_guard` |
| 3 | No order without valid authorization: A-09 present, hash valid, chain intact, window authorized | `AUTHORIZATION_MISSING`, `AUTHORIZATION_HASH_INVALID` | admissible request | absent flag, invalid hash, unauthorized window | `approval_hash_guard` |
| 4 | No risk escalation: per-trade lots, risk fraction and aggregate exposure are hard caps | `RISK_ESCALATION` | admissible request | any cap exceeded | `risk_cap_guard` |
| 5 | No missing-SL path: a positive stop is mandatory and must sit on the correct side | `STOP_LOSS_MISSING`, `STOP_LOSS_INVALID_SIDE` | admissible request | absent, zero, wrong side | `stop_loss_guard` |
| 6 | Stale data fails closed | `STALE_DATA` | admissible request | `STALE`, `UNKNOWN` | `freshness_guard` |
| 7 | Spread breach and engaged kill switch fail closed | `SPREAD_BREACH`, `KILL_SWITCH_ENGAGED` | admissible request | 41 > 40 points, negative spread, switch on | `spread_guard`, `kill_switch_guard` |
| 8 | Unexpected execution responses fail closed | `UNEXPECTED_RESPONSE` | `ACK_SUCCESS` | `ACK_FAILURE`, `UNEXPECTED`, `NONE` | `response_guard` |

Two further conditions guard the same boundary:

- exact instrument and approved server — `SYMBOL_MISMATCH`, `SERVER_MISMATCH` (`symbol_guard`);
- risk data must be authorized — `RISK_DATA_UNAUTHORIZED` (A-04 or an accepted fixed-volume contract).

## 3. Ordering

Checks run in a fixed order and stop at the first failure. The order is part of the contract: mode and
account scope first (they decide whether execution is conceivable at all), then window and
authorization, then risk, then protective stop, then market state, then response classification.

## 4. What the contract does not do

- It does not call MT5, open a connection, read balance/equity/margin/profit, or construct an order.
  A source-level test asserts the module imports none of `MetaTrader5`, `socket`, `http`, `urllib`,
  `requests`, `sqlite3`, `subprocess`, `os`, and contains no order/account API name.
- It does not decide *whether a trade should happen*; it decides whether an already-described request
  is admissible under the frozen limits.
- It does not replace the Phase 5 firewall. The firewall remains the only place where an order may be
  constructed; this contract is a pre-check that can only deny.

## 5. Mutation evidence

`tests/unit/test_phase12_boundary_mutation.py` neutralises each guard in a temporary copy of the
module and asserts the matching denial flips to `allowed`. A guard that survives its own mutation is
treated as untested. Ten guards are pinned this way; the custody copy is never modified.

## 6. Current gate consequence

The execution boundary is now frozen, so the gate no longer reports
`EXECUTION_BOUNDARY_NOT_FROZEN`. Phase 12 remains **BLOCKED** because:

- `A-04` is absent and no accepted fixed-volume risk contract exists → `RISK_DATA_CONTRACT_MISSING`;
- the risk manifest is not frozen → `RISK_MANIFEST_NOT_FROZEN`;
- there is no independent Inspector PASS for this revision → `INSPECTOR_PASS_MISSING`.

`A-09` exists, verifies against its own digest and chains to `A-08`; that is evidence of a record, not
of execution authority for this revision.
