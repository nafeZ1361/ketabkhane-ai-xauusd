# A6 — REPRODUCIBLE BACKTEST HARNESS

**NON-AUTHORITATIVE — BROKER VALIDATION PENDING (B-02 OPEN)**

Session `2026-12-09T19:35:00Z` → `2026-12-09T19:52Z` / `23:05+03:30` (Asia/Tehran).
Branch `fix/w1-timezone-validation` · HEAD `fa642b724cd3b5cc0d83e59b608dae646fde81b5`
before **and** after — unchanged. 13 tracked modified before and after.

## 1. What was built

| Artifact | Purpose | SHA-256 |
|---|---|---|
| `src/guardian/reporting/reproduction.py` | manifest builder, canonical serialisation, manifest verifier, run wrapper | `89de81a54933004e5ba3587a2b563b43e22a312dbc66bd989b53804ce7644695` (patch) |
| `tests/unit/test_repro_harness.py` | 20 tests: determinism, change detection, fail-closed, tamper, boundaries | `9e701ffa6651a66bf1e58d2ad521daae9f3f404a0b11187d05fcd2b115362154` (patch) |

The harness **does not add a second engine**. `run_reproducible` imports
`guardian.domain.backtest.run_backtest`, calls it with the caller's bars and spec, and serialises
`BacktestResult.as_dict()`. The anti-vacuity test compares the artefact payload to a fresh direct
engine run: if the harness ever stopped delegating, that equality would break.

Serialisation reuses the project's existing convention exactly —
`json.dumps(sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)` — the same
parameters as `guardian.domain.experiment_ledger._canonical`, so there is one convention, not two.

## 2. The reproducibility contract

A manifest must carry 16 fields; any missing field raises `ReproManifestError` (fail closed):

```
repository, branch, commit, engine_source_sha256, dataset_path, dataset_sha256,
dataset_rows, schema_identity, symbol, timeframe, config, time_range,
timestamp_interpretation, execution_assumptions, runtime, seed
```

`execution_assumptions` must contain all six keys:

```
broker_validation, commission_basis, swap_basis, slippage_basis, spread_basis, session_calendar
```

Two rules make the authority boundary structural rather than a comment:

1. `broker_validation` must equal `UNVERIFIED`. Passing `"VERIFIED"` raises — the harness cannot be
   used to record a broker claim that no evidence supports.
2. `authority` is the fixed string. A manifest carrying any other label fails `verify_manifest`.

`UNKNOWN` values are stored **verbatim**; nothing normalises them into something stronger.

### Example manifest (identity only, real dataset, no 3.2 M-row run)

```json
{
  "schema": "guardian.repro_manifest.v1",
  "authority": "NON-AUTHORITATIVE — BROKER VALIDATION PENDING (B-02 OPEN)",
  "inputs": {
    "repository": "nafeZ1361/ketabkhane-ai-xauusd",
    "branch": "fix/w1-timezone-validation",
    "commit": "fa642b724cd3b5cc0d83e59b608dae646fde81b5",
    "engine_source_sha256": "<sha256 of src/guardian/domain/backtest.py>",
    "dataset_path": "…/xauusd_research_utc_corrected.sqlite3",
    "dataset_sha256": "2cb882e6c264c8b41f80731bfb65224f25b499571368b72ba97ed923523f2f26",
    "dataset_rows": 3234040,
    "schema_identity": "guardian.market_bar.v1",
    "symbol": "XAUUSD.", "timeframe": "M1",
    "config": {"strategy": "none", "note": "manifest identity check only"},
    "time_range": {"first": "2017-10-02T00:00:00+00:00", "last": "2026-12-04T12:38:00+00:00"},
    "timestamp_interpretation": "UNVERIFIED - stored server clock relabelled +00:00; broker offset not established",
    "execution_assumptions": {
      "broker_validation": "UNVERIFIED", "commission_basis": "UNKNOWN",
      "swap_basis": "UNKNOWN", "slippage_basis": "CONFIGURED_CONSTANT",
      "spread_basis": "BAR_SPREAD_COLUMN", "session_calendar": "UNKNOWN"
    },
    "runtime": {"python": "3.11.8", "implementation": "CPython", "platform_system": "Windows"},
    "seed": 0
  },
  "input_sha256": "6a103dcdad2518d5d548f4f70922673b56f89cd718e994e0017acd3ef3dd2777"
}
```

`verify_manifest` on it returns `{'valid': True, 'input_sha256': '6a103dcd…'}`.

### Determinism boundary

The artefact is `{schema, authority, manifest_sha256, result}` — all deterministic. Anything that
changes between runs (`started_at_utc`) lives in `ReproRun.run_metadata`, outside every hash. No
meaningful field was deleted to force equality; the split is explicit and the tests assert that
`started_at_utc` never appears inside the artefact bytes.

## 3. Repeated-run hashes

Fixture: 170 M5 bars, one engine, one spec, one manifest.

| Run | `artifact_sha256` |
|---|---|
| 1 | `f396ebceb6b3401a3e8aa7f79d53504735b3b86997e2536bba3121c975f9fb6d` |
| 2 | `f396ebceb6b3401a3e8aa7f79d53504735b3b86997e2536bba3121c975f9fb6d` |
| 3 | `f396ebceb6b3401a3e8aa7f79d53504735b3b86997e2536bba3121c975f9fb6d` |

## 4. Tests

Command: `pytest tests/unit/test_repro_harness.py` → **20 passed**, 0 failed, 0 skipped, 0.80 s, exit 0.

| # | Requirement | Test |
|---|---|---|
| 1 | identical inputs → byte-identical artefacts | `test_identical_inputs_produce_byte_identical_artifacts` |
| 2 | repeated runs → identical hashes | `test_repeated_runs_share_hashes_but_not_run_metadata` |
| 3 | changed configuration detected | `test_changed_configuration_changes_the_artifact` |
| 4 | changed dataset identity detected | `test_changed_dataset_identity_is_detected` |
| 5 | changed engine identity detected | `test_changed_engine_identity_is_detected` |
| 6 | missing manifest field fails closed | `test_missing_manifest_field_fails_closed` (5 parametrised fields) + `test_malformed_digest_is_refused` |
| 7 | unknown broker assumptions cannot be promoted | `test_broker_validation_cannot_be_claimed`, `test_unknown_assumptions_are_preserved_verbatim`, `test_a_manifest_cannot_be_relabelled_as_authoritative` |
| 8 | ordering/serialisation deterministic | `test_serialization_is_order_independent`, `test_floats_that_are_not_finite_are_refused` |
| 9 | corrupted manifest rejected | `test_tampered_manifest_is_rejected`, `test_valid_manifest_verifies` |
| 10 | no trading authority | `test_harness_has_no_execution_surface` (AST import scan + source markers) |
| — | anti-vacuity | `test_harness_actually_executes_the_engine` (artefact payload `==` a direct `run_backtest().as_dict()`) |

Full suite with the real dataset enabled: **1261 passed**, 0 failed, 0 skipped, 98.48 s, exit 0.
(Baseline before A6 was 1241; +20 from this deliverable.)

Environment: Python **3.11.8**, pytest **9.2.0**, `-p no:cacheprovider`, `PYTHONDONTWRITEBYTECODE=1`.

## 5. Mutation evidence

| # | Mutation | Expected | Actual | Exit |
|---|---|---|---|---|
| M1 | remove the manifest hash comparison in `verify_manifest` | tamper test fails | `Failed: DID NOT RAISE ReproManifestError` | 1 |
| M2 | engine charges commission twice (`gross - commission * 2`) | artefact hash changes | `f396ebce…fb6d` → `b6384790…a1a5`; `net_pnl` `0.79` → `0.70` | run completed, hashes differ |
| M3 | drop `sort_keys=True` from canonical JSON | order-independence test fails | `assert 'fca8219f…' == '7658d62f…'` | 1 |

Every mutated file was restored afterwards and verified byte-identical (`restored_module=True`,
`restored_engine=True`). No mutation touched the research database or the raw TSV.

## 6. Dataset preservation

| Artifact | Before | After |
|---|---|---|
| Research DB | `2cb882e6c264c8b41f80731bfb65224f25b499571368b72ba97ed923523f2f26` | identical |
| Raw TSV | `7556a81043db20f90beb318ec634cd46efd18a9607da021cdee3e792d7ce34af` | identical |

## 7. Known limitations

- The harness proves **reproducibility**, nothing else. It cannot make the time axis authoritative:
  the dataset's timestamp interpretation is recorded as `UNVERIFIED` by construction.
- `slippage_basis` is a configured constant, not broker evidence; `spread_basis` is the bar's own
  column, which the dataset metadata itself flags as a different regime from the older feed.
- The engine has **no swap term** at all, so `swap_basis: UNKNOWN` is the only honest value.
- Reproducibility was demonstrated on a 170-bar fixture. A full 3.2 M-row run was deliberately not
  executed: without B-02 any PnL it produced would look authoritative and mean nothing.
- `runtime` records the interpreter, not the full dependency set; no lockfile hash is captured yet.

## 8. Status, separated

| Question | Answer |
|---|---|
| Implementation | **COMPLETE** — module + 20 tests, patch-verified |
| Test success | **PASS** — 20/20 here, 1261/1261 overall |
| Independent inspection | **NOT_RUN** |
| Formal acceptance | **none** |
| Broker validation | **NOT ESTABLISHED — B-02 OPEN** |
| Trading authorization | **NONE** |

`Reproducibility ≠ Data Provenance ≠ Broker Validation ≠ Scientific Validation ≠ Independent
Acceptance ≠ Trading Authorization.` None of those later steps follows from this deliverable.

## 9. Next actionable

A5 architecture preparation is the only unblocked workstream that does not need owner input:
define the indicator interface (`generate_signals(candles, config) -> …`) and its failing tests
against the *documented* contract, without inventing a single Pine formula — B-03 stays the hard
blocker for implementation.
