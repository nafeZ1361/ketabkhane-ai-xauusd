# XAUUSD Guardian — Python 3.11 Full Test & F01–F06 Remediation Report

Report date: 2026-12-16 (Asia/Tehran, UTC+03:30)
Verdict: **PASS_PYTHON311_FULL_SUITE**

This report covers a software-engineering validation mission only. It does not
establish scientific validity, trading profitability, broker compatibility,
historical data correctness, independent review, or DEMO/REAL trading
authorization. No MetaTrader 5 connection, account access, or order execution
was performed. See the mission file for the complete boundary.

Mission archive: [`AUTOCLAW_PYTHON311_TEST_MISSION.md`](AUTOCLAW_PYTHON311_TEST_MISSION.md)
(committed in `bb7610db26a943edf9583708913650dc3d47fc5f`; SHA-256
`c96ea43786d1ac0f8f9da3f48962ea05af1328a59d7fde97cc27b3e5c69657eb`,
byte-identical to the mission prompt supplied by the owner).

---

## 1. Execution identity

| Item | Value |
|---|---|
| Repository URL | https://github.com/nafeZ1361/ketabkhane-ai-xauusd |
| Target branch | `fix/guardian-f01-f06-remediation-20261215` |
| Tested HEAD SHA | `1d30de0abc04555e2804642b60497ae181f01839` |
| Base branch | `work/guardian-indicator-port-phase11-accepted-20261210` |
| Base branch SHA (= merge-base) | `6ff17b4c351b43f07eac8d95218d14c2e9b19092` |
| Remote branch SHA at report time | `cc9badb297ca8ae6baf34377473a51d8d8c6bcd1` (branch push follows the evidence commit) |
| Working tree at final run | tracked Guardian tree clean at `1d30de0`; only untracked evidence logs/manifest output |
| Guardian project directory | `ایجنت/xauusd-guardian/` |
| Operating system | Microsoft Windows 10 Pro, version 10.0.19045 (win32) |
| Python executable | `<worktree>\ایجنت\xauusd-guardian\.venv\Scripts\python.exe` (worktree: `C:\Users\icFixer.ir\Desktop\پروژه ایجنت\.work\wt-f01f06`) |
| Python version | Python 3.11.8 (isolated `.venv`; only 3.11.x used) |
| pip version | pip 24.0 (from the same `.venv`) |
| Test date/time | 2026-12-15 21:15–22:07 local (baseline, previous session of this mission) and 2026-12-16 22:37–23:15 local (final gates, this session) |

## 2. Mission archive

| Item | Value |
|---|---|
| Path | `ایجنت/xauusd-guardian/docs/validation/AUTOCLAW_PYTHON311_TEST_MISSION.md` |
| Created | 2026-12-15; committed in `bb7610db26a943edf9583708913650dc3d47fc5f` |
| SHA-256 | `c96ea43786d1ac0f8f9da3f48962ea05af1328a59d7fde97cc27b3e5c69657eb` (19,662 bytes) |
| Integrity | Byte-identical to the owner-supplied mission prompt (`pasted_text_...txt`, same SHA-256) |
| Target/base branches recorded in document | `fix/guardian-f01-f06-remediation-20261215` / `work/guardian-indicator-port-phase11-accepted-20261210` |

## 3. Environment and dependencies

- Isolated venv built with Python 3.11.8; dependencies installed from the pinned
  `requirements.lock` (MetaTrader5 5.0.6231, numpy 2.4.6, pytest 9.2.0,
  pluggy 1.7.0, iniconfig 2.3.1, packaging 25.0, colorama 0.4.6, Pygments 2.21.0).
- `python -m pip check` → `No broken requirements found.` (exit 0).
- Installed inventory captured with `importlib.metadata` in
  `logs/final_installed_packages.log` (matches `requirements.lock`).
  Note: `python -m pip freeze` produced no output under the
  non-interactive redirected console in this environment, so the inventory was
  captured through `importlib.metadata` instead; the empty freeze log was not
  retained.
- No package was installed globally; no MT5 import/connection was used by any
  command in this mission.

## 4. Baseline (before source changes)

Recorded by the previous session of this mission in commit
`bb7610db26a943edf9583708913650dc3d47fc5f`; raw logs are preserved unchanged in
`logs/`.

| Command (cwd: Guardian dir) | Raw log | Result |
|---|---|---|
| `python -m pytest -q -x --durations=20` | `logs/baseline_pytest_qx.log` | Stopped at first failure: `tests/unit/test_firewall_risk.py::test_non_step_aligned_broker_cap_is_denied`. Exit code was not stored in the retained log. |
| `python -m pytest -q --durations=20` | `logs/baseline_pytest_full.log` | **1188 total: 1138 passed, 43 failed, 7 errors, 0 skipped.** Exit code was not stored; failures/errors are present in the short summary. |
| `python -m compileall -q src scripts tests` | `logs/baseline_compileall.log` | Empty log (0 bytes); `compileall -q` prints nothing on success. Exit code was not recorded by the earlier session. |

Counting note: `pyproject.toml` sets `addopts = "-q --strict-markers"`, so the
mission command `python -m pytest -q --durations=20` executes as `-qq`, which
suppresses pytest's final "N passed" line. Counts above were derived by counting
the progress characters (`.` passed, `F` failed, `E` error, `s` skipped) in the
raw progress lines of the unchanged log (1188 characters = 1138 `.` + 43 `F` + 7 `E`).

### 4.1 Baseline failure breakdown and root causes

| Failing area | Count | Root cause | Resolution |
|---|---:|---|---|
| `tests/unit/test_firewall_risk.py::test_non_step_aligned_broker_cap_is_denied` | 1 | After `f821a74` the `RiskSpec` constructor rejects an off-step `max_lot`; the old test built such a spec directly, so `validate()` was never reached. | `297db4b`: test emulates a hostile low-level mutation (`object.__setattr__`); the firewall now also rejects an off-step cap on the raw fields before reconstruction (reason `INVALID_RISK_SPEC`). |
| `tests/unit/test_firewall_risk.py::test_decimal_context_failure_fails_closed` | 1 | `RiskSpec` step-alignment `%` ran in the caller's constrained Decimal context (prec=2, Inexact trap) and raised while constructing the fixture spec. | `297db4b`: `_is_multiple_of` runs the remainder in a local context wide enough to stay exact; the firewall still fails closed (`RISK_REVALIDATION_FAILED`) for genuine arithmetic failures inside its guarded block. |
| `tests/unit/test_risk_sizing.py::test_inconsistent_spec_refused[overrides10]` | 1 | The old case `{"max_lot": Decimal("0.15")}` with the default `lot_step=0.01` is actually an exact multiple (15 steps) once the F03 check works; it was replaced by the mission's invalid pair (`lot_step=0.10`, `max_lot=0.15`) plus `max_lot=0.155`. | `297db4b`: test corrected to the true invalid configurations and a context-independence regression test added. |
| `tests/unit/test_migration_reversal.py` | 38 | F01 fix `a62703d` added `migrations/0004_signal_lifecycle.sql`; the S6 reversal suite targets the 0001–0003 schema and read the live migrations directory. | `169092a`: module-scoped fixture pins these tests to a temporary copy of the 0001–0003 tree (forward files + `rollback/0003_signals.down.sql`). No reversal logic changed. |
| `tests/unit/test_storage.py` | 2 | Expected 3 applied migrations / 3 migration files; the tree now has the additive 4th migration. | `169092a`: expectations updated to `[1, 2, 3, 4]` and the 4-file discovery list. |
| `tests/unit/test_market_store.py` (7 fixture errors) | 7 | Fixture asserted `applied == [1, 2, 3]`; now `[1, 2, 3, 4]`. | `169092a`: fixture expectation updated. |

No test was deleted, skipped, or weakened to obtain green; the one test removed
by an earlier remediation commit (`test_logger_does_not_propagate_to_root`,
removed in `fc87e92`) was restored in `1d30de0`.

## 5. Final Python 3.11 acceptance results (tested HEAD `1d30de0`)

All commands below ran in the isolated `.venv` (Python 3.11.8) with the tracked
Guardian tree clean at `1d30de0abc04555e2804642b60497ae181f01839`.

| Command | CWD | Exit | Result | Raw log |
|---|---|---:|---|---|
| `python --version` | Guardian | 0 | `Python 3.11.8` | `logs/final_python_version.log` |
| `python -m pip --version` | Guardian | 0 | `pip 24.0 ... (python 3.11)` | `logs/final_pip_version.log` |
| `python -m pip check` | Guardian | 0 | `No broken requirements found.` | `logs/final_pip_check.log` |
| `python -m pytest -q --durations=20` | Guardian | 0 | **1244 total: 1244 passed, 0 failed, 0 errors, 0 skipped; 182.3 s** | `logs/final_pytest_full.log` |
| `python -m compileall -q src scripts tests` | Guardian | 0 | no output (empty log) | `logs/final_compileall.log` |
| `python scripts/check_encoding.py` | repo root | 0 | `files with mojibake: 0` | `logs/final_check_encoding.log` |
| `python scripts/quality.py` | repo root | 0 | `QUALITY_GATE: PASS` — 120 root-research tests, 0 failures, 0 errors, **95.77% coverage vs 80% threshold** | `logs/final_root_quality_gate.log` / `.err.log` |
| `python scripts/check_repo_hygiene.py` | repo root | 0 | `tracked files: 734 violations: 0` | `logs/final_check_repo_hygiene.log` |
| `python scripts/build_release_manifest.py` (run 1) | Guardian | 0 | manifest sha256 `7e2efc709b9169a31489c617e6e0763a8a060348ad4db2f3ca3116e661e055fb`, bytes=87236 | `logs/final_release_manifest_run1.log` |
| `python scripts/build_release_manifest.py` (run 2) | Guardian | 0 | identical sha256 (`7e2efc70…55fb`) | `logs/final_release_manifest_run2.log` |
| `python scripts/build_release_manifest.py --check` | Guardian | 0 | `PASS: manifest reproducible (7e2efc70…55fb)` | `logs/final_release_manifest_check.log` |

Notes:

- Final pytest counts were derived the same way as the baseline: the raw log's
  progress characters are 1244 `.` (0 `F`, 0 `E`, 0 `s`) because `-q` in
  `addopts` plus `-q` on the command line is `-qq` and omits the summary line.
- **Guardian coverage**: NOT APPLICABLE — the Guardian project has no coverage
  plugin in `requirements.lock` and no documented mandatory coverage threshold.
  The documented quality gate of the repository root research project
  (`scripts/quality.py`, threshold 80%) PASSED at 95.77% on its own 120 tests.
- Running the root `scripts/quality.py` regenerated/append-wrote
  `docs/evidence/coverage.md` and `docs/evidence/a4_ledger.jsonl` (root research
  evidence, outside Guardian). Both files were restored to HEAD with
  `git restore --worktree --source=HEAD -- docs/evidence/coverage.md docs/evidence/a4_ledger.jsonl`;
  they are **not** part of this branch's changes.
- The release manifest was built at tested HEAD `1d30de0` before the evidence
  documents were committed; its output `.work/guardian-completion/release-manifest.json`
  remains untracked per the Guardian RUNBOOK. It covers tracked files at
  `1d30de0`; committing the docs-only evidence files changes the manifest for
  the later HEAD.

### 5.1 Per-defect regression test files (final state)

| File | Tests in file | Result |
|---|---:|---|
| `tests/unit/test_signal_service.py` (F01) | 21 | 21 passed |
| `tests/unit/test_signal_migration.py` (F01) | 7 | 7 passed |
| `tests/unit/test_duplicate_candles.py` (F02, new module) | 7 | 7 passed |
| `tests/unit/test_risk_sizing.py` (F03) | 32 | 32 passed |
| `tests/unit/test_firewall_risk.py` (F03) | 35 | 35 passed |
| `tests/unit/test_logging_redaction.py` (F04) | 27 | 27 passed |
| `tests/unit/test_candle_content_hash.py` (F05, new module) | 23 | 23 passed |
| `tests/unit/test_strategy_spec_execution.py` (F06, new module) | 13 | 13 passed |

Test-file totals are from focused reruns of each file; the full-suite run above
covers all of them.

## 6. Defect status (F01–F06)

| Defect | Reproduced | Fixed | Regression test | Final status |
|---|---|---|---|---|
| F01 Stale signal lifecycle | Yes — stale ACTIVE signal persisted after successful recomputation omitted it; tested by `test_recomputation_retracts_signals_that_are_no_longer_emitted` / `test_reappearing_signal_is_reactivated_without_duplicate_history` | Yes — `a62703d` (migration `0004_signal_lifecycle.sql`, `signal_service.py`), test commits `b425333`, `b2dc87c`, `cc9badb` | `tests/unit/test_signal_service.py`, `tests/unit/test_signal_migration.py` | **PASS** (tests pass at `1d30de0`) |
| F02 Duplicate candle handling | Yes — DEGRADED batch with duplicate timestamps reached `upsert_bars` and raised sqlite `IntegrityError`; new tests reproduce | Yes — `b78fd70` (`market_data_service.py`, `market_store.py`) | `tests/unit/test_duplicate_candles.py` (new) | **PASS** |
| F03 Risk sizing / lot-step integrity | Yes — `max_lot` could be off the volume step; Decimal-context step check failed under constrained context | Yes — `f821a74`, `297db4b` (`sizing.py`, `firewall/risk.py`) | `tests/unit/test_risk_sizing.py`, `tests/unit/test_firewall_risk.py` | **PASS** |
| F04 Secret & account-identifier redaction | Yes — quoted/unquoted multi-word passwords, investor passwords, and bare eight-digit identifiers leaked | Yes — `6aecdf9`, `766323e`, `5c66a07`, `1d30de0` (`logging_setup.py`) | `tests/unit/test_logging_redaction.py` | **PASS** |
| F05 Candle content hash completeness | Yes — `content_sha256` ignored spread, real volume, timestamp, symbol, timeframe; missing values were not rejected | Yes — `e9539d4` (`contracts/market.py`) | `tests/unit/test_candle_content_hash.py` (new) | **PASS** |
| F06 StrategySpec execution integrity | Yes — `evaluate()` always used fixed EMA 20/50 regardless of `StrategySpec` | Yes — `06203fb` (`ema_cross.py`, `signal_service.py`) | `tests/unit/test_strategy_spec_execution.py` (new) | **PASS** |

### 6.1 Defect notes

**F01 — Stale signal lifecycle.**
`SignalService.run()` now reconciles the whole evaluated window inside its
single transaction: ACTIVE rows in the window are marked `RETRACTED` with
`retracted_utc`, then every emitted signal is inserted or re-activated in the
immutable `signal_states` sidecar; historical `signals` rows are untouched.
On any exception (including a conflicting stored signal) the transaction rolls
back to the prior state. `migrations/0004_signal_lifecycle.sql` is additive:
it creates `signal_states`, seeds existing legacy signals as `ACTIVE`, and the
migration runner's history makes a second execution a no-op
(`test_migrations_apply_once`). Legacy DB migration, repeated recomputation,
reappearing signals, and conflict rollback are covered by tests.

**F02 — Duplicate candle handling.**
`MarketDataService._collect_one` now builds the persistence list in one pass:
first occurrence per timestamp wins (duplicate timestamps never reach the
primary key) and bars failing `check_bar` are excluded; the run row still
records the DEGRADED reasons from `validate_bars`. `MarketStore.upsert_bars`
wraps its writes/commit in `try/except` with `rollback()`, and a
`sqlite3.IntegrityError` in the service marks the run FAILED
(`persistence_integrity_error`) with no partial rows. Regression tests cover
within-batch duplicates, conflicting duplicate (first valid bar kept), mixed
invalid bars, repeated submission, direct store duplicate rollback, injected
integrity error, and empty batch.

**F03 — Risk sizing and lot-step integrity.**
`RiskSpec` still rejects non-multiple `min_lot` / `max_lot` (including the
mission's `lot_step=0.10`, `max_lot=0.15` pair), using
`_is_multiple_of()` which computes the remainder in a local Decimal context
wide enough to stay exact and independent of the caller's context. The
firewall checks the raw field alignment before reconstructing the spec so a
low-level mutated off-step cap is denied as `INVALID_RISK_SPEC`, and it still
denies under hostile Decimal contexts (`RISK_REVALIDATION_FAILED`).

**F04 — Secret and account-identifier redaction.**
`REDACTION_PATTERNS` now masks: labeled login/account/acct identifiers and
quoted credential values; unquoted password/token/secret values to the next
field delimiter (so multi-word passwords with spaces are masked, not just the
first word); `Bearer` tokens and Authorization headers; investor passwords
(including unquoted multi-word and mixed-case forms); and bare 8+ digit
identifiers. Covered by tests for single-word, quoted, single-quoted,
unquoted multi-word, capitalization, spacing, investor-password, account /
login / acct identifiers, bare eight-digit identifiers, nested dictionaries,
structured logging (`run_id`), diagnostic messages, and serialized exception
output; test fixtures contain only synthetic values. Deterministic regex
ordering preserved.

**F05 — Candle content hash completeness.**
`MarketBar.content_sha256` hashes a deterministic JSON payload tagged `"v2"`
containing symbol, timeframe value, UTC-normalized ISO instant, OHLC, tick
volume, spread points, and real volume. Every meaningful field is individually
tested to change the hash; equal content (including equivalent numbers such as
`3` vs `3.0`, and the same instant in another timezone offset) hashes
identically. Missing or invalid fields (`None`, bool, non-finite floats, wrong
numeric type for integer fields) raise `ValueError` naming the field instead
of silently hashing.

**F06 — StrategySpec execution integrity.**
`ema_cross.periods_from_spec()` validates the supplied `StrategySpec`
(missing params, non-integral, non-positive, `fast >= slow`) and
`evaluate(..., spec=SPEC)` computes EMAs with the spec's periods; the default
`SPEC` (20/50) behavior is unchanged. `SignalService` validates its spec at
construction, passes it to `evaluate`, and includes sorted params in the run
identity. Tests compare materially different parameter sets (20/50 vs 10/30 vs
5/100) on both the evaluator and the service persistence path, warm-up follows
the supplied slow period, invalid params fail closed, and unsupported param
keys are rejected by `StrategySpec`.

## 7. Changed files and commits

Commit range on the target branch since base
`6ff17b4c351b43f07eac8d95218d14c2e9b19092`: 17 commits ending at tested HEAD
`1d30de0`. All paths below are under `ایجنت/xauusd-guardian/` except where noted.

### 7.1 Previous commits of this mission (same branch)

| Commit | Purpose | Files |
|---|---|---|
| `6aecdf99c9b4c4a4a6dfd73fdb60496266a3444a` | fix(guardian): redact quoted secrets and short account identifiers | `src/guardian/observability/logging_setup.py` |
| `766323e4f96ff6c08a8cef14886dbfeb6982fd06` | fix(guardian): harden credential and account redaction | `src/guardian/observability/logging_setup.py` |
| `fc87e92ffa028df62b4f3c2252949bf31aaae93d` | test(guardian): cover quoted secrets and short account identifiers | `tests/unit/test_logging_redaction.py` |
| `5c66a0771f2c972de033926c798d0ce0a04c4676` | fix(guardian): correct redaction regex quoting and preserve compileability | `src/guardian/observability/logging_setup.py` |
| `f821a74765238e66e4d6df1742c2dab1a40a5c38` | fix(guardian): require max lot to align with broker volume step | `src/guardian/domain/risk/sizing.py` |
| `6444bd31ab43b9f4acd265fb209570bc2720ef46` | test(guardian): reject max lot outside broker volume step | `tests/unit/test_risk_sizing.py` |
| `a62703d2057e434799209de7d9171e7c8b26585f` | fix(signals): retract stale outputs on successful recomputation | `migrations/0004_signal_lifecycle.sql` (new), `src/guardian/application/signal_service.py`, `tests/unit/test_signal_migration.py`, `tests/unit/test_signal_service.py` |
| `b42533309c2994cc530f5b36997b1660d0941afb` | test(signals): expect additive lifecycle migration | `tests/unit/test_signal_migration.py` |
| `b2dc87c4131317a4f43358afc6d787188cba8ed1` | test(signals): verify conflict rollback preserves active state | `tests/unit/test_signal_service.py` |
| `cc9badb297ca8ae6baf34377473a51d8d8c6bcd1` | test(signals): cover migration of legacy signal rows | `tests/unit/test_signal_migration.py` |
| `bb7610db26a943edf9583708913650dc3d47fc5f` | docs(validation): archive Python 3.11 mission and baseline logs | `docs/validation/AUTOCLAW_PYTHON311_TEST_MISSION.md` (new), `docs/validation/logs/baseline_pytest_qx.log` (+err), `docs/validation/logs/baseline_pytest_full.log` (+err) |

### 7.2 Commits added in this session

| Commit | Purpose | Files (under `ایجنت/xauusd-guardian/`) |
|---|---|---|
| `297db4b21e0cc500fabbc5550da0aad0e415f2c6` | fix(risk): enforce lot-step alignment independent of decimal context (F03 follow-up) | `src/guardian/domain/risk/sizing.py`, `src/guardian/firewall/risk.py`, `tests/unit/test_risk_sizing.py`, `tests/unit/test_firewall_risk.py` |
| `169092a64d9fc159c01e70745d113686bbba6739` | test(storage): align migration fixtures with additive 0004 migration (F01 follow-up) | `tests/unit/test_storage.py`, `tests/unit/test_market_store.py`, `tests/unit/test_migration_reversal.py` |
| `e9539d4fba551e40389230f4075e6e52e92e742d` | fix(market): cover every candle field in content hash (F05) | `src/guardian/contracts/market.py`, `tests/unit/test_candle_content_hash.py` (new) |
| `b78fd70145bf2264d0f631c81b3f6139d4566f96` | fix(market-data): reject duplicate and invalid candles before persistence (F02) | `src/guardian/application/market_data_service.py`, `src/guardian/storage/market_store.py`, `tests/unit/test_duplicate_candles.py` (new) |
| `06203fbaab8b3ae3b7de5c400f7fa1f9b710000e` | fix(strategy): execute the supplied StrategySpec periods (F06) | `src/guardian/domain/strategy/ema_cross.py`, `src/guardian/application/signal_service.py`, `tests/unit/test_strategy_spec_execution.py` (new) |
| `1d30de0abc04555e2804642b60497ae181f01839` | fix(observability): redact multi-word secrets and bare eight-digit ids (F04 follow-up; restores removed logger propagation test) | `src/guardian/observability/logging_setup.py`, `tests/unit/test_logging_redaction.py` |
| (evidence commit, child of `1d30de0`) | docs(validation): final Python 3.11 report, final raw logs, mirrored agent log | `docs/validation/PYTHON311_FULL_TEST_REPORT.md` (new), `docs/validation/SHA256SUMS.txt` (new), `docs/validation/logs/final_*.log` (new), `docs/validation/logs/baseline_compileall.log` (new, 0 bytes), root `docs/agent-log/2026-12-16-python311-full-test-remediation.md` + `ایجنت/agent-log/2026-12-16-python311-full-test-remediation.md` |

The evidence commit changes documentation/evidence only; it does not modify
`src/`, `tests/`, `migrations/`, or configuration. Tested HEAD
`1d30de0` therefore has the same executable/test content as the branch tip
after the evidence commit.

## 8. Commands executed (exact)

Phase A environment verification (recorded in this mission):

```
python --version                              -> Python 3.11.8
python -m pip --version                       -> pip 24.0 ... (python 3.11)
python -m pip check                           -> No broken requirements found. (exit 0)
```

Phase B baseline (previous session, logs in `bb7610d`):

```
python -m pytest -q -x --durations=20         -> stops at first failure (test_non_step_aligned_broker_cap_is_denied)
python -m pytest -q --durations=20            -> 1188 tests: 1138 passed, 43 failed, 7 errors
python -m compileall -q src scripts tests     -> exit 0 presumed raw log empty; exit code not recorded
```

Phase E final (this session, tested HEAD `1d30de0`, logs in `logs/final_*`):

```
python --version                                                  exit 0
python -m pip --version                                           exit 0
python -m pip check                                               exit 0
python -m pytest -q --durations=20                                exit 0  (1244 passed, 0 failed, 0 errors, 0 skipped, 182.3 s)
python -m compileall -q src scripts tests                         exit 0
python scripts/check_encoding.py                                  exit 0  (files with mojibake: 0)
python scripts/quality.py                                         exit 0  (QUALITY_GATE: PASS, 120 tests, 95.77% >= 80%)
python scripts/check_repo_hygiene.py                              exit 0  (tracked files: 734 violations: 0)
python scripts/build_release_manifest.py   (twice)                exit 0, exit 0 (sha256 7e2efc70...55fb both)
python scripts/build_release_manifest.py --check                  exit 0  (PASS: manifest reproducible)
```

Not run (with reason):

- `python scripts/preflight.py` — **NOT RUN**. It attaches to a running MT5
  terminal and resolves account identity; the mission safety boundary forbids
  any MT5 connection/account access, and the Guardian
  `docs/operations/RUNBOOK.md` explicitly excludes it from the offline block.
- `python scripts/validate_m1.py` — **NOT RUN**. It requires an MT5 M1 export
  file; the clean worktree has no market data (`data/` is gitignored and market
  data is never committed), so there is no input to validate.
- GitHub Actions CI — **NOT RUN / NOT AVAILABLE** for `1d30de0`: no workflow
  run was triggered or observed in this offline session. No CI claim is made.

## 9. Evidence package and SHA-256

All files below are in `docs/validation/`; raw logs are preserved without
editing their substantive output. `logs/` contains raw stdout/stderr captures;
`*.err.log` files are empty when the tool wrote nothing to stderr.

Hash scope: these SHA-256 values are over the working-tree bytes on disk (raw
logs carry Windows CRLF line endings as captured). Git stores text files
normalized to LF under this repository's `core.autocrlf=true`; verifying these
digests should therefore hash the checked-out files on this workstation (or a
Windows checkout), not `git cat-file blob` output for CRLF logs.

| File | Bytes | SHA-256 |
|---|---:|---|
| `AUTOCLAW_PYTHON311_TEST_MISSION.md` | 19662 | `c96ea43786d1ac0f8f9da3f48962ea05af1328a59d7fde97cc27b3e5c69657eb` |
| `logs/baseline_compileall.log` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `logs/baseline_pytest_full.err.log` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `logs/baseline_pytest_full.log` | 103914 | `c6b47b0c9f93e88d8e0ea260ed06181c4b930b278e6e311585f2d715049e6bad` |
| `logs/baseline_pytest_qx.err.log` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `logs/baseline_pytest_qx.log` | 5062 | `f6fc3ade1d6e0f39e02dd123cf9c56b006afdf8164b343631ebfa7f2175adf8b` |
| `logs/final_check_encoding.err.log` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `logs/final_check_encoding.log` | 24 | `19cccc87e2d50b0b8b8c5f5d8e650c795159a61bf6423e9a52e3b3cd38279dfd` |
| `logs/final_check_repo_hygiene.err.log` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `logs/final_check_repo_hygiene.log` | 34 | `a38b9539436f1d087b008b46ae0ebf5a1e3e7babb9df060e656af1c133a77c8d` |
| `logs/final_compileall.err.log` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `logs/final_compileall.log` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `logs/final_installed_packages.err.log` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `logs/final_installed_packages.log` | 390 | `3d774ba8afd62006185594388586bfe6a2f658e3b2c716b9fd33cd52d43c2ac4` |
| `logs/final_pip_check.err.log` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `logs/final_pip_check.log` | 31 | `672aec65a45bed50e70229c70934a7eebf0462595c459b83023027645d57cccf` |
| `logs/final_pip_version.err.log` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `logs/final_pip_version.log` | 151 | `7621910a56b53476067d148766dd6ce8d622b3f55b022c13343e17dc9b0e575a` |
| `logs/final_pytest_full.err.log` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `logs/final_pytest_full.log` | 3626 | `e9354a1952f09b4c5ed6ace5affc399ae213dfafca73c1f1aa3fc9858e490e97` |
| `logs/final_python_version.err.log` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `logs/final_python_version.log` | 15 | `5355eb34921bdac7371785cfb237ca6efa3dd87ca760e8a7180a834cf60335d4` |
| `logs/final_release_manifest_check.err.log` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `logs/final_release_manifest_check.log` | 96 | `c9f1f892eb6f0d955e580177622babea7092383225a51f0ca87bf889df885b63` |
| `logs/final_release_manifest_run1.err.log` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `logs/final_release_manifest_run1.log` | 233 | `b3fda30ab763e311566daf57d9246dd25f1be4bcfa2f704fcfbc252d6bdfaca0` |
| `logs/final_release_manifest_run2.err.log` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `logs/final_release_manifest_run2.log` | 233 | `b3fda30ab763e311566daf57d9246dd25f1be4bcfa2f704fcfbc252d6bdfaca0` |
| `logs/final_root_quality_gate.err.log` | 302 | `9c4813d215ac6f18a56ee033526cc60b5f8d1d7e3e799b3ad95033c2bed057cd` |
| `logs/final_root_quality_gate.log` | 890 | `7c8ca6d64c1c53151e1d5f1a1aa09502aab778edb00629f63ccf928e2813cfeb` |

Digest records:

- The SHA-256 of this report is recorded in `docs/validation/SHA256SUMS.txt`
  and in the mirrored agent-log entry for 2026-12-16 (a file cannot contain
  its own hash). `SHA256SUMS.txt` also lists the mission file and every raw
  log; the table above is the human-readable copy.
- Evidence log files are also hashed in the agent-log entry committed with
  this report.

## 10. Remaining blockers and explicit limits

1. **Independent inspection — NOT ESTABLISHED.** This is a developer-led
   validation run, not an independent read-only Inspector verdict. Per the
   shared protocol, independence is not claimed and no self-approval is made.
2. **CI workflow run — NOT AVAILABLE for `1d30de0`.** No GitHub Actions run
   was triggered/observed in this offline session; CI success is not claimed.
3. **`scripts/preflight.py` — NOT RUN** (would attach to a running MT5
   terminal; forbidden by the mission safety boundary and excluded by the
   Guardian offline RUNBOOK). Requires separate owner authorization and
   safeguards for any broker/terminal read-only probe.
4. **`scripts/validate_m1.py` — NOT RUN** (needs an M1 export file; no market
   data exists in the clean worktree and market data is not committed).
5. **Guardian coverage gate — NOT APPLICABLE** (no coverage plugin in
   `requirements.lock`, no documented Guardian threshold). The repository-root
   research quality gate passed at 95.77% (threshold 80%) on its own tests.
6. **Authority documents not edited.** `PROJECT_STATE.md` and
   `DECISIONS_LOG.md` were not modified by this mission (owner may record the
   remediation/acceptance decisions there).
7. **Scope statement.** PASS_PYTHON311_FULL_SUITE is a software test verdict
   only. DEMO/REAL execution remain disabled; no trading authorization,
   profitability, broker compatibility, or historical-data correctness is
   claimed.

## 11. Final verdict

**PASS_PYTHON311_FULL_SUITE**

Basis (all verified at `1d30de0abc04555e2804642b60497ae181f01839` on branch
`fix/guardian-f01-f06-remediation-20261215`): complete Guardian test suite ran
under Python 3.11.8 (1244 passed / 0 failed / 0 errors / 0 skipped, exit 0);
`pip check` clean; `compileall` exit 0; documented repository quality gate
(PASS, 95.77% vs 80%), encoding guard (0 mojibake), repository hygiene
(0 violations), and release-manifest reproducibility all passed; no test was
weakened, skipped, deleted, or concealed; and the evidence package above is
complete and hash-verifiable.
