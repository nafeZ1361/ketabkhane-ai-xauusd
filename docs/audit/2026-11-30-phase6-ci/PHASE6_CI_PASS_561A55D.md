# Phase 6 Backtest CI — verified PASS at 561a55d

**Record id:** `PHASE6-CI-46477035952`
**Date:** 2026-11-30 (UTC)
**Repository:** `nafeZ1361/ketabkhane-ai-xauusd`
**Workflow:** `Guardian Phase 6 Backtest CI` (`435974998`)
**Branch:** `work/guardian-phase6-backtest-20261130`
**Expected and tested SHA:** `561a55d0d4d776c4f5d87b29696c5987cfc1aed0`
**Result:** **PASS**

---

## 1. Was a run already triggered for this commit?

Yes. Two runs exist for this exact SHA, both created at 17:46Z by the push that introduced the fix:

| Run | Event | SHA | Result |
|---|---|---|---|
| [46477035952](https://github.com/nafeZ1361/ketabkhane-ai-xauusd/actions/runs/46477035952) | push | `561a55d0…` | **success** |
| [46477053562](https://github.com/nafeZ1361/ketabkhane-ai-xauusd/actions/runs/46477053562) | pull_request | `561a55d0…` | **success** |

Because a run already existed for the exact commit, no `workflow_dispatch` was issued: the instruction
makes dispatch conditional on the absence of a run. The inspected run below is `46477035952`.

## 2. Jobs and steps

Run `46477035952`, job `142053859367` (`Phase 6 focused and full verification`): **success**, no step
failed, no skipped step.

| # | Step | State |
|---|---|---|
| 1 | Set up job | success |
| 2 | Checkout exact revision | success |
| 3 | Set up Python 3.11.8 | success |
| 4 | Create hash-locked environment (venv, `pip install --require-hashes`, `pip check`) | success |
| 5 | Focused Phase 6 tests | success |
| 6 | Full Guardian test suite | success |
| 7 | Compile all Guardian sources | success |
| 8 | Verify exact tested revision | success |
| 9 | Upload Phase 6 CI evidence | success |

The job log contains **no** `##[error]` line.

## 3. Exact revision

| Evidence | Value |
|---|---|
| Checkout step | `HEAD is now at 561a55d Fix Phase 6 CI GitHub expression escaping` |
| Run `head_sha` | `561a55d0d4d776c4f5d87b29696c5987cfc1aed0` |
| `Verify exact tested revision` step | `Phase 6 CI tested exact commit 561a55d0d4d776c4f5d87b29696c5987cfc1aed0` |
| `phase6-exits.txt` | `tested_commit=561a55d0d4d776c4f5d87b29696c5987cfc1aed0` |

## 4. Checks

| Check | Result |
|---|---|
| `pip check` | `No broken requirements found.` |
| Focused `tests/unit/test_backtest.py` | **15 tests**, 0 failures, 0 errors, 0 skipped; exit **0** |
| Full Guardian suite | **564 tests**, 0 failures, 0 errors, 0 skipped; exit **0** |
| `compileall -q src scripts tests` | exit **0** |
| Exact-revision verification | exit **0**, commit matched |

Counts are read from the JUnit files in the artifact (`tests=15` / `tests=564`, `failures=0`,
`errors=0`, `skipped=0`) and corroborated by the progress output (15 and 564 dots).

## 5. Artifact

| Field | Value |
|---|---|
| Name | `guardian-phase6-ci-evidence` |
| Artifact id | `15405927192` |
| Size | 10,695 bytes |
| Created | 2026-11-30T17:47:45Z |
| Expired | no |
| Download | `https://api.github.com/repos/nafeZ1361/ketabkhane-ai-xauusd/actions/artifacts/15405927192/zip` |
| Contents | `phase6-exits.txt`, `phase6-focused.log`, `phase6-focused.xml`, `phase6-full.log`, `phase6-full.xml` |

`phase6-exits.txt` records `focused_exit=0`, `full_exit=0`, `compileall_exit=0` and the tested commit.

## 6. The earlier failure is fixed

The previous head `01da670…` could not run at all: `.github/workflows/guardian-phase6-ci.yml` contained
`ref: \${{ github.sha }}`, so checkout received `\01da670…` and aborted. At `561a55d` the same line reads
`ref: ${{ github.sha }}` — bytes `20 20 20 72 65 66 3a 20 24 7b 7b` (`ref: ${`), with no `5c` backslash.
File blob `1948a4c6db2dd02fb238a955a0db165c6b281815`, 3,558 bytes. The commit subject says exactly that:
"Fix Phase 6 CI GitHub expression escaping".

## 7. Governance

| Item | State |
|---|---|
| PR #19 | OPEN, **Draft**, `mergedAt: null`, head `561a55d…` |
| Source files | not modified by this inspection |
| MT5 / broker / account / order | no access |
| LIVE / DEMO execution | none |
| Destructive Git operations | none |

## 8. Evidence

`docs/audit/2026-11-30-phase6-ci/evidence/run-46477035952/`

| File | Content |
|---|---|
| `run-46477035952.log` | full job log (no errors, pip check, tested commit) |
| `run-46477035952.json` | run metadata and per-step conclusions |
| `artifacts.json` | artifact record (`15405927192`) |
| `phase6-exits.txt` | exit codes and tested commit |
| `phase6-focused.xml`, `phase6-full.xml` | JUnit counts |
| `phase6-focused.log`, `phase6-full.log` | progress output |
| `guardian-phase6-ci.yml` | workflow file bytes at the tested commit |
