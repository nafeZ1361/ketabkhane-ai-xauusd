# Research/ML Capability Audit — root `xauusd_research`

- **Audit target (tree under test):** `C:\Users\icFixer.ir\Desktop\پروژه ایجنت`, branch `fix/w1-timezone-validation`, HEAD `a12185544473a57e565a0efde513f7be1d92d3f9`, working tree dirty (41 porcelain entries at audit time; the batch brief said 39).
- **Date:** 2026-11-26. **Scope:** `src/xauusd_research/**` (incl. `ml_engine/`, `indicators/`, `ui/`), `tests/`, `validation/`, `config/`, `scripts/`, `run_mvp.py`, `quick_run.py`, `pyproject.toml`.
- **Out of scope / not touched:** `legacy/source/`, `ایجنت/`, `graphify-out/`, remote branch `58878fd` (README-only reference), `artifacts/` runtime scripts.
- **Method:** static reading of every in-scope Python file (all < 450 LOC), AST census of test methods, AST import map tests→modules, `git show`/`git grep` on history, and one machine-generated test artifact from the parallel test-execution stream. **I did not execute the test suite, imported no project module, and wrote no file outside this directory.** Python one-liners ran with `PYTHONDONTWRITEBYTECODE=1`.
- **Evidence classes used below:** `VERIFIED` (read directly in the audited tree), `CLAIMED` (doc assertion not yet matched to code), `UNVERIFIED` (could not be checked without running/network), `FAILED` (code contradicts the claim), `BLOCKED` (out of reach under constraints).

---

## 1. Verdict summary

**The root research system does not learn. There is no fitted model, no training entrypoint, no persisted parameters and no inference path.** What exists is a deterministic SMA-crossover, long-only, next-bar-execution backtester with a broker cost model; everything labelled "ML" is either (a) a hand-written `if/else` threshold tree, (b) an in-memory parameter nudger that no strategy reads, (c) a label/transform function with no consumer outside its own unit tests, or (d) catalog metadata.

Overall confidence: **certain** for the absence of training and inference (proved by exhaustive import/grep evidence and the empty CLI surface), **high confidence** for the data-integrity findings (line-level code reading), **exact** for the test-count reconciliation (counted 120 statically and cross-checked against a machine-generated JUnit artifact).

Three load-bearing facts:

1. `xauusd_research.ml_engine`, `meta_labeling` and `fracdiff` are imported **only by `tests/`** — no production module, no script, no CLI command references them (AST import map, §5.2).
2. The only executable pipeline is `cli.run_pipeline` → `load_candles` → `validate` → `signal` → `run_backtest`/`StreamingBacktester` → `write_trades/summary/manifest` (`src/xauusd_research/cli.py:40-84`).
3. The test suite is **120 tests, of which 2 fail in this tree** because `tests/test_a4_pipeline.py:8` requires the gitignored `data/sample_300k.tsv`, which is absent (`data/` contains only `.gitkeep`).

---

## 2. Declared chain vs real code

Legend: **PRESENT** = executable and reachable from `cli.run_pipeline`; **ORPHAN** = code exists but is unreachable from any entrypoint; **ABSENT** = not implemented.

| # | Hop | Status | Evidence (`file:line`) | What actually happens |
|---|-----|--------|------------------------|------------------------|
| 1 | Data | **PRESENT** | `src/xauusd_research/schema.py:105-122`, `:125-127`; `src/xauusd_research/timezones.py:56-74` | CSV/TSV → `Candle(time, o,h,l,c, tickvol, volume, spread)`; server wall-clock converted to UTC under one of four policies (`timezones.py:16`). No feature store, no dataset registry. |
| 2 | Features | **PARTIAL / PRESENT (trivial)** | `src/xauusd_research/strategies.py:25-37` (SMA), `:39-58` (cross + trend filter) | The only features used by the executable path are two SMAs plus an optional trend SMA. `regime_tree.RegimeFeatures` (`ml_engine/regime_tree.py:26-32,56-113`) and `indicators/tv_indicators.py` compute richer features but are **ORPHAN** (never called by strategy/backtest). No feature matrix is ever assembled (no `(X, y)` builder anywhere). |
| 3 | Labels | **ORPHAN** | `src/xauusd_research/meta_labeling.py:21-57` | Triple-barrier labels exist as a pure function. No caller outside `tests/`. No join to features, no `t1` return value, no sample weights. |
| 4 | Splits | **ORPHAN** | `validation/splits.py:39-65` | Deterministic walk-forward with purge/embargo, imported **only** by `tests/test_splits.py` (`AST map`, §5.2). |
| 5 | Training | **ABSENT** | no file; `cli.py:24-37` exposes only `run`; `pyproject.toml:6` `dependencies = []`; no `pickle/joblib/torch/sklearn/numpy` import anywhere (grep, §3.3) | Nothing fits anything. No `train` script, no `fit(` call, no optimizer, no loss. |
| 6 | Validation | **PARTIAL / ORPHAN** | `validation/verdict.py:8-16` (threshold classifier), `config/gates.yaml:1-21` (declared DSR/PBO/OOS/bootstrap), `validation/gates.yaml:1` (deprecation stub) | `evaluate()` is a 3-branch threshold rule (min 30 trades, PF>1.0, DD<1000) used only by `strategy_generator.generate_and_evaluate` (`strategy_generator.py:50-68`), itself only called from `tests/`. **No DSR/PBO/PSR/bootstrap implementation exists** (§7, row D5). |
| 7 | Model | **ABSENT** | no serialised model artefact anywhere: `find` for `*.pkl *.joblib *.pt *.pth *.h5 *.onnx *.model *.bin` outside `legacy/` returns nothing (§3.3) | No parameter file to load; `AdaptiveParameters` is a dataclass with defaults (`ml_engine/feedback_loop.py:41-45`) never serialized. |
| 8 | Inference | **ABSENT** | `strategies.py:39-58` is the only signal source; `cli.py:28` `--strategy` choices = `STRATEGY_BY_NAME` only | Inference = re-evaluating the same SMA rule. No model-load, no predict, no feature parity check. |
| 9 | Strategy | **PRESENT** | `strategies.py:15-22`, `backtest.py:59-88`, `stream.py:55-81` | 5 MA-crossover specs, long-only, signal on close → fill at next bar open (`backtest.py:66-72`). |
|10 | Risk | **ABSENT** | `config/risk.yaml:1-3` is never read by any module (grep for its keys returns nothing); `backtest.py:66-85` has no stop, no size logic | Only *costs* are modelled (`costs.py:84-100`). Fixed contract size from the broker profile (`costs.py:39`), no position sizing, no daily loss limit, no spread gate. |

**Consequence for the "ML capability" question:** hops 3,4,6 are dead code from the entrypoint's perspective; hops 5,7,8,10 do not exist. The chain is `Data → SMA → Backtest → Costs → Report`, i.e. a rules backtester with cost accounting.

---

## 3. Executable model vs rules / heuristics / metadata

### 3.1 The "decision tree" is hand-written branching, not a fitted tree

`ml_engine/regime_tree.py:43-54`:

```python
class RegimeDecisionEngine:
    """Decision Tree based Regime Classifier calibrated on empirical gold market dynamics."""

    def __init__(self, shock_vol_threshold: float = 1.85, trend_slope_threshold: float = 0.0015,
                 chop_autocorr_threshold: float = -0.15) -> None:
```

Three literals are the whole "model". Classification is straight-line `if/elif` over those literals — `regime_tree.py:117-125` (shock), `:128-145` (bull/bear), `:147-155` (chop). Confidence is a hand-written affine formula, e.g. `:118` `conf = min(0.99, 0.70 + (features.volatility_ratio - self.shock_vol_threshold) * 0.2)`.

- **VERIFIED:** no fitting, no calibration data, no `fit`, no learned split points. The docstring's "calibrated on empirical gold market dynamics" (`:44`) has no artefact behind it — nothing reads a dataset to set `1.85/0.0015/-0.15`.
- **VERIFIED:** `risk_multiplier` values are constants (`0.0` `:121`, `1.0` `:133`, `0.4` `:152`), not optimised.

### 3.2 The "feedback loop" adapts parameters that nothing consumes

`ml_engine/feedback_loop.py:143-168` mutates `self.params` with fixed step sizes:

```python
if chop_errors / total >= 0.25:
    self.params.min_trend_confidence = min(0.85, self.params.min_trend_confidence + 0.05)
    self.params.chop_size_reduction = max(0.2, self.params.chop_size_reduction - 0.1)
if premature_errors / total >= 0.20:
    self.params.atr_stop_multiplier = min(4.5, self.params.atr_stop_multiplier + 0.25)
```

- **VERIFIED:** `AdaptiveParameters` is referenced only in `ml_engine/feedback_loop.py` and `tests/test_ml_feedback.py:154-157`. No strategy, backtester or CLI reads `atr_stop_multiplier`, `min_trend_confidence`, `chop_size_reduction` or `lockout_in_shock` (repo-wide grep). The adaptation is therefore inert: it cannot change a single trade.
- **VERIFIED:** no persistence. `FeedbackLedger.record` appends JSONL of *diagnoses* (`feedback_loop.py:55-60`) — a log, not model parameters — and `AdaptiveParameters` has no `save`/`load`/`asdict` path.
- **VERIFIED:** the "diagnosis" is a 5-branch rule on PnL sign, cost share and regime enum (`feedback_loop.py:82-141`), not a learned error model.

### 3.3 There is no training/serving stack at all

- `cli.py:24-37`: the only subcommand is `run` (`run.add_argument("--csv" ...)`), no `train`, no `predict`, no `evaluate`.
- `pyproject.toml:6`: `dependencies = []`; `requires-python = ">=3.10"`. No numpy/pandas/sklearn/torch/xgboost anywhere.
- Repo-wide grep for `pickle|joblib|torch|sklearn|scikit|numpy|pandas|xgboost|lightgbm|\.fit\(|fit_transform|train_test_split|model\.save|save_model|load_model|coef_|predict\(` over `src/ scripts/ config/ validation/` returns **only** `fracdiff.get_weights` and docstring words ("weights", "improve subsequent model iterations") — i.e. zero ML-library usage.
- `find` for `*.pkl|*.joblib|*.pt|*.pth|*.h5|*.onnx|*.model|*.bin` outside `legacy/`: **empty**.
- No file named `train*`, `model*` or `learn*` exists under `src/ scripts/ config/ validation/`.

**Answer to Q2 of the brief:** no real fitted model, no persisted parameters, no reproducible training entrypoint. The code that decides this is `cli.py:24-37` (entrypoint surface) together with the empty dependency set in `pyproject.toml:6` and the absence of any `fit`/serialization call.

### 3.4 Metadata that is easily mistaken for capability

- `indicators/catalog.py:25-410`: 37 `IndicatorMeta` records (counted by regex: 9 `VERIFIED_IMPLEMENTED` at `:32,43,54,65,76,87,98,310,403`, 28 `UNVERIFIED_PENDING_AUDIT`). **VERIFIED:** this is a static list; `get_verified_indicators()` (`:417-419`) only filters on the string field.
- **VERIFIED (metadata inflation):** `catalog.py:38-48` registers `tv_kivanc_alphatrend` with `implementation_fn="calculate_supertrend"` — two distinct catalog entries map to one function, so "verified implementations" over-counts distinct algorithms.
- `strategies.py:15-22` + `strategy_generator.py:14-22`: strategy "families" (`breakout`, `mean_reversion`, `momentum`, …) exist only as parameter tuples; `generate()` marks everything except `ma` `executable=False` (`strategy_generator.py:46`) and `generate_and_evaluate` skips them (`:61-62`).

---

## 4. Data-integrity review

### 4.1 Look-ahead bias in the executable path — **clean**

`backtest.py:59-72`:

```python
"""Long-only: signal on close, executed at the next bar open."""
...
if sig[i] == 1 and entry_index is None:
    entry_index = i + 1
    entry_price = candles[i + 1].open
```

Signals are computed from `closes[0..i]` only (`strategies.py:45-57`); the fill uses bar `i+1`'s open. `stream.py:55-61` implements the same one-bar delay via `self.pending`, so the two engines cannot drift on timing. **VERIFIED, no look-ahead.**

Caveat worth stating: the loop `for i in range(len(candles) - 1)` (`backtest.py:66`) means a signal on the penultimate bar is entered on the last bar and only closed at `end_of_data` (`:79-85`) — a truncation artefact, not leakage.

### 4.2 Indicator repainting — **clean, and unused**

`indicators/tv_indicators.py:343-355` confirms a swing point only after `swing_length` further bars, using `center_idx = i - swing_length` and max index `i` — no access to `i+1`. Supertrend (`:138-200`) is strictly sequential with a ratchet on previous values. **VERIFIED, non-repainting** — but again, no strategy consumes these indicators.

### 4.3 Label correctness — **three defects, all in dead code**

`meta_labeling.py:21-57`:

1. **Same-bar TP-before-SL priority (optimistic bias).** `:41-54` checks `if c.high >= pt_price` and `break`s before the `if c.low <= sl_price` test, so any bar that touches both barriers is labelled a win. On M1 gold, NFP/CPI bars routinely span both. **VERIFIED defect.**
2. **Right-censoring labelled as loss.** `:37-39` sets `exit_idx = min(idx + 1 + max_holding_bars, len(candles) - 1)` and `exit_price = candles[exit_idx].close`, `label = 0`. An event whose vertical barrier falls beyond the end of the series is silently recorded as a `time_expiry` **loss** instead of being censored/dropped. **VERIFIED defect.**
3. **Horizon and point size are not parameterised.** `:27` `point_size = 0.01` hard-codes what `config/broker_profile.json` declares as `"point_size": 0.01`; `:21` `max_holding_bars=1440` implicitly assumes minute bars (the dataset audit reports `bar_interval_mode=60`, `docs/evidence/data_audit.json`), so the horizon silently changes meaning on any other timeframe. **VERIFIED coupling defect.**

Also: the barrier is direction-agnostic and ignores costs; `label` is documented as "1 if profit_take, 0 otherwise" (`:18`) but the test asserts membership in `(-1, 0, 1)` (`tests/test_ml_integration.py:45`), which is vacuously true — the assertion cannot fail and therefore proves nothing about labels.

### 4.4 Split alignment — **no production consumer; two latent hazards**

`validation/splits.py:57-64` computes `train_stop = start + train_size - purge` and `test_start = start + train_size + embargo`, so the actual gap is `purge + embargo` (`:35-36`). Hazards:

- **Index-based, not time-based.** With weekend/holiday gaps in XAUUSD data, an index embargo of *k* bars is not *k* units of wall-clock time, so label windows can still overlap across the boundary whenever the series is irregular.
- **No enforcement `purge ≥ label horizon`.** `walk_forward(..., purge=0, embargo=0)` is the default (`:39-40`), and the triple-barrier horizon is up to 1440 bars (`meta_labeling.py:21`). Nothing in the codebase links the two. Because nothing calls `walk_forward` in production (§5.3), this is a **latent** contamination risk, not an active leak.

### 4.5 Train/inference feature mismatch — **structurally N/A, one latent trap**

No training means no mismatch. The trap for whoever wires it up: `regime_tree.py:57-58` returns `RegimeFeatures(1.0, 0.0, 1.0, 0.0)` for `index < 20` — a constant that is indistinguishable from a real observation, instead of `None`/NaN. A training set built naively would learn from 20 fabricated rows per series. **VERIFIED.** Alignment itself would be sound: features at `i` use closes up to `i` (`:61-95`) and labels enter at `i+1` open (`meta_labeling.py:31`), so a naive join would not leak — but only because the two functions were written independently.

### 4.6 Seed / determinism

- `strategy_generator.py:36-47` uses `random.Random(seed)`; the family choice consumes RNG only on odd indices (`:40`), so output is reproducible for a fixed seed. **VERIFIED deterministic.**
- No training ⇒ no training seed, no weight init, no stochastic optimiser.
- Tests that touch randomness are seeded (`tests/test_a4_pipeline.py:17,23`). The only non-determinism in the suite is external: the missing data file (§5.4).

### 4.7 Time-zone handling of bar timestamps — **correct conversion, unverified convention**

`timezones.py:56-74` implements EU DST rules for `Europe/Kyiv`: the spring-forward gap `03:00–04:00` raises `InvalidServerTime` (`:68-69`), the autumn overlap is rejected unless `allow_ambiguous` (`:70-72`), and the offset is applied as `(naive - offset).replace(tzinfo=UTC)` (`:74`). `validation.py:52-58` independently catches `DUPLICATE_TIME` and `OUT_OF_ORDER` as **fatal** (`validation.py:8`), so a DST mishap cannot silently reorder bars. **VERIFIED.**

Two limits, stated because they matter for ML labelling:
- The convention *bar timestamp = bar open* is **assumed** everywhere (`backtest.py:69` treats `candles[i+1].open` as the fill price of the bar stamped `i+1`) and is never asserted against the MT5 export. If the source file were close-stamped, every fill would be one bar late and every label one bar early. **UNVERIFIED assumption** — no code checks it.
- The UI hard-codes `"eu-dst"` (`ui/server.py:151`) rather than exposing the policy, while the CLI exposes `--server-tz` (`cli.py:29-30`).
- `validation.py:80-82` *counts* gaps but `FATAL_CODES` (`:8`) does not include them, so a dataset with weekend/holiday holes passes as valid.

---

## 5. What the tests actually cover (static census; not executed)

### 5.1 Count

21 `unittest.TestCase` classes, **120 `test*` methods**, across 19 files (`tests/__init__.py` and `fixtures/` excluded).

| File | Class(es) | Tests |
|---|---|---|
| test_a4_pipeline.py | A4PipelineTests | 2 |
| test_backtest.py | BacktestTests | 5 |
| test_cli.py | CliTests | 6 |
| test_costs.py | CostTests | 15 |
| test_institutional.py | TestInstitutionalEnhancements | 3 |
| test_ml_feedback.py | TestMLRegime / TestFeedbackLoop | 3 + 2 |
| test_ml_integration.py | MlIntegrationTests | 4 |
| test_schema.py | SchemaTests | 10 |
| test_splits.py | SplitTests | 6 |
| test_strategies.py | StrategyTests | 5 |
| test_strategy_generator.py | StrategyGeneratorTests | 5 |
| test_stream.py | StreamTests | 4 |
| test_timezones.py | TimezoneTests | 11 |
| test_trend_filter.py | TrendFilterTests | 3 |
| test_tsv.py | TsvTests | 4 |
| test_tv_indicators.py | TestTVCatalog / TestTVIndicators | 2 + 7 |
| test_ui.py | UiSkeletonTests | 5 |
| test_ui_runs.py | RunApiTests | 10 |
| test_validation.py | ValidationTests | 8 |
| **total** | **21 classes** | **120** |

Cross-check without running anything: the parallel test-execution stream's machine-generated artifact in this same folder, `docs/audit/2026-11-26T122358Z/evidence/junit-root-py311.xml`, reports `tests="120" failures="2" errors="0" skipped="0"` (timestamp `2026-11-26T16:08:56+03:30`). Count confirmed by two independent methods.

pytest's default `python_classes = ["Test"]` does **not** reduce this number: "`unittest.TestCase` derived classes are always collected regardless of this option, as `unittest`'s own collection framework is used to collect those tests" — [pytest API reference, `python_classes`](https://docs.pytest.org/en/stable/reference/reference.html#confval-python_classes) (fetched 2026-11-26). So 120, not 17.

### 5.2 Which modules are exercised

Direct imports from `tests/` (AST, `ImportFrom`/`Import` on `xauusd_research.*` and `validation.*`):

| Module | Importing test files |
|---|---|
| `schema` | 13 files (a4_pipeline, backtest, costs, institutional, ml_feedback, ml_integration, schema, strategies, stream, trend_filter, tsv, tv_indicators, validation) |
| `strategies` | backtest, costs, strategies, stream, trend_filter |
| `backtest` | backtest, costs, stream, trend_filter |
| `stream` | costs, stream, trend_filter |
| `costs` | costs |
| `cli` | cli |
| `timezones` | timezones |
| `validation` | stream, validation |
| `meta_labeling` | institutional, ml_integration |
| `fracdiff` | institutional, ml_integration |
| `regime` | institutional, ml_integration |
| `ml_engine.regime_tree` | ml_feedback |
| `ml_engine.feedback_loop` | ml_feedback |
| `indicators.catalog` / `indicators.tv_indicators` | tv_indicators |
| `strategy_generator` | a4_pipeline, strategy_generator |
| `ui.server` | ui, ui_runs |
| `validation.splits` | splits |
| `validation.ledger` | a4_pipeline |
| **`report`** | **none directly** (only transitively via `cli.run_pipeline`) |
| **`validation.verdict`** | **none directly** (transitively via `strategy_generator.generate_and_evaluate`) |
| **`ui.__main__`** | **none** |

### 5.3 Untested or effectively untested

- `src/xauusd_research/ui/__main__.py` — **0 tests**, never imported.
- `src/xauusd_research/report.py` — no direct test; covered only through `test_cli.py`'s happy path. `write_manifest` (`report.py:50-56`) has no failure-path test.
- `validation/verdict.py` — no direct test of its three branches; exercised only as a side effect of `test_a4_pipeline`.
- `indicators/` coverage is mostly shape/type assertion (`assertIsInstance(sq[-1].momentum, float)`), **except** `tests/test_tv_indicators.py:82-95`, which contains a genuine behavioural invariant: recomputing Supertrend on the first 30 candles must reproduce every trend/band of the 40-candle run, i.e. real non-repainting evidence. No test, however, compares any indicator against a reference implementation or a known-good Pine output — so "matches TradingView" is `CLAIMED`, not verified.
- **`ml_engine` and `meta_labeling` are never tested against real market data** — all fixtures are synthetic monotone ramps (`tests/test_ml_feedback.py:21-40`, `tests/test_ml_integration.py:10-16`, `tests/test_institutional.py:10-24`).

### 5.4 The suite is not hermetic, and 2 tests fail in this tree

`tests/test_a4_pipeline.py:8` `DATA = "data/sample_300k.tsv"`, consumed at `:15` and `:22`. In the audited tree `data/` contains only `.gitkeep` (`data/*` is gitignored, `.gitignore:2`), so `iter_candles` raises `SchemaError("input file not found: ...")` (`schema.py:108-109`). The JUnit artifact records exactly these two failures with that message.

Secondary hygiene issue: `generate_and_evaluate` appends to `validation/ledger.PATH` = `docs/evidence/a4_ledger.jsonl` (`validation/ledger.py:9`, `:24-26`) — a **tracked** file (30 lines) that the test suite mutates, so a green run dirties the working tree and rewrites evidence.

### 5.5 The coverage gate cannot see the "ML" code

`scripts/quality.py:54`: `for path in sorted((SRC / "xauusd_research").glob("*.py"))` — non-recursive glob. Executable-line census I computed with the same `dis`-based method the script uses (`quality.py:29-41`):

| Scope | Executable lines |
|---|---|
| Top-level modules measured by the gate | 765 |
| `indicators/` + `ml_engine/` + `ui/` (**invisible to the gate**) | 1,241 |
| Total | 2,006 |
| **Measured share** | **38.1 %** |

So the reported coverage figure describes 12 top-level modules and skips `indicators/catalog.py` (374), `indicators/tv_indicators.py` (363), `ui/server.py` (233), `ml_engine/feedback_loop.py` (124), `ml_engine/regime_tree.py` (118). `docs/evidence/coverage.md:5-17` confirms this: its table has no row for any subpackage.

---

## 6. Claim verification (the required contradiction)

### 6.1 Every test-count claim, attributed to a commit

| Claim | Where | Count at that commit | Status today |
|---|---|---|---|
| "34 tests", "99.69 %" | `vault/STATUS.md:11,16,17` | `git show 4a62e03:docs/evidence/coverage.md` → `total coverage: 99.69%`, `tests: 34` | **STALE.** Last touched by `4a62e03` (2026-10-25); `git grep "def test"` at that commit = 34. |
| "86 tests, ~95 %" | `docs/AI_HANDOFF.md:29`, `:54` | `81cdae6` (2026-10-25) = 86 test defs | **STALE** by 34 tests. |
| "86 tests, 95.58 %" | `docs/CURRENT_STATE.md:16` | same era | **STALE.** |
| "92 tests" | `docs/CURRENT_STATE.md:35` | `11745bd` (2026-10-25) = 92 | **STALE.** |
| "95 tests" | `docs/DECISION_LOG.md:117` | `8a9cdd8` (2026-10-26) = 95 | **STALE.** |
| "109 tests, 94.92 %" | `docs/evidence/coverage.md:20-22`, `AI_MEMORY/01_STATE.md:6`, `docs/evidence/tv_indicators_ml_feedback.md:8,10`, `docs/DECISION_LOG.md:128-129` | `5481b07` (2026-10-26) = 109 | **STALE.** `coverage.md` in the tree is byte-identical to HEAD (`git diff --stat HEAD -- docs/evidence/coverage.md` empty) but predates `217facf`/`1dad958`. |
| **120** | counted in tree | HEAD `a121855` and remote `58878fd` both = 120 | **CURRENT.** Confirmed by `junit-root-py311.xml` `tests="120"`. |

**Resolution of the contradiction the brief names:** `vault/STATUS.md` (34 / 99.69 %) and `docs/AI_HANDOFF.md` (86 / ~95 %) are **not contradictory with each other so much as both frozen in the past**. They were accurate snapshots of two different days (2026-10-25 morning vs afternoon) and were never updated. The real number is **120 tests**; the only coverage figure ever re-derived for a ≥109-test tree is **94.92 %**, and it is stale too. **No audit can currently produce a trustworthy coverage number**, because the gate itself excludes 61.9 % of executable lines (§5.5).

### 6.2 "Number of tests" ≠ "coverage of behaviour"

Even at 120 tests, the ML half is covered by 12 methods (`test_ml_feedback.py` 5, `test_ml_integration.py` 4, `test_institutional.py` 3), and their assertions are structural, not behavioural:

- `tests/test_ml_integration.py:44-45` — `for event in labels: self.assertIn(event.label, (-1, 0, 1))`: cannot fail with the current implementation (`meta_labeling.py:39,47,53`), so label correctness is untested.
- `tests/test_institutional.py:30` — `assertIn(barriers[0].barrier_hit, ('profit_take','stop_loss','time_expiry'))`: same shape-only pattern.
- `tests/test_ml_feedback.py:156` — `assertGreaterEqual(adapted_params.min_trend_confidence, orig_conf)`: passes even if adaptation does nothing (returns defaults unchanged).
- No test asserts the adapted parameters reach a strategy — which is consistent with the fact that they cannot (§3.2).

---

## 7. Documentation vs code contradictions (beyond counts)

| # | Claim | Source | Code reality | Verdict |
|---|---|---|---|---|
| D1 | The candidate strategy is "MA 100/400 + filter 500 + **regime** + **TV Indicators** + **ML feedback loop**" | `AI_MEMORY/01_STATE.md:4` | `cli.py:28,48` resolves strategies only from `STRATEGY_BY_NAME` (5 MA specs, `strategies.py:15-22`); `backtest.py:59-88` has no regime, indicator or feedback branch | **FAILED** |
| D2 | "ML feedback loop integrated" / catalog integrated | `AI_MEMORY/01_STATE.md:3`, `docs/DECISION_LOG.md:122-129`, `docs/evidence/tv_indicators_ml_feedback.md:25-34` | Modules exist and are unit-tested in isolation; nothing calls them. `catalog.py` is a literal list | **CLAIMED → FAILED (integration)** |
| D3 | CHOPPY_RANGE ⇒ "۵۰٪ کاهش حجم" (50 % size cut) | `docs/evidence/tv_indicators_ml_feedback.md:29` | `regime_tree.py:152` `risk_multiplier=0.4` = 60 % cut; and no sizing code consumes it | **FAILED (number and effect)** |
| D4 | "auto-adjusts ATR stop multiplier" | `docs/evidence/tv_indicators_ml_feedback.md:34`, `feedback_loop.py:129,162` | The backtester has **no stop loss at all** (`backtest.py:66-85`); the multiplier has no consumer | **FAILED** |
| D5 | DSR=0.0071, PBO=0.729 for N=23/M=2 | `docs/DECISION_LOG.md:136` | No DSR/PBO/PSR/bootstrap implementation in any `.py` (repo-wide grep); `docs/DELIVERY.md:17` itself says the PSR/DSR/PBO ledger is "**ساخته نشده**" (not built) | **UNVERIFIED numbers, no reachable path** |
| D6 | Gate hash pins the live config | `scripts/hash_gates.py:12` reads `validation/gates.yaml` | `validation/gates.yaml:1` is `# DEPRECATED — see config/gates.yaml`; the live file is `config/gates.yaml` (different SHA-256: `BD99E2C0…` vs `BCFA9462…`) | **FAILED (hash pins a stub)** |
| D7 | Evidence tables name the modules they cover | `docs/evidence/institutional_enhancements.md:5,17-19` | Table cells are empty (`|  |`) — the module names were lost to an encoding round-trip; `:9` claims 95 tests while the sibling evidence file `tv_indicators_ml_feedback.md:8` claims 109 | **FAILED (evidence degraded)** |
| D8 | Suite is green | `docs/AI_HANDOFF.md:29`, `AI_MEMORY/01_STATE.md:6` | 2 of 120 fail in this tree (`junit-root-py311.xml`) | **FAILED** |

---

## 8. What a real learning path would require (gap list, not a plan)

In dependency order, each with the file that would have to change:

1. **Feature matrix builder** — join `meta_labeling` events to a `RegimeFeatures`/indicator snapshot at `entry_index-1`; today nothing produces `(X, y)` (no such module exists).
2. **Label hygiene** — resolve same-bar TP/SL order, mark censored events, parameterise `point_size`/horizon from `BrokerProfile` (`costs.py:33-34` already has `point_size`), return `t1` for purging (`meta_labeling.py:21-57`).
3. **Purged walk-forward that is actually called** — `validation/splits.py:39-65` exists; require `purge ≥ max_holding_bars` and time-based embargo for gappy XAUUSD data.
4. **Fit + persistence + serving** — none of this exists; `AdaptiveParameters` (`feedback_loop.py:41-45`) is the nearest thing and is neither fitted nor stored.
5. **Wire the output into sizing/gating** — `backtest.py` would need a sizing hook; `config/risk.yaml` would need a reader.
6. **Coverage gate recursion** — `scripts/quality.py:54` `glob("*.py")` → `rglob("*.py")`, otherwise the ML code stays invisible to the only quality metric the project reports.

---

## 9. What remains unverified / blocked

| Item | Why | Suggested check |
|---|---|---|
| CI claims `passed=109, failed=0` on main | GitHub Actions runs are not in the tree; `.github/workflows/ci.yml:46` runs `python -m pytest` and `:49` `scripts/quality.py`. Could not be reproduced offline (pytest is not installed locally: `ModuleNotFoundError`). | Fetch the CI artifact `ci_evidence.json` from the run referenced in `docs/CURRENT_STATE.md:40`. |
| Bar-stamp convention (open vs close) | Assumed, not documented or tested (§4.7). | Compare first M1 bar's OHLC against a broker tick export for a known minute. |
| Real coverage after the 11 added tests | Gate is non-recursive and stale; recomputing would require running the suite (forbidden here). | Run `scripts/quality.py` with `rglob` after fixing `data/sample_300k.tsv`, in the test-execution stream. |
| `data/sample_300k.tsv` provenance/hash | Absent from the tree by design (`.gitignore:2`); `docs/DECISION_LOG.md:133` states the A3 grid ran on "۶۰٬۰۰۰ کندل (slice از sample_300k)", and `docs/evidence/a4_ledger.jsonl` records results produced through the same loader. | Re-derive from `docs/evidence/data_audit.json` (`rows`, `sha256`) once the file is restored. |
| DSR/PBO numbers in `DEC-2026-031` | No code path, no evidence file for the grid run (`docs/evidence/a3_stats.json` exists but is not linked from the DEC). | Ask the author for the script/hash of the run; otherwise downgrade the DEC to UNVERIFIED. |

---

## 10. Compliance note for this audit

Project rule 9 asks for an agent-log entry under `docs/agent-log/` **and** `ایجنت/agent-log/`. This task's hard constraint restricts writes to `docs/audit/2026-11-26T122358Z/evidence/`. **I did not write the agent-log entry** — this file is the record. The parent/orchestrator should transcribe it into both log locations if rule 9 must be satisfied for this batch. No file outside this directory was created, modified or deleted; no test, script or graph command was executed.
