# Research Delta Independent Inspector Checklist

Scope: offline research infrastructure only. Inspect the exact frozen candidate SHA supplied by the owner/runner. Do not inspect a moving branch.

## Files in scope

- `src/guardian/domain/research_splits.py`
- `src/guardian/domain/walk_forward.py`
- `src/guardian/domain/backtest_stops.py`
- `src/guardian/domain/experiment_ledger.py`
- `src/guardian/domain/research_features.py`
- `src/guardian/domain/ml_evaluation.py`
- `src/guardian/domain/ml_metrics.py`
- Corresponding `tests/unit/test_*.py` files
- `evidence/phase12/risk-manifest.json` and its SHA-256 sidecar
- `RESEARCH_VALIDATION_PREPARATION.md`, `DECISIONS_LOG.md`, and `PROJECT_STATE.md`

## Required independent checks

1. **Snapshot and independence**
   - Freeze and report the exact candidate SHA and Guardian tree hash.
   - Use a distinct, non-admin Inspector identity and a separately pinned harness.
   - Inspector must be read-only; no self-approval and no mutation of the inspected tree.
   - Record the Inspector identity, harness revision, source manifest, and before/after hashes.

2. **Temporal splits and walk-forward**
   - Confirm UTC-aware timestamps, strict monotonicity, half-open ranges, ordered/disjoint partitions, and embargo boundaries.
   - Confirm invalid fractions, naive/duplicate/out-of-order times, and too-short windows fail closed.
   - Confirm expanding training windows are deterministic and OOS test windows never overlap.

3. **ATR stop replay**
   - Confirm ATR reads only the closed prefix and includes previous-close gaps.
   - Inspect long BID and short ASK stop conventions, gap-through-stop fills, adverse slippage, spread and commission accounting, opposite signals, and end-of-data closure.
   - Confirm the experimental engine remains separate from the reference engine and reports abstract R/price units, not account-currency P/L.
   - Treat OHLC intrabar path ambiguity and absent swap/market-impact/broker-specific fills as disclosed limitations.

4. **Experiment ledger**
   - Verify canonical serialization, SHA-256 chaining, duplicate-ID rejection, tamper detection, and immutable append behaviour.
   - Verify dataset hash, source row count/time range, code revision, strategy version, config hash, split/cost provenance, output hashes, metrics, test status, and limitations are required and validated.
   - Confirm the implementation is documented as single-writer local evidence, not secure tamper-proof storage.

5. **Feature and ML contracts**
   - Confirm source timestamps are bar-opening times and each source timeframe has closed by the decision timestamp.
   - Confirm forming/future bars, unknown timeframes, duplicate features, schema drift, and feature-version drift fail closed.
   - Confirm preprocessing is TRAIN_ONLY, split/cost provenance is pre-registered, and final OOS evaluation count is exactly one.
   - Independently verify confusion-matrix, threshold metrics, Brier score, log loss, and calibration-error calculations, including zero-denominator and boundary cases.
   - Confirm thresholds are frozen from validation and never tuned on OOS.

6. **Evidence and safety**
   - Run focused tests, the full unit suite, compileall, Phase 12 manifest verification, and relevant static/security boundary tests.
   - Recompute manifest and sidecar hashes; do not rely only on a green CI badge.
   - Confirm no MT5 connection, account financial reads, order checks/orders, account changes, risk activation, or DEMO/LIVE/CONTEST authorization was introduced.
   - Do not use the local TSV/database or claim real-data validation unless the owner-provided local execution evidence is present and hash-verified.

## Verdict format

Return exactly one: `PASS`, `FAIL`, or `BLOCKED`.

Include candidate SHA, Guardian tree hash, Inspector identity, pinned harness SHA, test counts, compile result, manifest result, findings with file/line/severity, limitations, and SHA-256 of the final report. A PASS is technical evidence only; it is not owner acceptance, data validation, profitability evidence, or trading authorization.

If any source file changes after inspection, the previous verdict does not cover the new candidate. Re-freeze and inspect only the changed delta plus its affected contracts/tests.

- `src/guardian/domain/purged_splits.py`
- `tests/unit/test_purged_splits.py`

Additional purging checks:
- Confirm every non-null label end is a valid future index within the dataset.
- Confirm train label ends are strictly before Validation and Validation label ends strictly before Test.
- Confirm the same checks are applied to every expanding walk-forward fold.
- Confirm incomplete labels are excluded, explicit embargo remains independent, and empty post-purge partitions fail closed.
- Confirm variable label horizons are supported without relying on a fixed row-count approximation.
- Inspect the legacy `scripts/research_edge.py` separately: it must not be used for evidence-grade multi-model selection until it consumes the pre-registered protocol and avoids repeated final-OOS evaluation.

Implementation candidate `d2ad313f3f5fbfd86adcc6b2bbefb957ef682a91` passed Guardian CI run `47409393352` (Tests + Compile). Re-freeze the exact current candidate before independent review; this CI result does not substitute for Inspector independence.
