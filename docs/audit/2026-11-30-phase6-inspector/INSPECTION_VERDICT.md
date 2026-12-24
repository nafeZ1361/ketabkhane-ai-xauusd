# Phase 6 independent review — BLOCK

**Record id:** `PHASE6-REVIEW-e8e5c8f`
**Date:** 2026-11-30 (UTC)
**Repository:** `nafeZ1361/ketabkhane-ai-xauusd`
**PR:** #19 (Draft, open, unmerged)
**Branch:** `work/guardian-phase6-backtest-20261130`
**Target commit:** `e8e5c8f4923ee3ba12b00b19e844d917053917b1`
**Verdict:** **BLOCK**

---

## 0. Independence status — read this first

This review was **not** performed under the `GuardianInspector` identity, because that identity
cannot be obtained in this environment:

| Requirement | Observed |
|---|---|
| Local `GuardianInspector` account | exists, SID `…-1004`, **Enabled = False**, password unknown |
| Session privilege | `desktop-2nlf7cp\icfixer.ir`, **non-elevated**, `Administrators` deny-only |
| Ability to enable / re-key the account | none without administrator rights |
| GitHub `Guardian Phase 6 Independent Inspector` | workflow id `434786498` exists, but `guardian-phase6-independent-inspector.yml` is **absent at `e8e5c8f`** and absent on `main`, so it cannot be dispatched at this SHA |
| `phase6_inspector.py` harness at `e8e5c8f` | **404 — not present in the candidate** |

The instruction forbids using the outdated harness without first verifying its compatibility with this
candidate. That harness is not part of the candidate and could not be verified against it, so it was not
used. Consequently **no independent PASS exists and none is claimed**. Independence is
`NOT ESTABLISHED` for this target.

The verdict below is **BLOCK**, and it does not depend on independence: it rests on a reproducible
coverage defect that any reviewer can re-run.

## 1. Frozen target

| Item | Value |
|---|---|
| Commit | `e8e5c8f4923ee3ba12b00b19e844d917053917b1` |
| Archive (`git archive`, subtree `ایجنت/xauusd-guardian`) | `d52141c206ec243cfcc29783f4153ab2664e7b38906810c085ceef68eb5c6461` |
| Snapshot files | 280 |
| Manifest before | `e36a9160fc1dd5ad5969dc35c3e0b9778df780a83138ac3446c6b9bf15bf8c71` |
| Manifest after | `e36a9160fc1dd5ad5969dc35c3e0b9778df780a83138ac3446c6b9bf15bf8c71` |
| Drift | **none** — identical |

Mutation probes ran on a disposable copy at `C:\GuardianP6\mut`; the snapshot was never written to.
`compileall` ran with `PYTHONPYCACHEPREFIX` outside the snapshot.

## 2. Test results

| Check | Result |
|---|---|
| Focused `tests/unit/test_backtest.py` | **18 passed**, exit 0 |
| Full Guardian suite | **567 passed**, exit 0 |
| `compileall -q src scripts tests` | exit **0** |

All green. The block is not a test failure; it is an untested-path finding.

## 3. Mutation probes (10 mutations, disposable copy, every restore hash-verified)

| # | Guard disabled | Result |
|---|---|---|
| M1 | reversed/duplicate timestamp rejection | **killed** — 2 tests |
| M2 | forming-bar cutoff | **killed** — 1 test |
| M3 | OHLC validation | **killed** — 1 test |
| M4 | **stop-first same-bar collision** | **SURVIVED** |
| M5 | **long-side gap stop fills at bar open** | **SURVIVED** |
| M6 | full source-revision validation | **killed** — 1 test |
| M7 | quarantine filter | **killed** — 1 test |
| M8 | `ORDER BY rowid` | survived — equivalent under `NOT INDEXED` |
| M9 | **opposite-signal exit at bar open** | **SURVIVED** |
| M10 | no-lookahead signal index (`index-1` → `index`) | **killed** — 1 test |

Killed 6 / 10; survived 4, of which three change reported PnL.

## 4. Findings

### P6-COV-1 — BLOCKING — exit semantics have no test coverage

`tests/unit/test_backtest.py` contains **no** reference to gaps, collisions, stop prices, target prices
or opposite-signal exits. Disabling each of those three branches leaves the suite at 18/18:

| Mutation | Behaviour after mutation | Effect on PnL |
|---|---|---|
| M4 stop-first collision | target wins when both levels are touched in one bar | overstates results on collision bars |
| M5 long gap stop | long stop fills at the level instead of the adverse gap open | understates losses on gap-down bars |
| M9 opposite-signal exit | position is held until stop/target instead of exiting at the next open | changes trade count and PnL |

`D-046` and the module's own `assumptions` block advertise `stop_target_collision: stop_first`,
`gap_stop_fill: bar_open` and `gap_target_fill: target_level_no_favorable_gap_improvement`. Those are
exactly the semantics the brief asks to review, and exactly the ones no test holds in place. The
behaviour is correct today by inspection; the guarantee is absent. Per the project's own standard a rule
no test protects is a rule that will be lost, and the gate cannot be accepted on an unverified PnL path.

### P6-COV-2 — INFO — `ORDER BY rowid` not proven necessary

Removing `ORDER BY rowid` does not change behaviour because `NOT INDEXED` forces a table scan that
returns rows in rowid order. This is an equivalent mutant, not a behaviour defect, but it means the
clause is not independently justified by a test. The rowid-ordering limitation recorded in `D-047`
should be restated as an explicit assumption rather than an enforced guarantee.

### Observation — quarantine filter and NULL run ids

The adapter excludes `run_id IN (SELECT run_id FROM feed_runs WHERE status = 'QUARANTINED')`. A bar
whose `run_id` is `NULL` is excluded by `NOT IN` semantics, which is fail-closed and acceptable, but it
is implicit rather than stated.

## 5. Area-by-area result

| Area | Result |
|---|---|
| Deterministic lifecycle, no lookahead | **verified** — entry at next bar open from the prior bar's signal; M10 killed by `test_signal_entry_occurs_at_next_bar_open` |
| SQLite read-only, quarantine filtering | **verified** — `mode=ro`, `PRAGMA query_only`, SELECT-only; M7 killed |
| Reversed/duplicate timestamps, rowid limitation | **verified** for timestamps (M1 killed); rowid limitation not proven (P6-COV-2) |
| OHLC + source revision validation | **verified** — M3 and M6 killed |
| Risk sizing, spread, slippage, fees, PnL | **partially verified** — cost model tested (`test_trade_costs_and_risk_sizing_are_explicit`, `test_cost_stress_changes_report_and_does_not_improve_net_pnl`); PnL composition reviewed and internally consistent |
| Stop/target gaps, collisions, opposite-signal exits | **NOT VERIFIED** — P6-COV-1 |
| Deterministic report hashes, atomic output | **verified by review** — canonical JSON digest, no timestamps in content, stage-dir + same-volume rename, refuses an existing target |
| Forbidden MT5/broker/account/order/network | **verified** — no `MetaTrader5`, no socket/HTTP, no account fields; one docstring prohibition in `adapters/mt5_market.py:7`; static test `test_backtest_production_sources_have_no_broker_or_order_surface` present |

## 6. What would clear the block

1. Add focused tests that pin the three exit semantics: a same-bar stop/target collision, a long
   gap-down stop, and an opposite-signal exit at the next open — each must fail under M4/M5/M9.
2. Re-run this review on the resulting commit with a genuinely separate inspector identity, or restore
   the Phase 6 inspector harness and workflow to the candidate so the GitHub inspector can run at the
   exact SHA.

## 7. Governance

PR #19 remains **Draft, open, unmerged** at `e8e5c8f…`. No source file was modified; the snapshot
manifest is identical before and after. No MT5, broker, account, order, LIVE or DEMO access. No
destructive Git operation.

## 8. Evidence

`docs/audit/2026-11-30-phase6-inspector/`

| File | Content |
|---|---|
| `evidence/manifest-before.files.sha256`, `evidence/manifest-after.files.sha256` | 280-file listings, identical |
| `evidence/mutation-results.json` | per-mutant exit, killed tests, restore status |
| `evidence/M*.pytest.log` | raw focused-suite output per mutant |
| `harness/mutate_p6.py` | the mutation instrument |
