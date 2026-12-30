# TEST_RESULTS — same-repo replacement (Linux; not target-environment acceptance)

| Run | Exit | Result |
|---|---|---|
| cand_final (/tmp pristine candidate + DEF stub), 10 targeted files | 0 | 245 passed, 1 skipped |
| Repository working tree (materialized), same 10 files | 0 | 245 passed, 1 skipped |
| (reference) PR40-wholesale scratch, previous run | 0 | 244 passed, 1 skipped — superseded by patch-accurate materialization above |

Checks: `check_encoding.py` 0 mojibake; `check_repo_hygiene.py` tracked 146 files / 0 violations (materialized files untracked until commit). Windows/Python 3.11.8 exact-head: NOT_RUN.
