# Research Validation Preparation — 2026-12-04

## Purpose

Prepare deterministic, dataset-independent validation infrastructure while the corrected local Aron M1 dataset is rebuilt. This document is a research engineering plan, not an approval of a strategy, model, cost assumption, risk setting, or trading action.

## Immutable boundaries

- Work only on `work/guardian-dataset-aromarkets-20261204`.
- Do not modify `main`, PR #26, the raw TSV, or the user's local SQLite databases.
- No MT5 connection, order/order-check call, account financial-field read, account change, or trading action.
- Do not treat 0.01 lot, ATR 1.5, or any other experimental parameter as an approved policy.
- Keep historical broker server-time/DST and DEMO commission applicability UNVERIFIED until evidenced.
- The previous timezone-shifted backtest and its commission derivatives are superseded; never use them as a baseline.

## Workstreams and acceptance gates

### A. Temporal validation primitives (dataset-independent)
- Split only chronologically; require timezone-aware, strictly increasing UTC timestamps.
- Train, validation, and test/OOS partitions must be disjoint and ordered.
- Support an explicit embargo between partitions; never shuffle time-series rows.
- Reject invalid fractions, duplicate/out-of-order timestamps, naive datetimes, and partitions too small to be meaningful.
- Unit tests must cover boundary indices, embargo, UTC offsets, invalid inputs, and deterministic output.

### B. ATR stop replay (existing experimental engine)
- Preserve separation from the accepted reference backtest.
- Audit long/short quote conventions, spread and slippage accounting, gap-through-stop fills, opposite signals, final-bar handling, and cost allocation.
- Add adversarial synthetic tests before any corrected-dataset replay.
- Do not interpret abstract R or price units as USD/account P&L.

### C. Experiment ledger and reproducibility
Every experiment record must include: immutable experiment ID, UTC creation time, source dataset SHA-256, source row counts and time range, code commit, configuration hash, strategy/model version, split boundaries, costs and provenance labels, output hashes, metrics, test status, and limitations.
Never overwrite an experiment result. Corrections create a new record linked to the superseded record.

### D. Market feature contracts
- Features must be derived only from bars available at the decision timestamp.
- Multi-timeframe aggregation must use closed bars only and document alignment.
- Regime labels and similarity features must be deterministic and versioned.
- Missing, stale, malformed, or insufficient history must fail closed; no forward-fill across unknown gaps unless explicitly pre-registered.

### E. ML evaluation contract
- No final model training/selection until corrected dataset validation and a fixed non-ML baseline pass.
- Fit preprocessing and feature selection on training data only.
- Validation may select hyperparameters; final OOS is evaluated once per pre-registered experiment.
- Compare all models against the same baseline, splits, labels, and cost assumptions.
- Report calibration, class balance, stability, net-of-cost results, and uncertainty; accuracy alone is insufficient.

## Execution order

1. Finish UTC-corrected dataset rebuild and validate source hash, all source timestamps, M1/M5 integrity, and output hashes.
2. Run the existing reference backtest on the corrected database and freeze its manifest.
3. Complete the ATR engine audit and synthetic adversarial tests; only then replay corrected data.
4. Lock chronological splits and experiment configurations before evaluating variants.
5. Run walk-forward and cost/regime sensitivity.
6. Build feature contracts and evaluate market-regime/similarity features.
7. Evaluate ML models only after steps 1–6 pass.
8. Update the authoritative project state and handoff with evidence, residual limitations, and explicit non-authorization boundaries.

## Completion rule

A workstream is complete only when code, focused tests, full CI, reproducibility evidence, and documentation agree. A green CI run does not validate local data that CI cannot access. No profitability claim or execution permission follows from research completion.


## Implemented on the research branch — 2026-12-04

The following dataset-independent components have been added. Exact-head Guardian CI passed on code candidate `1c5fdcdfcd79d0358cb1f0192ae05adc31ef07f5` (run `47402029202`, #1563; Tests and Compile PASS). The independent review checklist is `RESEARCH_DELTA_INSPECTOR_CHECKLIST.md`; Inspector execution remains pending:

- `src/guardian/domain/research_splits.py`: UTC-aware chronological train/validation/test windows, half-open indices, optional embargo, strict monotonicity and configuration checks.
- `src/guardian/domain/walk_forward.py`: deterministic expanding-window folds, fixed validation/test lengths, explicit embargo and fold cap.
- `src/guardian/domain/experiment_ledger.py`: append-only JSONL records with canonical serialization, SHA-256 chain and tamper detection. Single-writer only; a user able to rewrite the file and entire chain can rewrite history.
- `src/guardian/domain/research_features.py`: typed closed-bar feature observations; rejects forming/future bars, duplicate names, timestamp disorder and schema drift.
- `src/guardian/domain/ml_evaluation.py`: pre-registered split/cost protocol; enforces train-only preprocessing and exactly one final OOS evaluation.
- `backtest_stops.py`: validates ATR period/index inputs; synthetic tests cover prior-close gaps, zero true range, invalid periods, out-of-range index and invalid ATR multipliers.
- Walk-forward now rejects overlapping OOS test windows; a regression test proves adjacent OOS windows do not overlap.
- Feature-row validation now rejects feature-version drift as well as schema drift.
- Feature observations now identify the source timeframe and bar-opening timestamp; a source bar must have closed by the decision time. Unknown timeframes and empty/invalid feature rows fail closed.
- Added `RESEARCH_DELTA_INSPECTOR_CHECKLIST.md` to freeze the exact review scope, independence conditions, technical checks, evidence fields, and verdict format.
- Experiment records now require source row count/range, code revision, strategy version, canonical config hash, test status, and dataset hash; invalid or incomplete provenance is rejected.
- Added dependency-free binary ML evaluation metrics: confusion matrix, precision/recall/F1, balanced accuracy, Brier score, log loss, and expected calibration error. Threshold is an explicit frozen input; this does not tune or train models.
- Added a synthetic ATR long gap-through-stop regression test and refreshed the Phase 12 manifest and SHA-256 sidecar.
- `reports/RESEARCH_REFERENCE_BACKTEST.md`: historical UTC-shifted report explicitly marked superseded/invalid.
- `PROJECT_STATE.md` and `DECISIONS_LOG.md`: D-059 implementation status and outstanding verification gates recorded.

No real-data replay, final ML training, model selection, profitability conclusion, risk approval or execution permission is implied.


## Additional leakage guard — 2026-12-04

A label-horizon-aware purged splitter is now added as
`src/guardian/domain/purged_splits.py`.

- Each sample supplies the positional index of the final bar consumed by its forward label; `None` denotes an incomplete label.
- Training samples are retained only when their label end is strictly before the validation boundary.
- Validation samples are retained only when their label end is strictly before the test boundary.
- Explicit embargo gaps remain separate from label purging.
- Incomplete labels are excluded from every partition; malformed/out-of-range label indices fail closed.
- Synthetic tests cover variable horizons, boundary-crossing labels, incomplete tail labels, malformed indices, determinism and empty partitions.
- The ATR-SMA engine now also has synthetic short-side ASK-stop tests: an ASK high crossing the stop must trigger even when BID high does not; a sub-stop ASK high must not trigger.

Exact candidate: `6aca4bfcc0b391d6a44c1382f7ad78bb843e2382`. Guardian CI is running; no PASS is claimed until this exact SHA completes successfully. The earlier test-only candidate failed because its synthetic boundary fixture did not actually cross the partition boundary; the fixture was corrected and the subsequent documentation/test candidate passed. The current short-stop regression candidate remains pending.

This does not replace the existing single-holdout `scripts/research_edge.py` workflow. That script is not approved for evidence-grade model comparison: it evaluates multiple models on one holdout and does not consume the pre-registered Guardian ML protocol. It must be refactored or explicitly quarantined before any real-data ML evaluation.
