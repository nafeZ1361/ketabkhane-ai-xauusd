# Phase 6 re-verification at cebb6e7 — BLOCK (independence only)

**Record id:** `PHASE6-REVERIFY-cebb6e7`
**Date:** 2026-11-30 (UTC)
**Repository:** `nafeZ1361/ketabkhane-ai-xauusd`
**PR:** #19 (Draft, open, unmerged)
**Branch:** `work/guardian-phase6-backtest-20261130`
**Target commit:** `cebb6e7566287c7371329d26e7475e3cc0c84239`
**Substantive result:** **PASS** — P6-COV-1 is closed
**Gate verdict:** **BLOCK** — sole ground: independent identity not established

---

## 0. Independence — not established, not claimed

| Requirement | Observed |
|---|---|
| Local `GuardianInspector` | exists, SID `…-1004`, **Enabled = False**, password unknown |
| Local `Administrator` | also disabled; only `icFixer.ir` is active |
| Session | `desktop-2nlf7cp\icfixer.ir`, **non-elevated**, `Administrators` deny-only |
| GitHub Phase 6 Inspector | `guardian-phase6-independent-inspector.yml` and `phase6_inspector.py` are **still absent at `cebb6e7`** — cannot be dispatched at this SHA |

No separate, authorized identity was obtainable, so this run is a developer-side verification. It is
**not** an Inspector PASS and none is claimed. Everything below is reproducible by anyone; the
substantive conclusions do not depend on who ran them, but the gate does.

## 1. Preservation

| Item | State |
|---|---|
| Previous evidence set (`docs/audit/2026-11-30-phase6-inspector/`) | **untouched** — its 19-entry index re-verifies, 0 mismatches |
| New evidence directory | `docs/audit/2026-11-30-phase6-reverify-cebb6e7/` |
| Production source | not modified; mutation work done on `C:\GuardianP6\mut-targeted` |

## 2. Frozen target

| Item | Value |
|---|---|
| Commit | `cebb6e7566287c7371329d26e7475e3cc0c84239` |
| Branch head and `refs/pull/19/head` | both `cebb6e7…` (re-checked before and after) |
| Archive | `141ab2956cc50e3e4807b5c4928d8878038530bfe97b145e62bebc2431a7b215` |
| Snapshot files | 280 |
| Manifest before | `679256e4e3aa3b9893f92b8e489bf684997a6e9803679172e5f682a176e26f58` |
| Manifest after | `679256e4e3aa3b9893f92b8e489bf684997a6e9803679172e5f682a176e26f58` |
| Drift | **none** |

## 3. The three new tests, run individually

| Test | Exit | Result |
|---|---|---|
| `test_same_bar_stop_target_collision_is_stop_first` | **0** | 1 passed |
| `test_long_stop_gap_fills_at_adverse_bar_open` | **0** | 1 passed |
| `test_opposite_closed_bar_signal_exits_at_current_open_before_intrabar` | **0** | 1 passed |

They force the signal stream through `monkeypatch` on `ema_cross.evaluate` only; the exit logic under
test (`_gap_hit`, `_intrabar_hit`, the opposite-signal branch) runs untouched. They are genuine
behavioural assertions, not tautologies.

## 4. Targeted mutation proof

Each mutation was applied to a disposable copy and the **corresponding test** was run alone.

| Mutation | Corresponding test | Single-test result | Killed by its own test | Focused file |
|---|---|---|---|---|
| M4 stop-first collision | `…collision_is_stop_first` | exit 1, exactly that test failed | **yes** | 1 failure |
| M5 long gap-stop at open | `…gap_fills_at_adverse_bar_open` | exit 1, exactly that test failed | **yes** | 1 failure |
| M9 opposite-signal exit | `…opposite_closed_bar_signal_exits…` | exit 1, exactly that test failed | **yes** | 1 failure |

Every mutant was restored and re-hashed (`restored: true` for all three); the final focused run is
exit 0 with 21 passed. The custody snapshot was never written to.

## 5. Regression checks

| Check | Result |
|---|---|
| Focused `tests/unit/test_backtest.py` | **21 passed** (18 + 3 new), exit 0 |
| Full Guardian suite | **570 passed**, exit 0 |
| `compileall -q src scripts tests` | exit **0** |

## 6. Findings

| Id | Status |
|---|---|
| **P6-COV-1** — exit semantics untested (previous BLOCK) | **CLOSED** — three tests added; M4/M5/M9 each killed by its own test |
| **P6-COV-2** — `ORDER BY rowid` not proven necessary | **OPEN, informational** — not re-probed this round; equivalent mutant under `NOT INDEXED`, as recorded before |
| **IND-1** — no independent identity | **OPEN, blocking for acceptance** |

## 7. What would clear the gate

One of:

1. Enable the local `GuardianInspector` account with a one-time password and `(RX)` plus write-`Deny` on
   a custody snapshot (administrator action), then run this same procedure under that token; or
2. Restore the Phase 6 inspector workflow and harness to the candidate (or publish them on a pinned
   independent branch) and dispatch it at `cebb6e7…`; or
3. An independently controlled machine or attested human reviewer.

Only then can this PASS be recorded as an independent Inspector PASS.

## 8. Evidence

`docs/audit/2026-11-30-phase6-reverify-cebb6e7/`

| File | SHA-256 |
|---|---|
| `evidence/manifest-before.files.sha256` | `679256e4e3aa3b9893f92b8e489bf684997a6e9803679172e5f682a176e26f58` |
| `evidence/manifest-after.files.sha256` | `679256e4e3aa3b9893f92b8e489bf684997a6e9803679172e5f682a176e26f58` |
| `evidence/mutation-results.json` | `f5e21ebbfc5eeb489cd9cc1a9dea29b681072ecf30fad18d53f5f564a321ffbb` |
| `evidence/test_same_bar_stop_target_collision_is_stop_first.out` | `1da4baa98f8941800891d25b659cae96fd55558c102ebc824cf6e49a2f3841ff` |
| `evidence/test_long_stop_gap_fills_at_adverse_bar_open.out` | `9b02778cb61c4d7ef3caacf0ec35ddbaafd17d7639685d1455f4c565adfd0c88` |
| `evidence/test_opposite_closed_bar_signal_exits_at_current_open_before_intrabar.out` | `ac06e9859ec73e81c7b04ccec0f3ddf6cb2bd309a00a256f206f9ab5068a4dca` |
| `evidence/M4_stop_first_collision.single-test.log` | `83ff9a4ac602fe27bb531100d0c02341cebe1d105cf14a32cffd678a2255dd8f` |
| `evidence/M5_gap_stop_fills_at_open.single-test.log` | `3dbc71d34983109813aab60d0e1b8dd7d3cce8d625dd6765e37b7394c2ed15ea` |
| `evidence/M9_opposite_signal_exit.single-test.log` | `2867a0524b2fb406e1eeb47fc48f38e3ceb549d50a77cf153f783bad3c14221b` |
| `evidence/full-suite.out` | `338780c34edc371713325554ef46d735b4b770570bb732da11dca264bbac43de` |
| `harness/mutate_targeted.py` | see `EVIDENCE.sha256` |
