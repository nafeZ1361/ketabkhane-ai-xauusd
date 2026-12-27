---
name: doc-state-sync
description: Use when changing tests, coverage, or project status, or when a governance drift check fails. Keeps test counts and coverage in docs equal to what the tools measure.
---

# Doc state sync

Numbers in documents must come from tools, never from memory (AGENTS.md rule 8).

1. Test count: `PYTHONPATH=src python -m pytest 2>&1 | tail -1` (report the "N passed" value).
2. Coverage and gate: `PYTHONPATH=src python scripts/quality.py` (prints total coverage, tests, QUALITY_GATE). This rewrites `docs/evidence/coverage.md`; keep that change only when updating coverage evidence on purpose.
3. Replay the governance check: `PYTHONPATH=src python` with the script body from `.github/workflows/gov-drift.yml`, or push and read the job.
4. Update these files with the same numbers: `docs/CURRENT_STATE.md`, `AI_MEMORY/01_STATE.md`, `vault/STATUS.md`, `docs/AI_HANDOFF.md`. Historical entries in `docs/DECISION_LOG.md` are records: do not rewrite them; add a new decision instead.
5. Confirm: the drift replay prints "No document/repo drift detected".

Never write a coverage figure that was not measured with the gate script.
