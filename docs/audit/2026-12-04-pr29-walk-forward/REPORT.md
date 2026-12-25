# PR #29 — walk-forward OOS overlap: targeted verification

**Date:** 2026-12-04 (UTC)
**Repository:** `nafeZ1361/ketabkhane-ai-xauusd`
**PR:** #29 — “Fix overlapping walk-forward OOS windows” (OPEN, not draft, unmerged)
**Branch:** `fix/walk-forward-oos-overlap-20261204` → `work/guardian-dataset-aromarkets-20261204`
**Exact head:** `1fc50b0b6ab076b7baf03a134a8f6efdaa481540` (tree `ea96e237b85bbf4d94f0cf28e3535ca7cc6ca104`)
**Result:** all three commands executed and passed — **9 focused**, **1191 full**, **compileall clean**

---

## 1. What was checked out

The PR head was fetched into a **detached worktree** at `C:\GuardianP12\pr29-wt`; the user's working
branch, `main`, PR #26, the database and the raw TSV files were not touched.

| Item | Value |
|---|---|
| Requested head | `1fc50b0b6ab076b7baf03a134a8f6efdaa481540` |
| `origin/fix/walk-forward-oos-overlap-20261204` | `1fc50b0b6ab076b7baf03a134a8f6efdaa481540` — matches |
| `git rev-parse HEAD` in the worktree | `1fc50b0b6ab076b7baf03a134a8f6efdaa481540` |
| `git status --porcelain` | empty, before and after |
| Interpreter | CPython 3.11.8 |
| Working directory | `ایجنت/xauusd-guardian` |
| `guardian` installed in the venv? | no — pytest resolves the PR's own `src` via `pythonpath` |

## 2. Commands executed

Run with `PYTHONDONTWRITEBYTECODE=1` and `PYTHONPYCACHEPREFIX` outside the worktree, so the checkout
stayed pristine (verified: 0 `__pycache__` directories afterwards).

| # | Command | Exit | Result |
|---|---|---|---|
| 1 | `python -m pytest -o addopts= -q -p no:cacheprovider tests/unit/test_walk_forward.py` | **0** | **9 passed** in 0.40 s |
| 2 | `python -m pytest -o addopts= -q -p no:cacheprovider` | **0** | **1191 passed** in 114.08 s |
| 3 | `python -m compileall -q src scripts tests` | **0** | no output |

No failures, no errors, no skips reported by pytest, and no command was skipped or assumed.

## 3. PR scope

| File | Change |
|---|---|
| `ایجنت/xauusd-guardian/src/guardian/domain/walk_forward.py` | +7 −1 |
| `ایجنت/xauusd-guardian/tests/unit/test_walk_forward.py` | +12 −0 |

## 4. Artifacts

`docs/audit/2026-12-04-pr29-walk-forward/evidence/`

| File | Content |
|---|---|
| `walk_forward.log` | focused pytest output (202 B) |
| `walk_forward.exitcode` | `0` |
| `full-suite.log` | full pytest output (2,824 B) |
| `full-suite.exitcode` | `0` |
| `compileall.log` | empty (0 B) — compileall -q prints nothing on success |
| `compileall.exitcode` | `0` |
| `environment.txt` | repository, PR, branch, SHA, tree, worktree path, interpreter, UTC timestamp, exact commands with results |

## 5. What this does not claim

These runs verify the PR's own tests at its exact head. They are **not** an independent inspection, and
they do not by themselves accept the PR. PR #29 remains open and unmerged.

## 6. Evidence hashes

See `EVIDENCE.sha256` in the same directory.
