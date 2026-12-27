# Project Status

- Stage: A2.5 remediation / Phase 6 pre-registered only
- Status: PASS_WITH_BLOCKERS (engineering tests pass; scientific, data, Guardian and integrity-owner gates remain blocked)
- Updated: 2026-12-27
- Authoritative state: `docs/CURRENT_STATE.md`

## Delivered
- `src/xauusd_research/` - fail-closed CSV/TSV schema, finite-number validation,
  long-only batch/stream backtesting, strict JSON reports, cost-profile validation,
  causal feature fixes, and hardened local UI.
- `validation/` - non-overlapping walk-forward splits and a locked, verified
  append-only experiment ledger.
- `tests/` - 155 unittest tests plus the deterministic 500-candle fixture.
- `scripts/quality.py` - recursive package coverage gate (threshold 80%); non-empty, successful, zero-skip enforcement.
- `scripts/check_integrity.py` - read-only pin/ledger CI gate.

## Evidence
- Tests: 155 passed, 0 failed, 0 errors, 0 skipped (`python scripts/quality.py`).
- Coverage: 86.55% recursive (`docs/evidence/coverage.md`).
- Synthetic batch/stream parity and reproducibility: PASS; no real-data validation claim.
- `quick_run.py`: synthetic-only regression completed with 17 trades; zero-trade runs return `NO_TRADES`/exit 2.
- Delivery evidence: `ایجنت/xauusd-guardian/evidence/final-delivery-20261227/`.

## Boundaries
- Research/backtest only. No live orders, no MT5 connection, no demo/live activation.
- `STATISTICAL_ACCEPTANCE = BLOCKED`; `TIMEZONE_STATE = UNVERIFIED`;
  `REFERENCE_BACKTEST = BLOCKED`; `EXECUTION_AUTHORIZATION = NONE`.
- Existing historical ledgers, preregistration content and hash pins are preserved.
- `legacy/source/` is a read-only archive and is never imported.
