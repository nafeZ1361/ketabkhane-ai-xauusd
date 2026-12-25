# Agent Rules

0. Read `AI_MEMORY/00_START_HERE.md` first, then `docs/AI_HANDOFF.md`. `docs/PROJECT_CHARTER_V3.md` is the governing document.

1. Read `vault/STATUS.md`, `README.md`, and `docs/` before any work.
2. Never commit CSV files, market data, secrets, or any file larger than 5 MB.
3. `legacy/source/` is a quarantined, read-only archive: never execute or import
   it, never edit it in place. Create new code under `src/` instead.
4. Keep market data under `data/`; it is gitignored.
5. Update `vault/STATUS.md` when the stage or status changes.
6. Record material changes and evidence under `docs/`.
7. Bugs are fixed test-first: add a failing test that encodes the defect, then the fix.
8. Documentation numbers (test count, coverage, hashes) must be produced by the tools
   (`scripts/quality.py`, `gov-drift` replay), never typed from memory.
9. Pre-registered artifacts (`validation/prereg/*`, `docs/evidence/*ledger*.jsonl`, pinned
   hashes) are never silently rewritten. A mismatch is reported and resolved by a recorded
   decision in `docs/DECISION_LOG.md`.
10. OOS data is read only through a logged access (`access_log.jsonl`), and only after the
    pre-registered rules are frozen.
11. No profitability claim without its cost label (`NO_TRADING_COSTS`,
    `PROVISIONAL_COST_SCENARIO`, or `VERIFIED_COSTS`) and a pass through
    `.claude/skills/validating-xauusd-strategies/SKILL.md`.
12. Real or MT5 trading is out of scope until phase C (`AI_MEMORY/00_START_HERE.md`).
