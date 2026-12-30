# MATERIALIZATION RECORD

Source: pristine candidate snapshot `409a5fcf27b1a8a85daa4afb06948aca9e4937a8` (codeload tarball sha256 `ddc23e10…`, /tmp) with two deliberate, evidenced deltas — NOT wholesale PR40 file replacement:

1. PR #40 delta: already integrated in candidate — proof: `kill_switch.py:151-155` standalone-ACTIVE/CLEAR-ambiguous guard, `test_missing_marker_after_clear_fails_closed_in_fresh_store` at test line 294, D-060 present (5 mentions) in DECISIONS_LOG. The raw PR40 patch does not apply (context already superseded); wholesale PR40 files would have regressed candidate (smaller/older). Disposition: no-op with proof.
2. DEF-EXEC-01 stub in `worker_security.py` non-Windows branch (proposed patch from previous run `20261230T200801Z/OWNER_CONFIRMED/def_exec_01_proposed.patch`), applied here per owner same-repo instruction.

Copied: 472 Guardian files into `ایجنت/xauusd-guardian/` (merge; existing mission evidence under `evidence/delivery-mission/` preserved). Excluded: typo path `ایجانت/`, `__pycache__`, `.pytest_cache`. No file >5MB in subtree. Tracked file modified by replacement: `PHASE6_PLAN.md` (candidate version). All other materialized files are untracked until committed.

Commit/push: NOT executed this turn (working-tree replacement only; publish requires explicit file-scoped instruction per mission §2.2). Changes preserved in workspace.
