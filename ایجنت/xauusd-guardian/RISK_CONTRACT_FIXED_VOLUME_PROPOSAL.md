> **Engineering review — 2026-12-03: NOT ACCEPTABLE AS WRITTEN.**  
> This proposal is retained as historical owner-decision material only. Its fixed-lot ladder does not establish a finite monetary-loss ceiling; the stop-distance rule has no maximum; tick-value derivation is unverified; its internal ledger is not reconciled to broker positions/history; the one-position limit conflicts with the add-on example; and its boundary-v1 / boolean authorization references are stale against the v2 implementation. None of the proposed numerical values is approved. Do not create an approval record from §9. See `PHASE12_RISK_VALIDATOR_DESIGN.md` for the non-executing calculation work; that validator is not an execution authorization and does not resolve broker reconciliation.

# P12 FIXED-VOLUME RISK CONTRACT — PROPOSAL (PATH B)

Status: **PROPOSED — NOT APPROVED — NOT GRANTED**
Author: **agent (automation), not the owner**
Date: 2026-12-02
Proposed contract id: `phase12.risk.fixed_volume.v1` (**not** implemented, **not** accepted)
Applies to: Phase 12 controlled DEMO validation (`PHASE12_DEMO_EXECUTION_PLAN.md`)
Pre-check it feeds: `phase12.execution_boundary.v1` (`PHASE12_EXECUTION_BOUNDARY_CONTRACT.md`, FROZEN)
Alternative path: `A04_MINIMUM_FIELD_PROPOSAL.md` (path A)

Only the owner can accept a risk contract. No agent may self-accept, and nothing here is an approval or
an acceptance. Every number marked **PROPOSED** is a design choice this document asks the owner to
decide; none is derived from a repository fact unless a citation is given.

Citation basis: denial codes are cited from the FROZEN contract document
`PHASE12_EXECUTION_BOUNDARY_CONTRACT.md`, which is clean in Git. Both `scripts/phase12_boundary.py` and
`scripts/phase12_gate.py` were **modified in the worktree by another process while this document was
being written** (`git status` showed `M` on both). Script line numbers below are pinned to the snapshot
`2026-12-02T17:38Z` and must be re-verified once those files stabilise; the symbol names on the same
rows are the durable reference.

---

## 1. Purpose and the exact blocker it resolves

`PHASE12_DEMO_EXECUTION_PLAN.md:28` requires either an A-04 grant or "a separately accepted,
fixed-volume risk contract … proven not to require account financial fields". This document specifies
that contract completely enough to be implemented, tested and independently inspected — so that the
gate blocker `RISK_DATA_CONTRACT_MISSING` (`scripts/phase12_gate.py:216`,
`PHASE12_EXECUTION_BOUNDARY_CONTRACT.md:66`) is resolved by construction rather than by permission.

Design axiom: the lot size is a **frozen constant, never a function of account money**. Since
`position_size` consumes `equity` (`src/guardian/domain/risk/sizing.py:90`), this path does not call
`position_size` at all; it computes lots from a constant ladder and broker volume metadata, then hands
the result to the boundary pre-check (`scripts/phase12_boundary.py:325-330`).

## 2. Limits (all PROPOSED; the owner fixes the final values)

| Limit | Proposed value | Rationale | Enforcement point |
|---|---|---|---|
| Per-trade lots (`PER_TRADE_LOTS`) | `0.01` | smallest usual FX/CFD step; equals one unit of the ladder | §3 formula |
| Max lots per order (`MAX_LOTS`) | `0.02` | 2× per-trade; bounds a single fat-finger | `phase12_boundary.py:325-326` |
| Aggregate exposure (`MAX_AGG_EXPOSURE_LOTS`) | `0.02` | one 0.01 position + at most one 0.01 add-on of the same size class | `phase12_boundary.py:329-330` |
| Max concurrent positions | `1` | a single position makes exposure arithmetic checkable by hand; no stacking (`PHASE12_DEMO_EXECUTION_PLAN.md:21`) | §3 step 2 |
| Daily loss stop | `2` risk units (≈ 2 full stop-outs) **and** max `3` closed trades per window-day | stops a losing session deterministically without any balance/equity read | §3 step 1, §5 |
| Spread cap | `30` points | existing repository setting, not new: `configs/config.toml:35` | `phase12_boundary.py:344` |
| Stop distance | `> 0`, mandatory, correct side | `configs/config.toml:36` (`require_stop_loss = true`) | `phase12_boundary.py:334-338` |

`PER_TRADE_LOTS` must be a multiple of the broker's `volume_step` and ≥ `volume_min`. The actual
`volume_min` / `volume_step` / `volume_max` for `XAUUSD.` are **UNVERIFIED**: the adapter exposes them
(`src/guardian/adapters/mt5_readonly.py:115-117`) but no captured value exists in this repository. The
contract therefore fails closed if the metadata is missing (see §5, `FV_VOLUME_METADATA_UNVERIFIED`).

## 3. Deterministic sizing formula (no account financial input)

Let:
- `P` = `PER_TRADE_LOTS` (frozen constant, §2)
- `S` = broker `volume_step`, `Vmin` = broker `volume_min`, `Vmax` = broker `volume_max`
- `E` = contract-owned aggregate exposure in lots (sum of open test-owned positions from the contract's
  **own** ledger, not from any account money field)
- `N` = contract-owned count of open test-owned positions
- `D` = daily realized result in **risk units** from the contract's own closed-trade ledger

```
step 0  metadata gate
        if S <= 0 or Vmin <= 0 or Vmax <= 0:            DENY FV_VOLUME_METADATA_UNVERIFIED
        if Vmax < P:                                     DENY FV_SYMBOL_CAPACITY_INSUFFICIENT
        if P % S != 0 or P < Vmin:                       DENY FV_LOTS_BELOW_BROKER_MINIMUM

step 1  daily-stop gate  (loss expressed in risk units, never in account currency)
        if D <= -2 or closed_trades_today >= 3:          DENY FV_DAILY_STOP_ENGAGED

step 2  concurrency gate
        if N >= 1:                                       DENY FV_CONCURRENT_LIMIT

step 3  headroom gate — never resize, only deny
        headroom = MAX_AGG_EXPOSURE_LOTS - E             # E = 0 when N = 0
        if headroom < P:                                 DENY FV_HEADROOM_INSUFFICIENT

step 4  size — a constant, identical for every trade
        lots = P

step 5  self-check (fail closed, never repair)
        if lots < Vmin or lots > Vmax or lots % S != 0:  DENY FV_STEP_MISALIGNED
        emit lots
```

Properties the test matrix must prove (§8): determinism (same inputs ⇒ same lots), independence from
any account money (no branch reads one), no growth path (lot size never increases after a loss), and no
shrink-on-equity path (insufficient headroom denies rather than downsizes — a shrinking ladder would be
an implicit equity dependence).

**Boundary interface mapping.** `RiskLimits` (`scripts/phase12_boundary.py:117`) requires six fields;
under this contract they are supplied as:

| Field | Value |
|---|---|
| `requested_lots` | `lots` from step 4 |
| `max_lots` | `MAX_LOTS` = `0.02` |
| `requested_risk_fraction` | `Decimal("0")` — risk fraction is **degenerate** on this path; equity is unknown and unused |
| `risk_fraction_cap` | `Decimal("0")` — so the fraction-cap test at `phase12_boundary.py:327-328` can only pass at zero |
| `aggregate_exposure_lots` | `E + lots` |
| `max_aggregate_exposure_lots` | `MAX_AGG_EXPOSURE_LOTS` = `0.02` |

This is deliberate: both fraction fields are zero, so no nonzero fraction can ever pass, making the
absence of equity structural rather than a promise.

## 4. Inputs and data sources

| Input | Source | Financial? | Verified |
|---|---|---|---|
| `PER_TRADE_LOTS`, `MAX_LOTS`, `MAX_AGG_EXPOSURE_LOTS`, concurrency, daily-stop units | frozen constants in the accepted contract file / test manifest | no | PROPOSED here |
| `volume_step`, `volume_min`, `volume_max` | broker symbol metadata via `SymbolSpec` (`src/guardian/adapters/mt5_readonly.py:115-117`) | no | UNVERIFIED values for `XAUUSD.` |
| `E`, `N` | contract-owned position ledger (firewall), keyed by ticket | no | to be built |
| `D`, `closed_trades_today` | contract-owned closed-trade ledger, computed from entry/exit prices and `lots × stop_points × value_per_point_lot` | no (derived arithmetic, not an account field) | to be built |
| `stop_points` | strategy signal, must be > 0 | no | enforced by boundary |
| `value_per_point_lot` | `RiskSpec.value_per_point_lot` (`src/guardian/domain/risk/sizing.py:48`), derived from `contract_size = 100.0` / `tick_size = 0.01` (`configs/config.toml:27-28`) | no | exact derivation **UNVERIFIED** |
| spread points | `symbol_info(...).spread` (`src/guardian/adapters/mt5_readonly.py:149-152`) | no | path exists |

Explicitly excluded inputs: `balance`, `equity`, `margin`, `free margin`, `margin level`, `profit`,
`credit`, account-currency conversion, and any MT5 account-financial call.

Unresolved dependency carried forward, not hidden: `[risk].risk_percent = 0.25`
(`configs/config.toml:33`) is **not** on this path. Its unit is still unresolved
(`PHASE12_DEMO_EXECUTION_PLAN.md:31`; the loader accepts `(0, 5]` as a percent at
`src/guardian/config/settings.py:379-380`, while `RiskSpec.risk_fraction` requires a fraction in `(0, 1)`
at `sizing.py:57`). Accepting this contract does **not** freeze that setting; the manifest must still
record it as off-path with justification, or `RISK_MANIFEST_NOT_FROZEN`
(`PHASE12_EXECUTION_BOUNDARY_CONTRACT.md:67`) stays raised.

## 5. Validation rules and failure behaviour (deny with reason code)

Contract-local codes are evaluated **before** the boundary call and deny unconditionally; they never
convert a boundary denial into an allow.

| # | Rule | Denial code | Effect |
|---|---|---|---|
| V1 | Missing/zero broker volume metadata | `FV_VOLUME_METADATA_UNVERIFIED` | deny |
| V2 | `volume_max < PER_TRADE_LOTS` | `FV_SYMBOL_CAPACITY_INSUFFICIENT` | deny |
| V3 | `PER_TRADE_LOTS < volume_min` or off `volume_step` | `FV_LOTS_BELOW_BROKER_MINIMUM` | deny |
| V4 | Daily stop reached (result ≤ −2 risk units or ≥ 3 closed trades) | `FV_DAILY_STOP_ENGAGED` | deny for the rest of the window |
| V5 | A position is already open | `FV_CONCURRENT_LIMIT` | deny |
| V6 | Aggregate headroom < `PER_TRADE_LOTS` | `FV_HEADROOM_INSUFFICIENT` | deny (never resize) |
| V7 | Final size off-step / out of broker range | `FV_STEP_MISALIGNED` | deny |
| V8 | Any non-finite, non-`Decimal`, negative or non-integer-lot input | `FV_INVALID_INPUT` | deny |
| V9 | Ledger unavailable, diverging from broker tickets, or unreconciled | `FV_LEDGER_UNAVAILABLE` | deny |
| V10 | Boundary returns not-admissible | boundary code, unchanged | deny |

Fail-closed defaults: unknown state denies; a contract exception denies; no fallback to a scaled size,
to an earlier size, or to A-04-style equity sizing. If the contract is not accepted, the gate stays
`BLOCKED` with `RISK_DATA_CONTRACT_MISSING` and exit code 2
(`scripts/phase12_gate.py:216`, `PHASE12_DEMO_EXECUTION_PLAN.md:9`).

## 6. Audit fields (per decision, written to the append-only order/event ledger)

`decision_id` (monotonic), `decision_utc`, `window_id`, `symbol`, `contract_version`
(`phase12.risk.fixed_volume.v1`), `per_trade_lots`, `max_lots`, `max_agg_exposure_lots`,
`concurrency_limit`, `exposure_before_lots`, `open_positions_before`, `daily_result_risk_units`,
`closed_trades_today`, `lots_emitted`, `stop_points`, `value_per_point_lot`, `volume_step`,
`volume_min`, `volume_max`, `spread_points`, `data_state`, `kill_switch_state`, `denial_code` (or
`ADMITTED`), `boundary_reason`, `boundary_exit_code`, `order_request_sha256`.

No account identifier, credential, balance, equity, margin or profit value appears in any field; the
redaction setting stays on (`configs/config.toml:40`).

## 7. Rule-to-denial-code mapping

| # | Contract rule | Boundary / gate code | Source |
|---|---|---|---|
| M1 | Size or aggregate exposure above its cap | `RISK_ESCALATION` | `PHASE12_EXECUTION_BOUNDARY_CONTRACT.md:28`; `phase12_boundary.py:325-330` |
| M2 | Nonzero risk fraction supplied on this path | `RISK_ESCALATION` | `PHASE12_EXECUTION_BOUNDARY_CONTRACT.md:28`; `phase12_boundary.py:327-328` |
| M3 | Contract accepted as the sole risk-data authority | `risk_data_authorized` true replaces `RISK_DATA_UNAUTHORIZED` | `PHASE12_EXECUTION_BOUNDARY_CONTRACT.md:37` |
| M4 | Contract absent/not accepted | `RISK_DATA_CONTRACT_MISSING` | `scripts/phase12_gate.py:216` |
| M5 | Missing/zero/wrong-side stop | `STOP_LOSS_MISSING`, `STOP_LOSS_INVALID_SIDE` | `PHASE12_EXECUTION_BOUNDARY_CONTRACT.md:29` |
| M6 | Spread over 30 points or negative | `SPREAD_BREACH` | `PHASE12_EXECUTION_BOUNDARY_CONTRACT.md:31` |
| M7 | Stale/unknown market data | `STALE_DATA` | `PHASE12_EXECUTION_BOUNDARY_CONTRACT.md:30` |
| M8 | Kill switch engaged | `KILL_SWITCH_ENGAGED` | `PHASE12_EXECUTION_BOUNDARY_CONTRACT.md:31` |
| M9 | Outside the 4h30m window | `OUTSIDE_WINDOW` | `PHASE12_EXECUTION_BOUNDARY_CONTRACT.md:26` |
| M10 | Missing/invalid A-09 chain; unauthorized window | `AUTHORIZATION_MISSING`, `AUTHORIZATION_HASH_INVALID` | `PHASE12_EXECUTION_BOUNDARY_CONTRACT.md:27` |
| M11 | LIVE/CONTEST/SIMULATED mode | `LIVE_MODE_FORBIDDEN` | `PHASE12_EXECUTION_BOUNDARY_CONTRACT.md:25` |
| M12 | Wrong symbol or server | `SYMBOL_MISMATCH`, `SERVER_MISMATCH` | `PHASE12_EXECUTION_BOUNDARY_CONTRACT.md:36` |
| M13 | Response not an explicit success | `UNEXPECTED_RESPONSE` | `PHASE12_EXECUTION_BOUNDARY_CONTRACT.md:32` |
| M14 | Malformed request object | `MALFORMED_REQUEST` | `scripts/phase12_boundary.py:367` (snapshot 2026-12-02T17:38Z) |

## 8. Test matrix (must pass before acceptance)

| ID | Test | Expected |
|---|---|---|
| T01 | Determinism: 1,000 repeated evaluations on identical inputs | byte-identical `lots` and decision |
| T02 | No account surface: AST/source scan of the contract module | no `MetaTrader5`, no `account_info`, no `balance`/`equity`/`margin`/`profit` reference (mirrors `PHASE12_EXECUTION_BOUNDARY_CONTRACT.md:47-49`) |
| T03 | `volume_step`/`volume_min`/`volume_max` missing or ≤ 0 | `FV_VOLUME_METADATA_UNVERIFIED` |
| T04 | `PER_TRADE_LOTS` below `volume_min` | `FV_LOTS_BELOW_BROKER_MINIMUM` |
| T05 | `volume_max` below `PER_TRADE_LOTS` | `FV_SYMBOL_CAPACITY_INSUFFICIENT` |
| T06 | Open position exists | `FV_CONCURRENT_LIMIT` |
| T07 | Headroom < `PER_TRADE_LOTS` | `FV_HEADROOM_INSUFFICIENT`, size **not** reduced |
| T08 | Daily result −2.01 risk units / 3 closed trades | `FV_DAILY_STOP_ENGAGED`; reset only on a new window |
| T09 | After a loss, next size equals previous size | no martingale, no growth (assert equality) |
| T10 | Any nonzero `requested_risk_fraction` | `RISK_ESCALATION` (`PHASE12_EXECUTION_BOUNDARY_CONTRACT.md:28`) |
| T11 | `requested_lots` mutation above `MAX_LOTS` | `RISK_ESCALATION` |
| T12 | Aggregate mutation above `MAX_AGG_EXPOSURE_LOTS` | `RISK_ESCALATION` |
| T13 | Stop = 0 / absent / wrong side | `STOP_LOSS_MISSING` / `STOP_LOSS_INVALID_SIDE` |
| T14 | Spread 31 > 30, and −1 | `SPREAD_BREACH` |
| T15 | `STALE`, `UNKNOWN` data state | `STALE_DATA` |
| T16 | Kill switch engaged | `KILL_SWITCH_ENGAGED` |
| T17 | Mode LIVE / CONTEST / SIMULATED | `LIVE_MODE_FORBIDDEN` |
| T18 | Ledger/broker ticket divergence | `FV_LEDGER_UNAVAILABLE`, execution stops |
| T19 | Mutation probe per contract guard | neutralised guard flips the matching denial to allow; a surviving guard is untested (`PHASE12_EXECUTION_BOUNDARY_CONTRACT.md:55-58`) |
| T20 | Denial path exits 2, admissible path exits 0 | `scripts/phase12_boundary.py:166-167` (snapshot 2026-12-02T17:38Z) |

Acceptance also requires: full suite green against a recorded baseline, exact commands and exit codes,
frozen source revision and environment fingerprint, and an **independent read-only Inspector PASS**
(`PHASE12_DEMO_EXECUTION_PLAN.md:65`). A developer-run green suite is not acceptance.

## 9. What remains for the owner

The owner must make one decision: **accept, amend or reject `phase12.risk.fixed_volume.v1` as the
Phase 12 risk-data authority in place of A-04.**

If accepted, the record is written with `scripts/record_approval.py` as a **new** id (never by rewriting
an existing approval, `approvals/README.md:18`), with these exact fields (schema at
`scripts/record_approval.py:53-63`):

| Field | Exact required wording |
|---|---|
| `approval_id` | a new id, e.g. `A-10` — never a reused or overwritten id |
| `action` | `accept fixed-volume risk contract phase12.risk.fixed_volume.v1 as the Phase 12 risk-data authority` |
| `scope` | `Fixed-volume sizing: per-trade 0.01 lots, max 0.02 lots, aggregate exposure 0.02 lots, max 1 concurrent position, daily loss stop 2 risk units or 3 closed trades, whichever first. No account financial field is read; requested and cap risk fraction are fixed at zero. DEMO only, single 4h30m window. Does not grant A-04, does not authorize LIVE or CONTEST, does not waive any boundary, kill-switch, audit or Inspector gate, and takes effect only after independent Inspector PASS on the frozen implementation.` |
| `phase` | `12` |
| `approver` | owner's own name/identifier — never an agent |
| `expires` | `Single use; expires at the end of the authorized 4h30m window or upon any safety-gate change or revocation` |
| `note` | `Alternative to A-04. Hash chain is tamper evidence, not a cryptographic signature.` |
| `granted_utc`, `prev_sha256`, `record_sha256` | generated by the tool; do not hand-edit |

Also required from the owner (a freeze, not an approval): the final numeric values in §2 and the
`XAUUSD.` volume metadata captured from the terminal, recorded in the test manifest.

## 10. Do not weaken

- Accepting this contract never changes an existing gate to `pass`.
- It never edits or replaces historical `A-08` or `A-09` records, and never rewrites an approval file
  (`approvals/README.md:18`).
- It never authorizes LIVE, CONTEST or SIMULATED execution
  (`PHASE12_EXECUTION_BOUNDARY_CONTRACT.md:25`) and never authorizes A-04 by implication.
- It never raises `max_spread_points`, `PER_TRADE_LOTS`, the exposure cap or the concurrency limit after
  acceptance, and never introduces a scaling factor, martingale, grid or averaging-down path
  (`PHASE12_DEMO_EXECUTION_PLAN.md:21`).
- It does not resolve or reinterpret `risk_percent = 0.25`; that stays unresolved and off-path until the
  manifest freezes it.
