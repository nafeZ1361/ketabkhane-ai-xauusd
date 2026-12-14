---
name: guardian-verify
description: Run and interpret the full verification loop for ketabkhane-ai-xauusd (root research suite, nested xauusd-guardian suite, doc-drift check, encoding guard, quality gate) before claiming any change is done. Use when asked to verify, test, check CI status, or report that work is complete in this repository.
---

# Guardian verify — the single definition of "green"

Authorities (never fork or duplicate them): root `AGENTS.md` + `docs/CURRENT_STATE.md`;
nested `ایجنت/xauusd-guardian/AGENTS.md` + `PROJECT_STATE.md` + `DECISIONS_LOG.md`.

## Commands (run from the repository root)

```bash
# 1) Root research suite — expect 161 passed
python -m pytest

# 2) Nested Guardian suite — expect 379 passed
cd ایجنت/xauusd-guardian && python -m pytest && cd ../..

# 3) Doc-vs-reality drift (same check as the gov-drift CI sentinel) — exit 0, "No document/repo drift detected"
python scripts/check_doc_drift.py

# 4) Encoding guard (no mojibake) — exit 0
python scripts/check_encoding.py

# 5) Quality gate (suite + coverage >= 80%) — prints QUALITY_GATE: PASS
python scripts/quality.py
```

Windows PowerShell: quote the Persian path — `cd "ایجنت/xauusd-guardian"`.

## Rules

- If you add or remove tests, update the counts in `docs/CURRENT_STATE.md` and
  `AI_MEMORY/01_STATE.md` **in the same change** — `scripts/check_doc_drift.py` and the
  `gov-drift` workflow fail otherwise. Current counts: root **161**, nested **379**
  (nested counts live in `ایجنت/xauusd-guardian/CHANGELOG.md`).
- A red test is information: never delete, skip, or weaken a test to go green (AGENTS rule 6).
- Never edit files under any `evidence/` directory; add a new timestamped file instead.
- CI reference: `.github/workflows/ci.yml` (root), `guardian-ci.yml` (nested, Windows),
  `gov-drift.yml` (docs sentinel). All are read-only — they never commit or push.
- Report actual command output and exit codes. "Should pass" is not evidence.
