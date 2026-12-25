# Phase 12 — execution boundary frozen, A-09 verified, gate still BLOCKED

**Date:** 2026-12-02 (UTC)
**Repository:** `nafeZ1361/ketabkhane-ai-xauusd`
**PR:** #26 (`work/guardian-phase12-prep-20261202` → `work/guardian-phase11-demo-readiness-20261202`), Draft, unmerged
**Commit:** `c6b8018bd28faa1e242cdf3ca40869bfc0a417d4`
**Verdict:** **BLOCKED**

---

## 1. Correction to the stated blockers

The brief listed `approvals/A-09.json` as missing. It is **present** at the PR head and it verifies:

```
A-09 record_sha256  sha256:a9f8d36c…893919
recomputed          sha256:a9f8d36c…893919   match
prev_sha256         sha256:d7126270…6acdf9
A-08 record_sha256  sha256:d7126270…6acdf9   chain intact
```

The plan document asserted an "empty approvals/ directory". That statement was false and has been
corrected, together with the file itself: `PHASE12_DEMO_EXECUTION_PLAN.md` had been committed as a
single line containing literal `\n` sequences (zero real newlines), so it rendered as one paragraph.
It now has 70 real newlines and the same content, plus corrected gate-state text.

## 2. What was built

**`scripts/phase12_boundary.py`** — a frozen, pure admissibility contract
(`phase12.execution_boundary.v1`). It takes a fully described request and returns a decision plus a
stable reason code. No I/O, no MT5, no socket, no account field, no order construction. Eight
invariants, checked in a fixed order, each failing closed:

| Invariant | Reason code |
|---|---|
| DEMO only (no LIVE / CONTEST / SIMULATED) | `LIVE_MODE_FORBIDDEN` |
| exact instrument, approved server | `SYMBOL_MISMATCH`, `SERVER_MISMATCH` |
| inside the single authorized window | `OUTSIDE_WINDOW` |
| A-09 present, hash valid, window authorized | `AUTHORIZATION_MISSING`, `AUTHORIZATION_HASH_INVALID` |
| risk data authorized (A-04 or fixed-volume) | `RISK_DATA_UNAUTHORIZED` |
| no per-trade / fraction / aggregate escalation | `RISK_ESCALATION` |
| mandatory stop on the correct side | `STOP_LOSS_MISSING`, `STOP_LOSS_INVALID_SIDE` |
| fresh data, spread bound, kill switch clear | `STALE_DATA`, `SPREAD_BREACH`, `KILL_SWITCH_ENGAGED` |
| only an acknowledged success counts | `UNEXPECTED_RESPONSE` |

**`PHASE12_EXECUTION_BOUNDARY_CONTRACT.md`** — freezes each invariant against its positive test, its
negative test and its mutation probe.

**`scripts/phase12_gate.py`** — now verifies the A-09 record instead of assuming it:
`verify_approval_record` recomputes `record_sha256` over the sorted JSON body exactly as
`scripts/record_approval.py` writes it, and `_chain_intact` compares `prev_sha256` with
`A-08.record_sha256`. The gate also recognises the frozen boundary contract by version string.

**Tests.** 43 focused cases: 23 boundary assertions (positive plus one per denial reason, AST scan for
forbidden imports, version pin), 10 mutation probes (each guard neutralised in a temporary module must
flip its own denial to allowed), 9 gate assertions including tampered-record and broken-chain cases.

**One test assertion corrected.** `test_repository_snapshot_does_not_synthesize_missing_authorization`
asserted `A09_MISSING`, which became false when A-09 was added. It now asserts the truthful state —
BLOCKED, no A09 blocker, risk contract missing — and two new tests cover digest tampering and the
A-08 chain, which the old assertion never exercised.

## 3. Results

| Check | Result |
|---|---|
| Focused Phase 12 | **43 passed**, exit 0 |
| Full Guardian suite | **690 passed**, exit 0 |
| `compileall -q src scripts tests` | exit **0** |
| `pip check` | `No broken requirements found.` |
| CI `guardian-ci` for `c6b8018` | run `46930962282` — **success** |
| PR #26 check `test` | **SUCCESS** (was failing before this commit) |

Gate on the repository snapshot:

```
status   BLOCKED   exit 2
blockers ('RISK_DATA_CONTRACT_MISSING', 'RISK_MANIFEST_NOT_FROZEN', 'INSPECTOR_PASS_MISSING')
```

`A09_*` and `EXECUTION_BOUNDARY_NOT_FROZEN` no longer appear: the record verifies and the contract is
frozen. The remaining three are genuine and none of them can be cleared by me.

## 4. Remaining blockers

| # | Blocker | Why it cannot be cleared here |
|---|---|---|
| 1 | `RISK_DATA_CONTRACT_MISSING` | A-04 is not granted and no accepted fixed-volume risk contract exists. A-04 authorizes reading balance/equity — an owner authorization, not an engineering task |
| 2 | `RISK_MANIFEST_NOT_FROZEN` | the manifest must pin the resolved 0.25 risk unit, sizing path and limits; it depends on (1) |
| 3 | `INSPECTOR_PASS_MISSING` | no Phase 12 inspector workflow exists in the repository, and no independent inspection has been run for this revision |

**Exact A-04 format**, if the owner chooses that path (created by the existing tool, never by hand):

```
python scripts/record_approval.py --id A-04 \
  --action "read balance/equity" \
  --scope "<minimum fields strictly required for sizing>" \
  --phase 4 --approver "<owner>" --expires "<bounded or none>" --note "<rationale>"
```

The record then carries `prev_sha256` = A-09's digest and its own `record_sha256`; `verify_approval_record`
accepts it with no code change. The alternative — a fixed-volume risk contract that needs no account
financial field — is the only path that keeps A-04 closed, and it requires an accepted decision record
before it can be counted.

## 5. Verdict

**BLOCKED.** Everything that can be completed without an owner authorization or an independent
inspector has been completed and is green. No approval, signature or authorization was fabricated, and
no MT5 import, account read, order construction or execution occurred.

**Next action required:** an owner decision on the risk-data path — grant A-04 with the scope above, or
approve a fixed-volume risk contract for Phase 12 — followed by freezing the risk manifest. Independent
inspection cannot even be scheduled until a Phase 12 inspector workflow exists.

## 6. Evidence

| Item | Value |
|---|---|
| Commit | `c6b8018bd28faa1e242cdf3ca40869bfc0a417d4` |
| `scripts/phase12_boundary.py` | `c0384b78924e95c1472a9b3e62f7b8f140a1ca323ed6e40c7e6f9965b77232c9` |
| `scripts/phase12_gate.py` | `916892786a7c214de40b3be80bfe408a8afec66a2f5bcd6f3317386d67030a87` |
| `tests/unit/test_phase12_boundary.py` | `fec6954c4634dc93f19bebb5eb08493b8b90eec71ec7c753ae969f70b5d59eca` |
| `tests/unit/test_phase12_boundary_mutation.py` | `e336a91488788b813604d23b487d2c8f2f2808f978d7dd8edccd1f0d0c0c461e` |
| `tests/unit/test_phase12_gate.py` | `d89387fbff5f954364b448d33655dd938c9b21bd4831e58a515453648636cd12` |
| `PHASE12_EXECUTION_BOUNDARY_CONTRACT.md` | `429a27f81ad6611d610e77863c107d6b9dda8db07c879084c8dc0b1499923d63` |
| `PHASE12_DEMO_EXECUTION_PLAN.md` | `a27af42c05b39712de7fc6e13bcb825f080a222961c6bc3fd0eb5ba62ebfa6a6` |
