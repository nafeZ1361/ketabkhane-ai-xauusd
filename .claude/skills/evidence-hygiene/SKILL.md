---
name: evidence-hygiene
description: Use before committing, after running tests or scripts, and whenever docs/evidence/ or validation/ may have changed unintentionally.
---

# Evidence hygiene

Tracked evidence is append-only or deliberately regenerated. Test runs must not change it.

1. `git status --short docs/evidence validation` must be empty, unless the change is intended and recorded in `docs/DECISION_LOG.md`.
2. If `docs/evidence/coverage.md` changed after `scripts/quality.py`, restore it: `git checkout -- docs/evidence/coverage.md`.
3. Never write market data, CSV, or archives into the repo. `python scripts/check_repo_hygiene.py` must report `violations: 0`.
4. Never edit `docs/evidence/*_ledger.jsonl` by hand. Use `validation/ledger.py` append only from a real experiment, not a test.
5. Run `python scripts/check_encoding.py` on any edited text file (mojibake guard).
