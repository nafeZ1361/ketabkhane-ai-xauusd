---
name: research-memory
description: How to record decisions, lessons from failures, state changes, and issues in this repository's second brain (AI_MEMORY/, docs/DECISION_LOG.md, docs/agent-log/, docs/OPEN_ISSUES.md, nested DECISIONS_LOG.md) without creating competing status documents. Use when logging a decision, an error/lesson, a state change, or an issue, or when asked "where does this go?".
---

# Research memory — where facts live (never create a new status file)

This repo already has a second brain. The cardinal sin is **forking state**: two docs that
disagree (the `gov-drift` sentinel exists precisely because that happened). Write to the map
below; reference, never duplicate.

## The map

| What you recorded | Where it goes |
|---|---|
| Decision (root project) | `docs/DECISION_LOG.md` — dated entry, rationale, reversal condition |
| Decision (nested Guardian) | `ایجنت/xauusd-guardian/DECISIONS_LOG.md` — append-only, D-xxx ids |
| Current state / phase / counts | `docs/CURRENT_STATE.md` + `AI_MEMORY/01_STATE.md` (both, counts must match `pytest --co`) |
| Issue with an id and closure condition | `docs/OPEN_ISSUES.md` — status vocabulary: `OPEN / RESOLVED / BLOCKED / DEFERRED / IN PROGRESS` |
| Agent session work log | `docs/agent-log/YYYY-MM-DD-<topic>.md` |
| Material change + evidence pointer | appended section in `docs/CURRENT_STATE.md` |
| Stage/status change | also update `vault/STATUS.md` (root AGENTS rule 5) |
| Nested project phase acceptance | `PROJECT_STATE.md` table + `DECISIONS_LOG.md` entry |
| Approval of anything | only via `scripts/record_approval.py` (hash-chained) |
| Raw run evidence | a **new** timestamped file under `evidence/` — never edit existing ones |

## Error-learning loop (Reflexion-style, wired to this repo's gates)

1. **Capture:** red test / red CI / failed gate is the signal — do not re-run hoping it fades.
2. **Root-cause:** find the defect; if a doc claim was wrong, the fix is the doc, not the gate.
3. **Fix + regression test:** every behavior fix ships with a test that fails before, passes after.
4. **Record:** `CHANGELOG.md` (nested) or `docs/CURRENT_STATE.md` update (root) — one paragraph,
   file paths, why it mattered.
5. **Re-run** the `guardian-verify` loop; report actual output, not intent.

## Recall budget

Read at session start: root `AI_MEMORY/00_START_HERE.md` → `docs/CURRENT_STATE.md`; nested
`PROJECT_STATE.md` + latest `DECISIONS_LOG.md`. Everything else on demand (`rg` beats
bulk-reading `src/`). If two authorities disagree, stop and ask — do not pick one silently.
