# Project Status

- Stage: A-1 (MVP-1 core)
- Status: PASS (software gate), with open blockers for Phase B
- Updated: 2026-12-13
- Authoritative state: `docs/CURRENT_STATE.md`

## Delivered
- `src/xauusd_research/` - CSV schema, validation, three MA-crossover strategies,
  long-only backtester, report/manifest writers, CLI.
- `tests/` - 203 unittest tests plus a deterministic 500-candle fixture; A4 pipeline
  tests use a synthetic TSV and need no local market data.
- `scripts/quality.py` - test run + line coverage gate (threshold 80%).
- `scripts/check_doc_drift.py` - doc-claim vs reality check (run by the `gov-drift`
  CI sentinel and the opt-in `.githooks/pre-push` hook).
- `ایجنت/xauusd-guardian/` - nested Guardian project (source, tests, migrations,
  evidence, approvals) with its own `guardian-ci` workflow (present on this branch).
- `.github/skills/` - project skills for Copilot agents: `guardian-verify`,
  `guardian-fail-closed`, `research-memory`.
- `docs/` - charter, current state, open issues, decision log, evidence, agent logs.

## Evidence
- Tests: 203 passed (root), 379 passed (nested), 0 failed (2026-12-14).
- Coverage: 94.12% over the whole package scope (`docs/evidence/coverage.md`; 2448/2601 statements).
- Doc drift: `python scripts/check_doc_drift.py` → "No document/repo drift detected".
- End-to-end + clean venv: `docs/evidence/e2e.md`.

## Boundaries
- Research/backtest only. No live orders, no MT5 connection; the nested project is
  DEMO-only with execution disabled pending approval A-05.
- All results carry `NO_TRADING_COSTS` until a documented broker cost model exists.
- `legacy/source/` is a read-only archive and is never imported.
