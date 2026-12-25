---
name: error-regression
description: Use before changing code that has had defects, and when a bug is reported. Reads the error ledger to avoid repeating known mistakes, then records the new defect with its regression test.
---

# Error regression

1. Before editing a file, search the ledger: `grep -n "<file or keyword>" docs/errors.jsonl`. Read any matching record's `root_cause` and `regression_test`. Do not reintroduce a known cause.
2. Validate the ledger: `python scripts/check_error_ledger.py`.
3. After fixing, append a FIXED record with a real regression test path (the validator rejects missing files). Use `--append` (see the `test-engineer` agent for the exact command).
4. A defect that cannot be fixed yet is recorded as OPEN with `open_reason`, not left out.
5. Patterns that repeat (three or more records with the same root_cause) become a rule in AGENTS.md, decided by a human.
