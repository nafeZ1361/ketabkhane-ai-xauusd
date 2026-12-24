# Phase 6 Backtest CI — run report

**Record id:** `PHASE6-CI-46475268092`
**Date:** 2026-11-30 (UTC)
**Repository:** `nafeZ1361/ketabkhane-ai-xauusd`
**Workflow:** `Guardian Phase 6 Backtest CI` (`435974998`)
**Branch:** `work/guardian-phase6-backtest-20261130`
**Requested SHA:** `01da670dd72cbb07a2ddcaec73be64c464ae0318`
**Run:** [46475268092](https://github.com/nafeZ1361/ketabkhane-ai-xauusd/actions/runs/46475268092)
**Job:** `142047621131` — `Phase 6 focused and full verification`
**Result:** **FAIL** — before any test executed

---

## 1. What happened

The run was triggered with `workflow_dispatch` on the branch above. GitHub accepted the dispatch and created
run `46475268092` with `head_sha = 01da670…`. The single job failed at step 2, `Checkout exact revision`,
after 7 seconds. Every verification step after it was skipped.

```
##[error]A branch or tag with the name '\01da670dd72cbb07a2ddcaec73be64c464ae0318' could not be found
```

Note the leading backslash: the value passed to `actions/checkout` was not the SHA, but a backslash
followed by the SHA.

## 2. Root cause (byte-verified)

`.github/workflows/guardian-phase6-ci.yml` line 38:

```
          ref: \${{ github.sha }}
```

The byte sequence around the expression is `72 65 66 3a 20 5c 24` — `r e f : (space) \ $`. The backslash is a
**literal character in the file**, not an escape consumed by YAML in a plain scalar. GitHub substitutes the
expression, yielding `\01da670dd72cbb07a2ddcaec73be64c464ae0318`, which is not a branch, tag or SHA, so
checkout refuses it.

The same escaping appears on line 23 in the concurrency group (`guardian-phase6-ci-\${{ github.ref }}`). It is
cosmetic there, because a concurrency group is an arbitrary string, but it shows the same edit error.

File identity at the branch head: blob `a97a3e553d0c26b73895a22f04fa3fdc43a678b4`, 3,561 bytes.

## 3. Impact on the requested checks

| Step | State |
|---|---|
| Set up job | success |
| **Checkout exact revision** | **failure** |
| Set up Python 3.11.8 | skipped |
| Create hash-locked environment (venv, `pip install --require-hashes`, `pip check`) | skipped |
| Focused Phase 6 tests (`tests/unit/test_backtest.py`) | skipped |
| Full Guardian test suite | skipped |
| Compile all Guardian sources | skipped |
| Verify exact tested revision | skipped |
| Upload Phase 6 CI evidence | ran, `if: always()`, found no files |

Consequences:

- **Tested commit: none.** No tree was checked out, so no code was tested. `01da670…` was the dispatched
  revision, not a verified tested revision.
- **Test counts: none.** Focused, full suite and `compileall` never ran; `pip check` never ran.
- **Exit codes: none for tests.** The only exit status is the job's failure at checkout.
- **Artifacts: zero.** `artifacts` API returns `total_count = 0`; the upload step logged
  "No files were found with the provided path".

## 4. Reproducibility

The same commit already had two earlier runs on the same branch, both failing at the same step:

| Run | Event | Result | Failing step |
|---|---|---|---|
| `46474045653` | push | failure | Checkout exact revision |
| `46474054406` | pull_request | failure | Checkout exact revision |
| `46475268092` | workflow_dispatch | failure | Checkout exact revision |

The defect is deterministic and independent of how the run is started.

## 5. Required fix (not applied)

Remove the stray backslash so the step reads `ref: ${{ github.sha }}`; optionally do the same on line 23.
This is a one-character change in the workflow file, and it is **not** applied here: the task forbids
modifying source files.

After the fix, the workflow should be re-dispatched and the resulting run re-verified, because no run so far
has executed a single test.

## 6. Governance state

| Item | State |
|---|---|
| PR #19 | OPEN, **Draft**, `mergedAt: null`, head `01da670…` |
| Branch | unchanged at `01da670…` |
| Source files | not modified |
| Approvals / secrets | not touched |
| MT5 / broker / account / order access | none |
| LIVE or DEMO execution | none |
| Destructive Git operations | none |

## 7. Evidence

`docs/audit/2026-11-30-phase6-ci/evidence/`

| File | Content |
|---|---|
| `run-46475268092.log` | full job log, including the exact error line |
| `run-46475268092.json` | run metadata and per-step conclusions |
| `artifacts-46475268092.json` | `total_count = 0` |
| `guardian-phase6-ci.yml` | workflow file bytes as served at the branch head |
