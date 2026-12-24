# PR / BRANCH AUDIT — 2026-12-09

Method: GitHub REST read (public, unauthenticated) for the PR set; local `git` refs for changed-file
counts (`git diff --name-only <merge-base>..<head>`). Read-only: **nothing was merged, closed,
rebased, retargeted or pushed.**

Limits: the REST API without a token exposes no review decisions, no mergeability and no CI logs,
so `review status` and `mergeability` columns are `UNVERIFIED` for every row. CI is recorded only
where check runs were actually read for the exact SHA.

## 1. The 30 open PRs

`files` = files changed against the merge-base with the base branch. Ordered by number.

| PR | Title | Head → Base | Head SHA | files | Class |
|---|---|---|---|---|---|
| 36 | P0: AGENTS + guardian-auditor skill, conflict closure, merge readiness, evidence gate | `work/P0-5-agents-skill-20261206` → `docs/guardian-master-charter-20261205` | `3cced9c` | 61 | **DUPLICATE** of #35 |
| 35 | Work/p0 5 agents skill 20261206 | `work/P0-5-agents-skill-20261206` → `main` | `3cced9c` | 528 | **OWNER_DECISION** |
| 34 | docs(guardian): Persian master charter + roadmap | `docs/guardian-master-charter-20261205` → `work/guardian-dataset-aromarkets-20261204` | `d1ef6e3` | 15 | KEEP |
| 33 | Port short-side ATR ASK execution fix onto current research branch | `fix/atr-short-ask-current-base-20261204` → `work/guardian-dataset-aromarkets-20261204` | `5afffc2` | 3 | **KEEP** (P0 fix, superset) |
| 32 | Harden experiment ledger malformed-input handling | `fix/experiment-ledger-type-guards-20261204` → same base | `b1962c0` | 2 | KEEP |
| 31 | Harden ML evaluation protocol validation | `fix/ml-evaluation-protocol-guards-20261204` → same base | `a4edf8a` | 3 | KEEP |
| 30 | Correct short-side ATR stop/target spread execution | `fix/backtest-short-exit-spread-20261204` → same base | `d8cda47` | 3 | **SUPERSEDED** by #33 |
| 29 | Fix overlapping walk-forward OOS windows | `fix/walk-forward-oos-overlap-20261204` → same base | `1fc50b0` | 2 | KEEP |
| 27 | Phase 9: independent audit of accepted Phase 8 | `work/guardian-phase9-independent-audit-20261203` → `work/guardian-phase8-integration-20261129` | `9f7dbc3` | 5 | **BLOCKED** (own audit workflow failed on this SHA) |
| 26 | Phase 12: prepare controlled DEMO validation gates | `…phase12-prep-20261202` → `…phase11-demo-readiness-20261202` | `56a9cb6` | 89 | KEEP (chain tip) |
| 25 | Phase 11: begin DEMO readiness assessment (execution disabled) | `…phase11…` → `…phase10-remediation-20261202` | `de756d3` | 9 | KEEP |
| 24 | Phase 10: reconcile Phase 9 audit findings | `…phase10…` → `…phase9-independent-audit-20261202` | `83509a0` | 11 | KEEP |
| 23 | Phase 9: independent read-only Guardian audit | `…phase9…` → `…phase8-integration-20261129` | `9eadf40` | 4 | KEEP |
| 20 | Phase 6: pinned read-only Inspector harness | `…phase6-inspector-20261130` → `…phase6-backtest-20261130` | `a3bdcf0` | 2 | KEEP |
| 19 | Phase 6: deterministic offline backtest | `…phase6-backtest-20261130` → `…phase5-final-closure-20261129` | `cebb6e7` | 8 | KEEP |
| 18 | Phase 8: fail-closed Guardian integration | `…phase8-integration-20261129` → `…phase7-monitoring-20261129` | `517e644` | 8 | KEEP |
| 17 | Phase 7: read-only operational monitoring | `…phase7-monitoring-20261129` → `…phase6-backtest-plan-20261129` | `66509a1` | 18 | KEEP |
| 16 | Phase 6: pre-register deterministic backtest scope | `…phase6-backtest-plan-20261129` → `…phase5-final-closure-20261129` | `dffddba` | 8 | KEEP |
| 15 | Phase 5: F8 final verification and closure | `…phase5-final-closure-20261129` → `…phase5-f7-audit-redaction-20261129` | `1e0c761` | 4 | KEEP |
| 14 | F8: final adversarial and regression verification | `…phase5-f8-final-verification-20261129` → `…f7-audit-redaction-20261129` | `9507bdc` | 5 | KEEP |
| 13 | F7: mandatory redaction and tamper-evident audit trail | `…f7-audit-redaction-20261129` → `…f6-execution-disabled-20261129` | `9a0c1d3` | 7 | KEEP |
| 12 | F6: disabled execution boundary | `…f6-execution-disabled-20261129` → `…f5-kill-switch-20261127` | `1e38d38` | 6 | KEEP |
| 11 | F5: persistent fail-safe kill switch and recovery | `…f5-kill-switch-20261127` → `…f4-worker-20261127` | `43a3211` | 10 | KEEP |
| 10 | F4: restricted worker + replay-resistant IPC | `…f4-worker-20261127` → `…f3-risk-20261127` | `c2bf2d4` | 14 | KEEP |
| 9 | test(ci): make A4 pipeline independent of local market data | `work/a4-synthetic-fixture-20261126` → `fix/w1-timezone-validation` | `29ba5fc` | 1 | KEEP |
| 8 | Draft: Phase 5 entry remediation + bounded Phase 12 DEMO plan | `work/guardian-phase5-entry-20261123` → `integration/d008-offline-closure-20261122` | `58878fd` | 21 | KEEP (draft) |
| 7 | Draft: carry D-008 offline closure onto current Guardian branch | `integration/d008-offline-closure-20261122` → `fix/w1-timezone-validation` | `cc106b5` | 15 | KEEP (draft) |
| 6 | Guardian: risk controls, cost-aware backtest, robustness, monitoring, Second Brain design | `work/guardian-risk-research-second-brain-audit` → `fix/w1-timezone-validation` | `04e95c4` | 23 | OWNER_DECISION |
| 5 | feat(ml-v2): triple-barrier + features + DNN (NOT-TRADABLE) | `feat/ml-v2-geometry-features-dnn` → `main` | `5bb82d7` | 13 | **BLOCKED** by validation foundation (§4D) |
| 4 | fix(a2.5): gate-level DSR/PBO + pytest.ini restoration | `feat/a2.5-ledger-metrics` → `main` | `27e54d4` | 21 | KEEP |

## 2. Overlap and duplication (verified)

| Finding | Evidence |
|---|---|
| #35 and #36 are the **same commit** on two bases | both heads `3cced9c`; a merge of one makes the other empty |
| #30 and #33 patch the **same defect with byte-identical engine code** | `git diff 5afffc2 d8cda47 -- …/backtest.py` → empty |
| #33 carries **26 more test lines** than #30 | `git diff --stat d8cda47 5afffc2` → `test_backtest.py | 26 -` |
| The defect is still live on the shared base | `origin/work/guardian-dataset-aromarkets-20261204` @ `d80e2a2`: 0 occurrences of the ASK path |
| `main` does not contain the engine at all | `git cat-file -e origin/main:…/domain/backtest.py` → absent |
| #36 targets a **docs** branch, not `main` | base `docs/guardian-master-charter-20261205` |

## 3. Dependency graph (as it actually is)

```
main  c667cdb  (red: 12 consecutive drift-check failures)
├── #4   feat/a2.5-ledger-metrics            (root research, 21 files)
├── #5   feat/ml-v2-…                        (ML, blocked by validation foundation)
└── #35  work/P0-5-agents-skill-20261206     (528 files — integration of everything below)
         └── #36 (same commit, retargeted at #34's branch)

fix/w1-timezone-validation  dfa5c96  (local HEAD fa642b7, ahead 6)
├── #9   a4-synthetic-fixture                (1 file)
├── #6   risk / cost / monitoring / Second Brain (23 files)
├── #7   integration/d008-offline-closure → #8 phase5-entry
│        └── #10 F4 → #11 F5 → #12 F6 → #13 F7 → {#14 F8, #15 closure}
│             └── {#16 plan, #19 backtest} → #17 monitoring → #18 integration
│                  └── {#23 phase9, #27 phase9-audit} → #24 → #25 → #26
└── work/guardian-dataset-aromarkets-20261204  d80e2a2
     ├── #29 walk-forward OOS
     ├── #31 ML-protocol guards
     ├── #32 ledger type guards
     ├── #33 short-side ASK fix  (P0)   ← supersedes #30
     └── #34 docs charter → #36
```

## 4. Shortest safe completion path (recommendation only — no action taken)

1. **Owner decision:** keep `#33`, mark `#30` superseded. One line of policy, zero code risk,
   and it unblocks the only P0 correctness defect that is currently sitting unmerged.
2. **Independent inspection** of `5afffc2` (3 files, exact SHA). Only then can that fix be `ACCEPTED`.
3. Reconcile the **dataset branch** first (`#29`, `#31`, `#32`, `#33`, `#34`) — it is the base of
   every December fix and the only branch that carries the corrected-DB research stack.
4. Then the **phase chain** `#7 → #8 → #10…#18 → #23/#27 → #24 → #25 → #26`, in order, one
   inspection each. #27 must not be trusted until its own failed workflow on `9f7dbc3` is explained.
5. **#35 last**, and only after it is split or reviewed: 528 files in one PR cannot be independently
   inspected as a unit, which by itself makes it unmergeable under Directive §8.

Do not merge the chain to obtain a green `main`: `main` is red for a documentation reason
(T-013), not because of these branches.

## 5. Explicitly not done

No merge, close, retarget, rebase, cherry-pick, force-push or branch-protection change.
`mergeable` and `reviewDecision` are unmeasured — this environment has no authenticated GitHub
session, so reporting them would be invention.
