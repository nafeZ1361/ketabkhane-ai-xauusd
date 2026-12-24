# Project Status

- Stage: A-1 (MVP-1 core)
- Status: PASS (software gate), with open blockers for Phase B
- Updated: 2026-12-10
- Authoritative state: `docs/CURRENT_STATE.md`
- Latest work: `docs/evidence/2026-12-07-dataset-and-backtest.md`, `docs/OPTIMIZATION_2026-12-07.md`

## Delivered
- `src/xauusd_research/` - CSV schema, validation, five MA-crossover strategies,
  long-only backtester, report/manifest writers, CLI.
- `tests/` - 129 unittest tests plus a deterministic 500-candle fixture.
- `scripts/quality.py` - test run + line coverage gate (threshold 80%).
- `docs/` - charter, current state, open issues, decision log, evidence.

## Added 2026-12-07
- Bar-resolution guard (`MIXED_RESOLUTION`, fatal) in `src/xauusd_research/validation.py`;
  per-year dominant interval reported by `scripts/audit_dataset.py`.
- `--start` / `--end` UTC date slicing in the CLI; `date_range` and `resolution`
  recorded in `summary.json`.
- `scripts/quality.py` no longer crashes on `dis.findlinestarts` lines without a number.
- `scripts/make_fixture.py --rows/--seed/--out` regenerates the gitignored
  `data/sample_300k.tsv` so the A4 tests actually execute.
- Restored the deficiency registry at `ایجنت/xauusd-guardian/کمبود-در-پروژه.md`
  (byte-identical to the `artifacts/wt-p05/` snapshot copy).

## Evidence
- Tests: 129 passed, 0 failed, 0 errors (`python scripts/quality.py` -> PASS).
- Coverage: 94.95% (`docs/evidence/coverage.md`).
- Dataset audit: `artifacts/bt-20261207/data-audit.{md,json}` for
  `XAUUSD._M1_200803110200_202412312358.csv` (155 MB, sha256 `ad67e383…15b5`).
- Backtests (exploratory, NOT a validation): M1 era 2017-10-10..2024-12-31,
  `ma_100_400`+trend500, 3,110 trades, net -549.11 USD with provisional costs,
  +621.13 USD without costs, PF 0.933 / 1.083.

## Open
- The supplied "M1" file mixes three resolutions (D1 until 2017-08-08, H1 until
  2017-10-09, M1 after). The whole file is now rejected; always pass a date range.
- G-01/G-02 (independent inspection, merge to main), G-04 (DST provenance),
  G-05/G-06 (pre-registered grid, frozen OOS) remain open - see
  `docs/OPTIMIZATION_2026-12-07.md`.

## DEMO readiness (Guardian)
- Checklist written; **nothing in it was executed**:
  `ایجنت/xauusd-guardian/reports/DEMO_READINESS_CHECKLIST_20261210.md`.
- Status: BLOCK. The five live checks (connection, symbol map, server-time probe, data
  freshness, spread) each need an attach to the DEMO terminal; no MT5 connection was made and
  no order path was opened.
- Not satisfiable today: `A-05` (DEMO execution) absent, no `wheelhouse/` in the tree, no dated
  broker timezone/DST evidence (`G4`), `[risk].max_spread_points` parsed but never enforced, no
  approved risk value.
- Guardian gates unchanged: `Gates ACCEPTED: 0 / 10`.

## Boundaries
- Research/backtest only. No live orders, no MT5 connection.
- All cost-aware results carry `PROVISIONAL_COST_SCENARIO` until a documented broker cost model exists.
- `legacy/source/` is a read-only archive and is never imported.
