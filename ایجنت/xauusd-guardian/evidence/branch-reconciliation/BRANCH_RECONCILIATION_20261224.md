# Branch Reconciliation — Transfer Branch vs main

**Updated:** 2026-12-25  
**Repository:** `nafeZ1361/ketabkhane-ai-xauusd`  
**PR:** [#43](https://github.com/nafeZ1361/ketabkhane-ai-xauusd/pull/43)  
**PR source branch:** `codex/guardian-ledger-integrity-20261211`  
**PR head at checkpoint 2:** `e37ddcb9268299bec869cc576901a18d2e9937c6`  
**Base:** `main` at `c667cdb5ed3ad2707a6205bb2c672c93f409c00e`

## 1. Executive result

**Disposition: BLOCKED — DO NOT MERGE.** PR #43 is open, not merged, and GitHub reports `mergeable_state=blocked`. At the inspected head SHA it contains 877 changed files, 38 commits, +128,252/-57 lines, 11 unresolved non-outdated review threads, and three failing checks. No code fix or review thread resolution is claimed by this report.

This update consolidates the earlier branch reconciliation and the read-only Checkpoint 2 findings. It does not authorize merge, DEMO, or LIVE execution.

## 2. Earlier transfer-branch reconciliation (historical snapshot)

The earlier comparison recorded:
- transfer branch `codex/guardian-ledger-integrity-20261211` at `e6bd129b1ecde6ac3ef090f476841199689ac71c`
- `main` at `c667cdb5ed3ad2707a6205bb2c672c93f409c00e`
- merge base `1dad9588083f210fca868f49358aff44826e6f2f`
- branch comparison `diverged`, 36 commits ahead and 1 behind
- earlier compare response exposed 300 file entries, not a complete inventory
- the Guardian tree was present on the transfer branch while the inspected main tree contained only `PHASE6_PLAN.md` under the project directory.

Those values are historical and must not be presented as current branch comparison data without a fresh compare.

## 3. Current PR #43 facts — verified at Checkpoint 2

| Field | Verified value |
|---|---|
| PR state | OPEN |
| Draft | false |
| Merged | false |
| Mergeable state | BLOCKED |
| Base | `main` |
| Head branch | `codex/guardian-ledger-integrity-20261211` |
| Head SHA | `e37ddcb9268299bec869cc576901a18d2e9937c6` |
| Changed files | 877 |
| Commits | 38 |
| Diff | +128,252 / -57 |
| Review threads | 11 unresolved, non-outdated |
| Checks | 2 success records, 3 failure records |

### 3.1 Failing checks

- `test (3.10)`: workflow run `51641793095`, job `159667428391`, failed at `Run test suite`.
- `test (3.12)`: workflow run `51641793095`, job `159667425871`, failed at `Run test suite`.
- `drift-check`: workflow run `51641793060`, job `159626026223`, failed at `Compare doc claims vs real repo state`.

Successful check records at the inspected head:
- `test`: run `51641793090`, job `159626025986`.
- `test`: run `51637290986`, job `159611007569`.

The two successful records do not cancel the three failing records.

## 4. CI root-cause evidence and confidence

### 4.1 A4 fixture — reproduced, but full Actions logs unavailable

At the exact PR #43 snapshot, `data/sample_300k.tsv` is absent. A read-only local reproduction of the two A4 tests against that snapshot failed with:
```text
SchemaError: input file not found: data/sample_300k.tsv
tests/test_a4_pipeline.py:15
tests/test_a4_pipeline.py:22
src/xauusd_research/schema.py:109
```

**Finding:** the missing fixture is a reproduced cause for the two A4 test failures. It is not proven to be the only cause of either Python 3.10/3.12 CI job because the complete Actions logs/artifacts were not retrieved.

Required evidence to close the gap: obtain `test_output.log` from `ci-evidence-py3.10` and `ci-evidence-py3.12`, or full job logs for the exact run and SHA.

Do not delete or skip the tests. Decide explicitly whether the tests require a deterministic synthetic plumbing fixture generated in a temporary test location, or a separately approved/provenance-bearing dataset. Synthetic data must never be represented as real market evidence.

### 4.2 Drift Sentinel parser — code defect confirmed, exact run output not retrieved

In `.github/workflows/gov-drift.yml:63-69`, test-count extraction uses regex `r":\\s*(\\d+)"` against `pytest --co -q` output. This does not reliably parse pytest's normal collection summary (for example, `N tests collected`) and can yield `actual=0`.

Read-only replay of the same parser logic against the PR files found the issue-count and `vault/STATUS.md` checks consistent; test-count parsing is the evident failing branch.

**Confidence:** parser defect is confirmed by source inspection; the exact failure output from run `51641793060` was not retrieved. Replace this with a machine-readable collection count or a stable parser, and test the parser against captured pytest output. Reconcile only the authoritative current count in docs; preserve historical counts as historical records.

### 4.3 Retrieval limitation

GitHub job metadata and annotations were available, but full log/artifact retrieval failed with EOF from the Actions storage host. The drift job had no artifact. Annotations only reported process exit code 1. Do not mark the log gap closed until the exact artifacts/logs are inspected.

## 5. Review-thread register — 11 current unresolved findings

All 11 threads below were returned by the live PR review-thread query at head `e37ddcb...`; each was non-outdated and unresolved. No thread is resolved by this report.

| ID | File / location | Severity | Finding | Required fix and acceptance evidence |
|---|---|---:|---|---|
| R43-01 | `ایجنت/xauusd-guardian/scripts/research_edge.py:16-23` | P1 | CLI imports `pandas` and `sklearn` not in the locked Guardian environment; D-021 leaves the harness outside scope pending owner approval. | Keep CLI outside Guardian script surface until approved, or obtain approval, lock dependencies, and test fresh-environment import/CLI. Do not add unapproved dependencies. |
| R43-02 | `ایجنت/xauusd-guardian/src/guardian/contracts/market.py:72-76` | P2 | Content digest omits persisted `spread_points` and `real_volume`; revisions to these fields can be treated as unchanged. | Hash every persisted identity field; regression tests changing only each omitted field must update stored values and revision/replay state. |
| R43-03 | `ایجنت/xauusd-guardian/src/guardian/storage/market_store.py:131-144` | P2 | Batch duplicate timestamps are not added to the in-memory known-key set; duplicate inserts can violate the primary key and abort collection. | Deduplicate or track queued keys; test same-batch duplicates, degraded/duplicate reporting, and absence of stuck/partial runs. |
| R43-04 | `.github/workflows/guardian-ci.yml:8-11` | P2 | PR path filter omits the workflow file itself, so workflow-only changes can skip Guardian CI. | Include the workflow path; test path-filter behavior for workflow-only changes. |
| R43-05 | `ایجانت/xauusd-guardian/src/guardian/config/settings.py:155-163` | P2 | `NaN` / infinity may pass optional-number validation and suppress metadata mismatch checks. | Reject all non-finite expectations; test NaN and ±infinity and prove mismatch cannot become VERIFIED. |
| R43-06 | `ایجانت/xauusd-guardian/src/guardian/domain/risk/sizing.py:95-107` | P2 | Off-grid `max_lot` can be returned by clamp (example 0.505 with 0.01 step). | Reject off-grid cap or floor clamp; test grid invariant and risk/max bound simultaneously. |
| R43-07 | `ایجانت/xauusd-guardian/scripts/collect.py:162-164`; `market_data_service.py:54-61,134-150` | P2 | Empty parsed timeframe list from `--bars=,,,` can aggregate to OK with no collection. | Reject empty list before DB/service work; test nonzero CLI exit and no run/write side effects. |
| R43-08 | `ایجانت/xauusd-guardian/scripts/record_approval.py:28-33,47-62` | P2 | Writer selects lexically last record while validator traverses sorted chain; deferred ID can create a broken hash chain. | Enforce append-only ID order or unify ordering; test deferred ID rejection and valid chain preservation. |
| R43-09 | `ایجانت/xauusd-guardian/scripts/validate_approvals.py:69-98` | P2 | Regex validates timestamp shape but not calendar/clock validity; impossible dates can pass. | Parse timestamp with stdlib; test invalid calendar, clock, offset, and valid timestamps. |
| R43-10 | `ایجانت/xauusd-guardian/src/guardian/domain/risk/montecarlo.py:265-289` | P2 | Zero-R break-even outcomes are counted as non-win then mapped to average loss. | Model zero-R separately; deterministic tests must show zero remains zero and does not inflate loss/drawdown. |
| R43-11 | `ایجانت/xauusd-guardian/src/guardian/application/signal_service.py:213-240` | P2 | Recomputed signals are inserted/compared, but previously stored signals absent from the new result may remain readable as active. | Compare complete stored/recomputed sets and invalidate/quarantine stale rows; test revised/quarantined feed and consumer-visible state. |

**Review-thread status:** 11 OPEN / UNRESOLVED. Findings are based on the exact current review comments; code fixes and regression tests remain outstanding.

## 6. Patch sequencing and dependency gates

1. **P0 — CI evidence and reproducibility:** retrieve full logs/artifacts where possible; reproduce A4 failures; choose a clearly synthetic temporary fixture or an approved data fixture; fix Drift count parsing with a tested machine-readable approach. Preserve historical documentation counts.
2. **P1 — dependency boundary:** resolve R43-01 through explicit D-021/owner decision. No dependency installation or lockfile change without approval.
3. **P1 — persisted-data and fail-closed integrity:** R43-02, R43-03, R43-05, R43-11. Coordinate migrations and replay semantics; never silently downgrade integrity.
4. **P1 — approval chain:** R43-08 and R43-09. Writer and validator must share a deterministic order and strict timestamp semantics.
5. **P2 — workflow and CLI contract:** R43-04 and R43-07.
6. **P2 — risk math invariants:** R43-06 and R43-10.
7. After each coherent patch, run targeted regression tests; then full supported suite and workflow matrix on the exact candidate SHA. Re-fetch the review threads and only resolve threads whose fix is present and evidenced.
8. Conduct independent review of the patch diff and evidence provenance before any merge-readiness decision.

## 7. Workspace safety and unverified local state

At Checkpoint 2, the Arena workspace was reported as:
- active branch `arena/e57a7240-ketabkhane-ai-xauusd`
- HEAD `c667cdb5ed3ad2707a6205bb2c672c93f409c00e`
- staged changes: 0
- tracked modified files: 2
- untracked paths: 585

The report file itself was untracked in that local workspace and its SHA-256 remained `f77537a19f4478d55fe18227f512cca06acbe9b9fe52334beb2270915429287b` before and after the read-only checkpoint. Because the local workspace is dirty, do not switch branches, clean, reset, stash, overwrite, or transplant files without first preserving and inventorying all user work.

This report is being updated on the PR source branch only. It does not alter the Arena local workspace.

## 8. Acceptance and execution status

- PR #43 open: **VERIFIED**
- PR #43 merged: **NO**
- PR #43 mergeable: **BLOCKED**
- Three failing checks: **VERIFIED**
- A4 missing-fixture cause for two test failures: **REPRODUCED**
- Full CI logs for both Python jobs: **NOT RETRIEVED**
- Drift parser defect in workflow source: **CONFIRMED**
- Exact drift-run output: **NOT RETRIEVED**
- 11 review threads unresolved: **VERIFIED**
- Code fixes for R43-01..R43-11: **NOT IMPLEMENTED**
- Full 877-file content review: **NOT VERIFIED**
- Supported Windows/Python 3.11.8 validation: **NOT VERIFIED**
- Independent acceptance: **NOT VERIFIED**
- Reference backtest: **BLOCKED**
- DEMO execution authority: **NONE**
- LIVE execution authority: **NONE**
- Merge performed: **NO**

**Final disposition:** preserve the PR branch and all local work. The next engineering work is a controlled, isolated patch series against the exact PR head, with tests and evidence for each finding. Do not merge until CI is green, all review threads are addressed, the complete diff has been reviewed, and independent acceptance is recorded. No DEMO/LIVE or backtest authorization is implied.
