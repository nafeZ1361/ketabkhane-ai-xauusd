# Guardian Project — Line-by-Line Audit Report

> **ERRATA — scope correction (added 2026-12-30, second pass).** Independent review established that the first pass conflated two different scopes, and this header corrects the record without renumbering findings:
>
> 1. **Scope of F1–F43 / R1–R12 below is the root Research project** (`src/xauusd_research/`, the `xauusd-research` Python package) **plus EA-branch context** — not Guardian proper. Guardian proper is `ایجنت/xauusd-guardian/` (471 files on branch `delivery/guardian-audit-20261229` @ `973901e`; on `main` and on this EA branch that path contains only `PHASE6_PLAN.md`). The Guardian-proper audit is **Part II** at the end of this file; its line-by-line pass over the Guardian subtree @ `973901e` was completed 2026-12-30 (see the coverage statement in Part II). The items that remain open there (G-R2–G-R8) are acceptance and owner-authorization work — no Guardian files remain unread.
> 2. **The "227 tests" figure is withdrawn as Guardian evidence.** 227 = 120 Research (root `tests/`) + 107 EA package tests. Zero of them are `ایجنت/xauusd-guardian` tests. Guardian test evidence lives in its own Windows CI, recorded in `PROJECT_STATE.md` (e.g. D-070 run `52603263785`); see Part II for a local Linux re-run.
> 3. **Additional finding (reviewer-discovered, verified here by `sha256sum` on both working tree and delivery branch):** the locked preregistration sidecar `validation/prereg/gap_sensitivity.sha256` (`0bfb71eb…`) does not match the actual `gap_sensitivity.md` hash (`68b25651…`). This is an integrity breach in a LOCKED document. It must not be silently rewritten; it requires a formal decision (invalid / superseded / fresh preregistration). Recorded as finding F44 below.
> 4. **This file's location:** it exists only in the author's sandbox working tree (`??` untracked), which is why it is absent from the GitHub branch. It has not been committed or pushed.
>
> Branch facts re-verified 2026-12-30: EA branch head is now `df52062` (8 commits past `df9857c`); `df9857c` is 24 commits ahead of `main`; `f7ca293..df9857c` = 19 commits; delivery vs `main` = 1148 ahead / 1 behind (diverged — no safe fast-forward).

- Date: 2026-12-30
- Scope: `nafeZ1361/ketabkhane-ai-xauusd`, Guardian Python project (`src/xauusd_research/`, `validation/`, `config/`, `tests/`, `scripts/`, `docs/`, `AI_MEMORY/`, `vault/`, `.github/`, `data/`, `artifacts/`)
- Method: full read of every source file in `src/xauusd_research/` (24 files), `validation/` (7 files), all 20 Guardian test files, all 11 scripts, all config files, and the governance set (`AGENTS.md`, `AI_MEMORY/00_START_HERE.md`, `01_STATE.md`, `02_LEDGER.md`, `vault/STATUS.md`, `docs/CURRENT_STATE.md`, `OPEN_ISSUES.md`, `DECISION_LOG.md`, `ROADMAP.md`, `DELIVERY.md`, `ADL.md`, `PROJECT_CHARTER_V3.md`, `AI_HANDOFF.md`); fresh test/quality/hygiene/encoding runs; read-only replication of remote PR head in `/tmp`.
- No Guardian code was modified by this audit. The only working-tree change is this report (uncommitted; local branch `f7ca293` is behind remote `df9857c` — see §2).

---

## 1. Fresh run evidence (executed during this audit)

| Check | Where | Result |
|---|---|---|
| Guardian pytest (`tests/`) | local `f7ca293` | exit 0, 120 tests passed |
| Full pytest (Guardian + EA) | remote `df9857c` replicated in `/tmp` | exit 0, 227 tests passed (120 + 107) |
| EA package tests | remote `df9857c` extracted | 107 passed |
| EA `tools/check_sha256sums.py` | remote `df9857c` extracted | OK (19 files) |
| `scripts/quality.py` | remote `df9857c` replicated | QUALITY_GATE: PASS — 120 tests, 0 failures, coverage 95.77% (724/756, top-level modules only — see F29) |
| `scripts/check_repo_hygiene.py` | local | 167 tracked files, 0 violations |
| `scripts/check_encoding.py` | remote replicated | 0 files with mojibake |
| `scripts/verify_transfer.py` | local | 14 files checked, 0 failures (legacy quarantine intact) |
| `scripts/check_parity.py` (fixture, ma_100_400) | local | PARITY PASS |
| Gates hash verification | local | **FAIL** — stored hash matches neither gates file (F22) |

Note: test runs append to the tracked `docs/evidence/a4_ledger.jsonl` (F24). Churn produced by these audit runs was restored; one `hash_gates.py` accidental write to `validation/gates.sha256` was also restored. Final `git status` clean.

## 2. Repository state facts

- Local branch: `arena/76d86df6-ketabkhane-ai-xauusd` at `f7ca293`, clean.
- Remote branch: `df9857c` — **19 commits ahead of local** (reviewer commits: OrderCheck/pending-fill corrections, SHA-sync sequence, partial-fill regression tests, EA test count now 107). Do not push EA or Guardian changes from the stale local head without fast-forwarding first.
- PR #47: OPEN, mergeable, unmerged. CI run `52801075882` for `df9857c` was in progress at audit time; the two preceding completed runs (`52800927806` @ `8b53096`, `52800913281` @ `60af1ff`) failed during the reviewer's iterative SHA-sync sequence; CI log retrieval returned EOF, so the exact failure text is `NOT_VERIFIED` from GitHub. Local replication of `df9857c` passes everything listed in §1. EA statuses unchanged: `COMPILE_STATUS = NOT_VERIFIED`, real MQL5 tests `BLOCKED`, `TRADING_READINESS = NOT_READY`.
- `main` HEAD: `c667cdb` (2026-11-22). Agent diff vs `main` for Guardian paths remains limited to `pytest.ini` (EA testpaths) and `tests/test_a4_pipeline.py` (fixture fallback).
- Sandbox date 2026-12-30 vs newest in-repo state documents dated 2026-10-28. Consequence in F43.

## 3. Code findings

Severity: **H**igh = blocks delivery or corrupts evidence; **M**edium = wrong/misleading behavior requiring fix before reliance; **L**ow = minor/cosmetic.

### Core pipeline (`schema`, `timezones`, `validation`, `strategies`, `backtest`, `stream`, `costs`, `cli`, `report`)

- **F1 (M)** `src/xauusd_research/schema.py:120-121` — rows shorter than the header are silently `continue`d: no error, no counter, no record. Malformed/short rows disappear without appearing in `ValidationReport`. (The standalone `scripts/audit_dataset.py` counts these as `column_mismatch`, but the production loader does not.)
- **F2 (L)** `schema.py:36` — `parse_date` accepts any separator characters at positions 4/7 (e.g. `2024.01-01` parses). Only same-position equality is checked.
- **F3 (context)** `timezones.py` implements EU/Kyiv DST correctly **given the assumption**; the assumption itself is unverified — `ISSUE-2026-0006` remains OPEN. Statuses: conversion logic PASS; broker-time premise `NOT_VERIFIED`.
- **F4 (L)** `validation.py:52-58` — gap detection uses integer-second median delta. Sub-second data would collapse deltas to 0 and never count gaps. Undocumented M1-only limitation.
- **F5 (M)** `strategies.py:54` and `stream.py:68` — trend filter is fail-open during warmup: while `trend[i] is None`, bullish crosses are allowed. The trend filter therefore does not filter the first `trend_window` bars. `tests/test_trend_filter.py` only asserts filtered ≤ unfiltered, so this is not caught.
- **F6 (pass)** Batch/stream parity and next-bar execution are correctly implemented and test-verified (fixture + seeded random walk + trend filter + costs). `check_parity.py` PASS on fixture.
- **F7 (L)** `costs.py` — `tick_value` is required by `from_dict` but never used in P&L math (presence-checked only). Spec/implementation mismatch, currently harmless.
- **F8 (M)** `costs.py:70,81-82` — `verified` is self-declared in the JSON profile; any file can set `"verified": true` and obtain the `VERIFIED_COSTS` label. No provenance check binds the flag to evidence.
- **F9 (pass)** `cli.py` — fatal validation correctly returns exit 2 with no output artifacts; streaming and memory modes share semantics; summary records `pnl_unit`, cost label, input SHA-256.

### Research modules not wired into the pipeline

All of F10–F14 are reachable only from tests. No production caller exists in `src/`, `cli.py`, or the UI.

- **F10 (M)** `meta_labeling.py:41-54` — when both barriers are touched in the same bar, profit-take is checked first: an optimistic tie-break that biases labels upward. `point_size = 0.01` is hardcoded (broker-dependent). Long-only.
- **F11 (M)** `fracdiff.py` — no validation of `d` or series length; short series silently return all-`None`. Threshold truncation changes effective window without reporting it.
- **F12 (M)** `ml_engine/regime_tree.py:56-58` — for `index < 20`, default features (vol_ratio 1.0, slope 0) classify as `CHOPPY_RANGE` with risk multiplier 0.4 instead of an explicit unknown/fail-closed state. Confidence formulas (`0.65 + |slope|*50` etc.) are uncalibrated constants; the module is a fixed decision tree with no learned parameters, despite "ML Engine" naming in `DEC-2026-029`.
- **F13 (M)** `ml_engine/feedback_loop.py:143-168` — `adapt_parameters()` is not idempotent: every call ratchets `min_trend_confidence`/`atr_stop_multiplier` again. Diagnosis thresholds are magic numbers. No caller outside tests.
- **F14 (M)** `indicators/tv_indicators.py:76-94` — `_rma` fallback for `len(values) < length` fills **every** bar with the mean of the whole series: lookahead/repainting on short inputs, contradicting the module docstring's non-repainting guarantee. Not exercised by current tests (they use ≥30 bars with period 10).
- **F15 (L)** `tv_indicators.py:106-118` — `_sma` uses expanding mean during warmup, diverging from Pine SMA reference values for the first `length-1` bars. Undocumented.
- **F16 (L)** `tv_indicators.py:268-327` — `calculate_halftrend` computes ATR and `dev` but never uses them (dead code). Initial `trend=0` maps to output `-1`, so the first bar is reported bearish by construction.
- **F17 (L)** `tv_indicators.py:450-481` — Donchian bounds exclude the current bar (Pine includes it). A deliberate non-repainting deviation, but the docstring does not state it.
- **F18 (M)** `indicators/catalog.py` — 37 entries: 9 `VERIFIED_IMPLEMENTED`, 28 `UNVERIFIED_PENDING_AUDIT`. The 9 verified entries map to only 6 functions (Supertrend ×3, SMC ×3, WaveTrend ×2, Squeeze, HalfTrend, Donchian). AlphaTrend (KivancOzbilgic) is marked `VERIFIED_IMPLEMENTED` with `implementation_fn="calculate_supertrend"` — an approximation presented as an implementation.
- **F19 (M)** `strategy_generator.py` — `SPACE` declares 7 families; `generate()` only ever selects `ma`/`breakout`/`mean_reversion`. Non-MA specs are built with `slow=0`, which would raise in `sma()` if executed; safety depends entirely on the `executable` flag. `generate_and_evaluate` imports `validation.*` absolutely — works only with repo root on `sys.path`.

### Validation layer

- **F20 (H)** `config/gates.yaml` is **never loaded by any code** (grep across `src/`, `tests/`, `scripts/`, `validation/`: only `scripts/hash_gates.py` references a gates path). `validation/verdict.py:5` hardcodes `min_trades=30, pf_min=1.0, dd_max=1000.0`, unbound to the pre-registered file. The charter's pre-registered gates are documentation-only; there is no machine enforcement.
- **F21 (H)** Three-way gates-hash drift, verified by direct `sha256sum`:
  - `config/gates.yaml` = `4d268cf5…` (the real gates file)
  - `validation/gates.yaml` = `bd0ea0c5…` (now a one-line deprecated stub)
  - `validation/gates.sha256` = `26413711…` — matches **neither** (stale since DEC-2026-031)
  - `scripts/hash_gates.py` hashes the deprecated stub, i.e. the tooling updates the wrong target. `DEC-2026-032` promised single-source unification "next cycle"; not done. No CI step verifies the stored hash.
- **F22 (H)** No DSR, PBO, or block-bootstrap implementation exists in the repo (terms appear only in docs/`gates.yaml`). The `DEC-2026-031` numbers (PBO=0.729, DSR=0.0071) therefore cannot be reproduced from committed code; evidence JSON exists, generator code does not. Reproducibility status: `NOT_VERIFIED`.
- **F23 (M)** `validation/ledger.py:18-26` — `append()` loads the entire ledger file on every call (O(n²) growth), no locking. Tests append to the tracked `docs/evidence/a4_ledger.jsonl` (observed during this audit; churn restored). Test isolation defect: test runs dirty the tree.
- **F24** Locked preregistration `validation/prereg/gap_sensitivity.md` (DEC-2026-027): `data_corrected_sha256 = TBD`; the locked comparison has never been executed. Correctly recorded as pending; still pending.
- **F25 (L)** `config/risk.yaml` has zero code consumers (grep: no hits in `src/tests/scripts/validation`). Dead config.

### UI (`src/xauusd_research/ui/server.py`)

- **F26 (pass, with note)** Loopback default bind, `SAFE_TOKEN` dataset restriction, `config/*.json`-only profiles, 8 KB body cap, traversal rejection — all present and test-covered (`test_ui_runs.py`: 400 on `../`, absolute Windows path, bad profile; 404s; invalid JSON). Note: loopback-only depends on the caller passing `host="127.0.0.1"`; `create_server` accepts any host. `__main__.py` uses the safe default. Frozen per DEC-2026-024 — acceptable, but `AI_HANDOFF.md` still points at it as next work (F33).

## 4. Test findings

- **F27 (M)** `scripts/quality.py:54` — coverage glob is non-recursive (`src/xauusd_research/*.py`): `ml_engine/`, `indicators/`, `ui/` subpackages are excluded from the coverage denominator. The committed `docs/evidence/coverage.md` (109 tests, 94.92%, 673/709) is stale vs fresh (120 tests, 95.77% top-level). The headline coverage number overstates project coverage by scope exclusion.
- **F28 (M)** Weak numeric assertions in `test_institutional.py`, `test_ml_integration.py`, `test_tv_indicators.py`: mostly length/type/range/membership checks. No reference-value assertions for Supertrend bands, Squeeze/WaveTrend outputs, triple-barrier label correctness, or regime features. Branch coverage exists; numeric correctness against reference implementations is `NOT_VERIFIED`.
- **F29 (M)** No test file for `validation/verdict.py` (`evaluate` boundaries: pf exactly 1.0, pf `None`, dd exactly at limit, trades below minimum) and no direct hash-chain tamper test for `ledger.py` (exercised only indirectly via A4 pipeline counts).
- **F30 (pass)** Core pipeline tests are genuinely strong: schema edge cases, DST gap/ambiguity, next-bar execution prices, batch/stream parity incl. costs and trend filter, fatal-data CLI rejection, determinism byte-equality.
- **F31** `test_ui.py::test_quality` asserts `rows > 3,000,000` against the committed `data_audit.json` — passes, but couples the UI test to one specific dataset audit artifact.
- **F32** `test_a4_pipeline.py` fixture fallback (this branch) is honestly documented in-file: 20k-candle market-data behavior remains `NOT_VERIFIED` in CI. No skip was used.

## 5. Data, scripts, hygiene

- **F33 (M)** `data/` in a fresh checkout contains only `.gitkeep`. Every dataset number in the docs (3,489,359 rows, spread median 30, candidate results) references files absent from the repo. `scripts/sweep.py`, `sweep3.py`, `run_full.py` hardcode `data/XAUUSD_M1_201610030100_202610092354.csv` and cannot run from a clone. `run_full.py` is additionally Windows-only (`ctypes.windll.psapi`) and fails on Linux.
- **F34 (pass)** Hygiene guards work: 0 tracked violations (167 files), 0 mojibake, legacy transfer verification 14/14 OK. `.gitignore` correctly excludes `data/*` and `artifacts/*` with `.gitkeep` exceptions.
- **F35** `ISSUE-2026-0016` (two ~18 MB blobs in git history) remains OPEN and correctly requires explicit user authorization for a history rewrite. Unchanged by this audit.

## 6. Documentation drift (docs vs code/reality)

- **F36 (H)** `vault/STATUS.md` is stale: stage "A-1", 34 tests, 99.69% coverage, dated 2026-10-25. Reality: 120 Guardian tests (227 full suite at remote head), stage per Charter V3 is A2.5. `AGENTS.md` requires updating `vault/STATUS.md` on stage change; not done.
- **F37 (M)** `docs/AI_HANDOFF.md` and `docs/ROADMAP.md` still direct next work toward A2.3/A3 in places, conflicting with Charter V3 + DEC-2026-024/025 (A2.2 frozen, A2.5 priority).
- **F38 (M)** `docs/OPEN_ISSUES.md` `ISSUE-2026-0012` states `.github/workflows/gov-drift.yml` is active and green on `main`. That file was removed on this branch (`602d1f8`, dead-code cleanup) and this audit did not verify its state on `main`. Claim status: `NOT_VERIFIED` from this branch — must be checked against `main` directly.
- **F39 (L)** Decision numbering: `DEC-2026-030` does not exist (029 → 031). `DEC-2026-027` states DEC-2026-026 does not exist in this ratus: `NOT_VERIFIED` from this branch — must be checked against `main` directly.
- **F39 (L)** Decision numbering: `DEC-2026-030` does not exist (029 → 031). `DEC-2026-027` states DEC-2026-026 does not exist in this repo; the ID appears in log text only as a reference. `DEC-2026-025`'s own integrity note records references to files that were absent (203 tests, PR-A2.5-01/02) — honestly recorded, but those dangling claims were never retro-corrected in the older documents that cite them.
- **F40 (pass, recorded honestly in DEC)** `DEC-2026-031` records that the A3 preregistration file was written **after** grid execution: A3 statistics are exploratory, not confirmatory. `DEC-2026-032` corrected M=2 → M=1 and returned PBO to `INACTIVE_M_LESS_THAN_2`; DSR remains `ACTIVE` at N=23. Both files (`config/gates.yaml`) reflect this correctly.
- **F41 (M)** Committed `docs/evidence/coverage.md` is stale (F27). Figures in `DEC-2026-028/029` (109 tests, 94.92%) were accurate when written and are now superseded; acceptable as history, but `CURRENT_STATE.md` is the only document that tracks current numbers — and it stops at 2026-10-28.
- **F42** Candidate strategy evidence (`MA 100/400 + trend 500`, full-cost +1,107.15 USD, PF 1.0735, DD 768.71; sanity check +1,712.62) is in-sample/provisional. Status `DEFERRED_NO_VALID_OOS` is correctly maintained everywhere. No profitability claim is made in code or docs. PASS on honesty; strategy approval remains blocked on valid OOS (R4).
- **F43** `ISSUE-2026-0010` close condition includes "M1 data after 2026-10-09". As of today (2026-12-30) such data exists in the world; the condition is satisfiable in principle. Provenance (`ISSUE-2026-0002`, OPEN) is still required before use.

## 7. What remains for project delivery

Ordered by dependency. Items R1–R3 are the Charter V3 A2.5 delivery definition and block everything downstream.

| # | Work | Evidence / anchor |
|---|---|---|
| R1 | **Implement the A2.5 statistical layer in code**: DSR, PBO, block-bootstrap CI; load `config/gates.yaml` at runtime and bind `validation/verdict.py` defaults to it; delete the deprecated stub properly; regenerate `validation/gates.sha256` against the single source; add a CI step that fails on hash mismatch. | F20, F21, F22; Charter V3 A2.5; DEC-2026-025/032 |
| R2 | **Make DEC-2026-031 reproducible or retract to NOT_VERIFIED**: commit the A3 grid/statistics generator code that produced `a3_stats.json`, or annotate the DEC + evidence as non-reproducible. Any confirmatory rerun requires a preregistration written *before* execution (the 031 deviation must not repeat). | F22, F40 |
| R3 | **Ledger hardening + tests**: injectable ledger path (tests write to tmp, never the tracked evidence file), append without full reload or document the scale limit, hash-chain tamper test, `verdict.evaluate` boundary tests. | F23, F29 |
| R4 | **Valid OOS data**: source post-2026-10-09 M1 or 2008–2015 M1 with provenance/license satisfied (`ISSUE-2026-0002`); execute under pre-registered criteria (DEC-2026-015); respect the ≤3-attempts rule (`DATA_2008_2015_RECOVERY`, attempt 1 used). Candidate remains `DEFERRED_NO_VALID_OOS` until then. | F43; ISSUE-2026-0010 |
| R5 | **Execute the locked gap-sensitivity preregistration** (DEC-2026-027) once a corrected dataset exists; `data_corrected_sha256` is still TBD. No rule changes permitted without a new DEC. | F24 |
| R6 | **Broker premise verification**: independent confirmation of server timezone/DST behavior (`ISSUE-2026-0006`); recorded decision on volume source given 93% zero `VOL` (`ISSUE-2026-0007`). | F3 |
| R7 | **Real cost model**: variable spread / tick data, measured slippage and swap replacing fixed-point assumptions (`ISSUE-2026-0001` limitation); bind the `verified` flag to a provenance record instead of self-declaration. | F8 |
| R8 | **Code defect fixes**: F1 silent row skip → error or counted issue; F14 `_rma` short-series lookahead; F5 trend-filter warmup fail-open (fix or document + test); F13 `adapt_parameters` idempotence; F16 dead code in HalfTrend; F12 regime warmup defaults → explicit unknown state. | F1, F5, F12–F16 |
| R9 | **Research-module disposition**: either wire `regime/meta_labeling/fracdiff/ml_engine/tv_indicators` into the evaluated pipeline behind A2.5 with numeric reference-value tests (F28), or explicitly mark them experimental/not-in-pipeline in docs. Fix catalog semantics: AlphaTrend must not be `VERIFIED_IMPLEMENTED` via a different indicator's function (F18). | F10–F19, F28 |
| R10 | **Script portability + honest coverage**: recursive coverage in `quality.py` including subpackages; regenerate `coverage.md`; parameterize hardcoded data paths in sweep scripts; make `run_full.py` memory measurement cross-platform or mark Windows-only in its docstring. | F27, F33 |
| R11 | **Documentation sync**: rewrite `vault/STATUS.md` to current stage/counts; correct `AI_HANDOFF.md`/`ROADMAP.md` next-step to A2.5; verify `gov-drift.yml` claim against `main` and fix `ISSUE-2026-0012` accordingly; note the DEC-2026-030 numbering gap. | F36–F39, F41 |
| R12 | **User-only decisions pending**: `ISSUE-2026-0016` history-blob rewrite authorization (force-push; explicit approval required). PR #47 merge decision after user review (no merge performed or requested by this audit). | F35 |

EA/PR #47 context for completeness (not Guardian delivery, recorded because the same branch carries both): fast-forward local to `df9857c` before any further work; confirm CI run `52801075882` result on GitHub (log fetch was EOF in this audit — exact historical failure text `NOT_VERIFIED`); one stale changelog line ("OrderCheck: فقط DONE") was previously noted on remote and should be confirmed fixed during user review. Statuses remain `NOT_VERIFIED` / `BLOCKED` / `NOT_READY`.

## 8. Summary verdicts

| Area | Status | Basis |
|---|---|---|
| Core pipeline correctness (load → validate → backtest → report) | PASS | 120/120 Guardian tests fresh; parity PASS |
| Batch/stream equivalence | PASS | tests + `check_parity.py` |
| Repo hygiene / encoding / legacy integrity | PASS | 0 violations; 14/14 transfer files |
| Pre-registered gates enforcement (A2.5) | **FAIL** | gates.yaml never loaded; verdict defaults unbound (F20) |
| Gates hash integrity | **FAIL** | stored hash matches neither file (F21) |
| DSR/PBO statistics | **NOT_VERIFIED** | no implementation in repo (F22) |
| Numeric correctness of research/indicator modules | **NOT_VERIFIED** | range/type assertions only (F28) |
| Strategy approval (candidate MA 100/400) | **BLOCKED** | no valid OOS; `DEFERRED_NO_VALID_OOS` (F42, R4) |
| Broker timezone/DST premise | **NOT_VERIFIED** | ISSUE-2026-0006 OPEN (F3) |
| Dataset provenance/license | **BLOCKED** | ISSUE-2026-0002 OPEN |
| Documentation currency | **FAIL** | `vault/STATUS.md` stale since stage A-1 (F36) |
| UI (A2.2, frozen) | PASS (frozen) | tests green; no further development per DEC-2026-024 |

- **F44 (H, Research scope; reviewer-discovered, verified here)** Preregistration integrity breach: `validation/prereg/gap_sensitivity.sha256` contains `0bfb71eb…` but the actual SHA-256 of `gap_sensitivity.md` is `68b25651…` — verified identical on the working tree and on `delivery/guardian-audit-20261229`. The document is marked LOCKED (DEC-2026-027). The sidecar must **not** be silently regenerated; a formal decision must state whether the prior registration is invalid, superseded, or replaced by a fresh preregistration. Until then the locked comparison (R5) has no trustworthy baseline.

---

## Part II — Guardian proper (`ایجنت/xauusd-guardian/`, delivery branch) — line-by-line audit complete @ `973901e`

Basis: read-only `git archive` of `origin/delivery/guardian-audit-20261229` @ `973901e` (2026-12-29 23:42 +0330), subtree `ایجنت/xauusd-guardian`, extracted outside the working tree. No branch switch, no writes to Guardian files, no merge toward `main` (diverged: 1148 ahead / 1 behind). The extract was verified byte-identical to the git tree @ `973901e` (471 tracked files; 0 tracked files missing on disk; the 152 extra files present only in the sandbox copy are `__pycache__`/`.pytest_cache` artifacts of this audit's own Linux test re-run and are excluded from every count). The `.md` count is 128 tracked files (an earlier count of 129 had included a generated `.pytest_cache/README.md`).

### Inventory (verified by count)

471 files: 162 `.py`, 128 `.md`, 72 `.txt`, 32 `.sha256`, 31 `.json`, 29 `.log`, 7 `.sql`, 3 extensionless, 2 `.pine`, 2 `.toml`, 2 `.lock`, 1 `.patch`. `src/` 57 files / 10,754 LOC (`guardian`: adapters, application, audit, config, contracts, domain incl. 12 indicator helpers, firewall incl. kill-switch/IPC/worker/supervisor, storage, monitoring, reporting, observability). `tests/` 78 `.py` files / 14,444 LOC. `scripts/` 27 files incl. the `phase12_*` family (gate, boundary, manifest, records, risk_contract, capital_management, event_ledger, exposure_reconciliation, account_snapshot_contract). `evidence/` 140 files, `docs/` 40, `migrations/` 7 SQL, `approvals/` 8, `HANDOFF/` 26, `reports/` 25.

### Three-document reconciliation (read this pass)

- **`PROJECT_STATE.md`** (799 lines, updated 2026-12-29): Phases 0–11 ACCEPTED with per-phase independent-Inspector evidence (exact SHAs, workflow run IDs, artifact digests). Phase 12 row: `TECHNICAL PASS — OWNER AUTHORIZATION / MARKET-DATA RANKING BLOCKED`; header line 3: "Phase 12 remains blocked"; `EXECUTION_AUTHORITY = NONE`; A-04 NOT GRANTED; numeric hybrid risk policy NOT APPROVED; historical A-09 unusable as authorization; D-003 pending. D-060/D-064/D-066/D-067/D-070 recorded as implementation candidates with Guardian CI PASS and independent Inspector acceptance pending (see test evidence below). D-069 records the PR #41 trust-boundary defect as BLOCKED.
- **`PROJECT_COMPLETION_PLAN.md`** (107 lines, updated 2026-12-03 — 26 days older than STATE): TECHNICAL PASS claim is bound to older baseline `93dc01e…` (run `47120225688`, 266/266) and itself states fresh CI + Inspector on the new head are required before acceptance claims. The two documents therefore describe different baselines; both deny execution authority (A-04 NOT GRANTED, policy NOT APPROVED, DEMO NOT AUTHORIZED, LIVE FORBIDDEN). Terminology must be synced to one SHA (G-R6).
- **`PHASE12_TRUSTED_INSPECTOR_ATTESTATION_CONTRACT.md`** (68 lines): `DESIGN BASELINE ONLY · NOT IMPLEMENTED · NOT AN EXECUTION AUTHORIZATION`. Positive Inspector path does not exist; `INSPECTOR_PASS_MISSING` must remain a blocker; current verdict BLOCKED is correct.

### Code-level verifications performed (delivery @ `973901e`)

- `scripts/phase12_gate.py:218-227` — `inspector_pass()` unconditionally `return False` with fail-closed docstring. Matches the contract exactly. ✔
- No `order_send` / `order_check` calls anywhere under `src/` (grep: zero call sites; only a prohibiting docstring in `adapters/mt5_market.py:7`). `MetaTrader5` is confined to adapters (`mt5_readonly.py`, `mt5_market.py` via `importlib`), with a boundary test cited at `tests/security/test_boundaries.py`. `account_info()` use is identity-only; the string `leverage` appears only in a prohibiting docstring (`mt5_readonly.py:136`) — the A-04 scope correction appears present at this SHA. **Subsequently confirmed by the full `src/` line-read (this pass):** MetaTrader5 remains confined to the adapters, `account_info()` reads identity fields only with no balance/equity/margin access anywhere in `src/`, and the boundary tests recorded in Windows CI (`test_no_forbidden_trade_calls_anywhere`, `test_guardian_source_has_no_order_api_calls`, `test_metatrader5_import_is_confined_to_adapters`) pass in the retained logs. `EXECUTION_AUTHORITY = NONE` is consistent at code level. ✔
- **D-069 (self-recorded, recorded here as confirmed-by-source-reading of STATE):** the PR #41 trusted-inspector script imports candidate `kill_switch.py` into the same Python process — separate directories provide no OS identity/ACL isolation, so candidate code can tamper with the inspector process. Status BLOCKED; remediation report exists (`reports/INSPECTOR_TRUST_BOUNDARY_FOLLOWUP_2026-12-29.md`, line-read this pass: the PR #41 script `exec()`s candidate `kill_switch.py` in-process, the workflow is `workflow_dispatch`-only with no run for the delivery SHA, and its two checks are the root A2.5 matrix — not a Guardian F5 acceptance); root `.github` changes require explicit owner approval. Not fixed at this SHA. (The root `.github` script itself was not re-read in this pass; it is characterized via the followup report.)

### Test evidence

- **Recorded (PROJECT_STATE, Windows CPython 3.11.8 Guardian CI):** D-060 run `52580369903` SUCCESS, 1,261 tests (exact commit `2aa8a11…`); D-064 run `52581419418` SUCCESS, 1,262; D-066/D-067 run `52582537594` SUCCESS, 1,265; D-070 run `52603263785` SUCCESS with numeric full-suite count explicitly `NOT_VERIFIED` (log retained no pytest summary; focused 25/25 only). Independent F5 Inspector acceptance and Phase 8 re-acceptance remain **pending** for D-060/064/066/070. Honest recorded limitation: total durable-write failure remains possible — no global persistence guarantee is claimed.
- **Fresh local re-run (this audit, Linux, extracted copy):** full collection is BLOCKED by two Windows-only test files (`tests/unit/test_firewall_worker.py`, `tests/unit/test_worker_supervisor.py`) importing `PROCESS_INFORMATION`, which is defined only under Windows in `src/guardian/firewall/worker_security.py:70`. This is a platform-portability limitation of the test suite, not evidence against the Windows CI results. Excluding those two files: **1,189 tests passed, 0 failed, exit 0**. The local count must not be conflated with the Windows CI count (1,265) — different environment, two files excluded.
- ML v2 / Second Brain: recorded in STATE as separate, unmerged research prototypes (PR #5/#6), **not** connected to Guardian `integration.py`/`SignalService`, with self-recorded defects (unpurged DNN validation, unverified joblib artifact loading, non-idempotent feedback adaptation). Schema v0.1 DESIGN ONLY. Out of Guardian production scope; listed here so the separation stays explicit.

### Integrity verification (executed this pass, read-only)

All checks ran against the extract verified byte-identical to the git tree @ `973901e`:

- **Evidence sidecars (30 `*.sha256` under `evidence/`):** 11 verify against the raw file bytes; 18 verify only against the CRLF reconstruction of the LF git blob — the digests were computed over Windows checkouts (CRLF, some with BOM) and do not match the committed LF bytes directly. **1 does not verify under raw/LF/CRLF/BOM variants:** `evidence/phase3-bom-correction-20261119T212414Z.txt` (stored `99762d78…`; the same digest is repeated in `evidence/phase3-blockers-20261119T212810Z.txt`, so it was consistently recorded but does not authenticate the current bytes — the file changed after hashing, or it was hashed under an undocumented transform). → **G-F2 (L)**.
- **`HANDOFF/MANIFEST.sha256` (21 entries):** 17/21 verify raw; 4 are stale — `00_READ_ME_FIRST.md`, `01_STATE_SNAPSHOT.md`, `02_ROADMAP.md`, `artifacts/PHASE3-FINAL-HANDOFF.md`. Each was edited after the manifest was generated (00 reconciled 2026-12-29; 01 superseded banner; 02 reconciled 2026-11-21; PHASE3-FINAL-HANDOFF withdrawn-status banner 2026-11-20) without regenerating it. The current git-blob hashes equal the extract hashes, so the files — not the extract — drifted from the manifest. → **G-F1 (L)** (regenerate the manifest or record the drift; fold into G-R6).
- **`evidence/phase12/risk-manifest.json`:** all 38 artifact hashes verify under LF normalization, and its own sidecar verifies raw. ✔
- **`docs/validation/SHA256SUMS.txt` (31 entries):** 18 raw + 13 CRLF-reconstruction; 0 mismatches under either convention. ✔

Convention note: digests in this subtree were computed over Windows CRLF working copies and/or LF-normalized content (`phase12_manifest.py` normalizes explicitly). A verifier that does not normalize line endings will report false mismatches on 31 of the 61 digests checked here. G-F2 is the sole digest that matches no convention.

### Guardian verdicts

| Area | Status | Basis |
|---|---|---|
| Execution authority | NONE — enforced | `inspector_pass()` False; no order APIs; MetaTrader5 adapter-confined |
| Phase 12 engineering baseline | TECHNICAL PASS (recorded) | Inspector PASS on candidate `266e4e45…` per STATE row; current-head attestation not rerun |
| Phase 12 authorization (A-04 / numeric policy / attestation positive path) | **BLOCKED** | A-04 not granted; policy unapproved; contract is DESIGN BASELINE ONLY |
| D-060/064/066/067/070 acceptance currency | **PARTIAL** | CI PASS recorded; independent F5 Inspector + Phase 8 re-acceptance pending; D-070 count NOT_VERIFIED |
| Inspector trust boundary (PR #41 design) | **BLOCKED** | same-process import of candidate code (D-069) |
| Merge readiness delivery → `main` | **BLOCKED** | diverged 1148/1; needs its own integration plan; no merge attempted |
| Line-by-line source audit | COMPLETE @ `973901e` | coverage statement below |
| Evidence digest integrity | PARTIAL | sidecars + `SHA256SUMS.txt`: 60/61 verify after line-ending normalization; phase12 risk-manifest 38/38 + own sidecar ✔; exceptions G-F1, G-F2 |

**Coverage statement (final for @ `973901e`).** Every one of the 471 tracked files in the subtree was read line-by-line in this pass, by category: `src/` 57/57 files (10,754 LOC); `tests/` 78 `.py` files incl. `conftest.py`, `phase12_support.py` and the 2 `collect_ignore`d research modules, plus the JSON fixture (14,444 LOC); `scripts/` 27/27 (5,601 LOC); `migrations/` 5 forward + 2 rollback SQL; `approvals/` 7 records + README; all 128 `.md` files (incl. `DECISIONS_LOG.md` D-001–D-070 complete, `PROJECT_STATE.md` complete lines 1–799, the validation mission/report, and the Phase-2 audit reports); `evidence/` 111 content files (`.txt`/`.json`/`.md`), with two stated reading-method exceptions — the four `phase3-S6-*` files were read in overlapping segments (head/tail/middle) rather than single linear passes, the embedded demo script being identical across versions, and `docs/validation/logs/baseline_pytest_full.log` (1,874 lines) was read by progress-line count recomputation (1,138 dots / 43 F / 8 E, matching the report's derived counts), full section inventory, error-detail sampling and the complete FAILED/ERROR summary, its 38 near-identical migration-failure bodies section-scanned rather than read verbatim each (the other 12 `.err.log` files are 0 bytes, verified by size; all remaining logs read in full); `data/metadata/` 3/3 JSON; `HANDOFF/EVIDENCE_MANIFEST.json` + `MANIFEST.sha256`; `configs/config.toml`, `pyproject.toml`, `requirements.lock`, `requirements-hashed.lock`, `WHEELHOUSE.sha256`, `.gitignore`; both Pine sources (`diy_custom_strategy_builder_zp_v1.pine`, 4,468 lines read in full, and `candles_legacy.pine`); `.work/guardian-completion/defect-patches.patch`. The 30 evidence sidecars and both manifest files were verified computationally (see Integrity verification). **Excluded, with reason:** 152 files generated inside the audit sandbox itself (`__pycache__`, `.pytest_cache` from the Linux re-run; none tracked @ `973901e`). **Outside this pass's scope:** root `.github/` (characterized via the D-069 followup report, not re-read), branches other than delivery @ `973901e` (the ML v2 branch was read separately as an unmerged prototype, PR #5), the gitignored 214 MB M1 CSV (characterized via its validation/provenance JSONs), and any live MT5/terminal behavior. No Guardian completeness claim is made beyond this pinned subtree @ this SHA.

### Guardian remaining work

- **G-R1** ~~Complete the line-by-line pass over `src/` + `tests/` on a pinned SHA; record findings with file:line as done for Research.~~ **DONE (line-read) 2026-12-30** @ `973901e` — see the coverage statement. Guardian findings are recorded above at summary granularity (blockers, D-069, G-F1/G-F2); itemizing every Guardian `src/`/`tests/` observation at the file:line granularity applied to Research in Part I remains available as follow-up work if required.
- **G-R2** Independent F5 Inspector acceptance + Phase 8 re-acceptance for D-060/064/066/067/070 on exact heads; obtain a numeric test count for D-070.
- **G-R3** Implement the attestation positive path only per the contract (signed provenance, anti-replay, adversarial tests); until then `inspector_pass()` stays False. Fix the D-069 same-process trust boundary (separate OS identity) — requires owner approval for root `.github` changes.
- **G-R4** Owner-only decisions: A-04 grant, numeric hybrid risk policy values, D-003. No account reads before A-04.
- **G-R5** Disposition of the total-persistence-failure limitation (documented residual vs engineering fix) in a DEC.
- **G-R6** Sync `PROJECT_COMPLETION_PLAN.md` (2026-12-03) and `PROJECT_STATE.md` (2026-12-29) to a single SHA and unified Phase 12 wording.
- **G-R7** Integration plan delivery → `main` for a diverged branch (1148/1): strategy, conflict policy for `ایجنت/` and root files, exact-head re-verification after any merge. No history rewrite without explicit authorization.
- **G-R8** (optional, portability) Make the two Windows-only test files collect cleanly on Linux (skip with platform guard) so non-Windows environments can run the full suite; Windows CI remains authoritative.

---

## Part III — Verification of an external analysis (PR #38–#42 claims), executed 2026-12-30

An external Persian-language analysis of PRs #38–#42 was supplied for review. Every checkable claim was verified against GitHub (`gh`, 2026-12-30) and the named branch heads. Verdicts: **CONFIRMED** (matches named branch @ SHA), **SCOPE** (true only on an unmerged PR head, mispresented as repo state), **STALE/INCOMPLETE** (superseded or missing later state), **UNVERIFIED** (not checked / author-reported only).

| # | Claim in the analysis | Verdict (evidence) |
|---|---|---|
| C1 | Repo = auditable research system; hard rules: never commit market CSV/TSV, secrets, files >5 MB | **CONFIRMED.** Hygiene verified Part I (167 tracked/0 on this branch); Guardian `build_release_manifest.py` refuses >5 MiB tracked files; Guardian `.gitignore` excludes `data/*.sqlite3`. |
| C2 | PR #38 "brings the full Guardian project to `main`" | **SCOPE/STALE.** PR #38 is **OPEN, unmerged** (head `arena/2dba1a42…` @ `6cb17dd…`, base `main`); `main` still has only `PHASE6_PLAN.md` of Guardian. A second, diverged Guardian line also exists: `delivery/guardian-audit-20261229` (1148/1 vs `main`) — omitted entirely by the analysis. |
| C3 | PR #38 validation: root 120 passed, nested 379 passed, doc-drift 0, encoding 0, compileall OK, hash-locked pip 8 wheels | **Numbers = PR-body author claims** (both "120 passed"/"379 passed" strings present in the PR #38 body). **CI on the head is green today** (verified 2026-12-30: `drift-check`, `test`, `test (3.10)`, `test (3.12)` pass, runs `49143719647/51/723`). Numeric counts were **not re-run** by this audit. Scope = PR #38 head only. |
| C4 | PR #38 fixes: redaction gaps, strict fail-closed config, EMA import/loop hygiene, DST-safe UTC-year, `pygments` pin, `guardian-ci.yml` (read perms, concurrency, dispatch, `--require-hashes`) | **Partially CONFIRMED:** `guardian-ci.yml` on the head verified for `permissions: contents: read`, `workflow_dispatch`, `concurrency`, `windows-latest` (lines 1–25). The remaining fix list is author-reported (PR body/commit subjects), not independently re-executed. |
| C5 | `.github/skills/`: `guardian-verify`, `guardian-fail-closed`, `research-memory` | **CONFIRMED** on PR #38 head (3 `SKILL.md` files listed). Absent on this branch/`main` (scope). |
| C6 | PR #39 (6 commits): `quality.py` whole-package (rglob) + thread tracing; UI hardening; verdict pinned to gates; `run_validation.py` + fail-closed `gap_sensitivity.py`; CI coverage + `hash_gates --check`; Donchian family; `risk.yaml` wired. Root 200 passed, coverage 94.12% (2448/2601) | **CONFIRMED on PR #39 head @ `2d7d6fac…`** where checked: `scripts/quality.py:59` uses `rglob("*.py")` over the whole package ✔; `validation/gates.sha256` = `0f7d6e81…` **equals** SHA-256 of `config/gates.yaml` ✔; `validation/verdict.py:18-23` loads thresholds from `config/gates.yaml` via `load_gates` ✔. Numbers (200 passed / 94.12% / 2448/2601) are PR-body author claims; **CI on the head is all-green today** (drift, research-ci, 3.10, 3.12, linux, windows). Individual commit SHAs (`2b4780e`…) not separately verified. **Scope warning:** F20/F21/F27 in Part I describe *this* branch lineage (and F21 also delivery: `gates.sha256`=`26413711…` vs `config/gates.yaml`=`4d268cf5…`, verified @ `973901e`) — PR #39 fixes them **on its unmerged head only**. |
| C7 | `ISSUE-2026-0017`: no real market data → grid BLOCKED; `data_audit.json` keeps Windows path; `ml_engine` unwired | **CONFIRMED for PR #39 head:** `docs/OPEN_ISSUES.md:22` lists ISSUE-2026-0017 BLOCKED (real `data/sample_300k.tsv` / `XAUUSD_M1_*.csv` absent from workspace). No such issue on this branch (grep empty). |
| C8 | PR #40 (Draft): verified defect (persistence test started from missing file; failed `os.replace` leaves prior CLEAR readable); sidecar-first design; candidates `099e666`/`da5950a`/`29a7f6a` failed for fixture/newline reasons; no independent F5 inspection; no Phase-5 re-acceptance/DEMO claim | **CONFIRMED in substance:** defect + design match the in-repo F5 remediation docs (line-read ✔). `29a7f6a` ("cover failed CLEAR marker commit…") and `e376c42` ("write canonical bytes without Windows newline translation") verified in PR #40's log; `099e666`/`da5950a` not in the last 8 commits (deeper/other heads — **partially verified**). Head is now `b7672d9…` (newer than the analysis). **CI on the head is all-green today** (incl. `readiness-fixtures`) — but it remains Draft with **no independent F5 acceptance** ✔ analysis correct. Omission: base is `fix/guardian-f01-f06-remediation-20261215`, not `main`. |
| C9 | PR #41 (Draft): exact-SHA dispatch workflow from default branch; separate candidate checkout; probe code from workflow revision; read-only, no secrets, Windows/3.11.8, JSON upload; **admitted**: same job context, no OS isolation, no crypto attestation, not yet run against the current F5 candidate | **CONFIRMED, and D-069 re-confirmed at the actual head** (`2ff93a7…`): workflow is `workflow_dispatch`-only with required exact-SHA input, `contents: read`, freeze outputs ✔; `f5_trusted_inspector.py:34-37` loads candidate `kill_switch.py` via `importlib` + `exec_module` **in-process** ✔; helper digest-pinned (`:158`). It creates no independent acceptance — analysis correct. Note the followup doc's recorded PR #41 head (`34c87fc…`) differs from today's actual head (`2ff93a7…`). |
| C10 | PR #42: downloadable Windows broker-diagnostics ZIP, SHA-256 `a20447ab…`, built with no broker/trading connection | **Hash CONFIRMED exactly:** blob `broker-diagnostics-windows.zip` (7,817 B) hashes to `a20447ab464a823e345fd745c312621b2248f268472f1ec68ef8d4f1d577ba71` ✔. **Addition the analysis missed: PR #42's CI is currently FAILING** on head `86d7f02…` (`test (3.10)`/`(3.12)` fail, run `50356268828`); failure cause `NOT_VERIFIED` (summary only). The ZIP itself being read-only-packaged is consistent with PR #42 adding 0 text lines (binary only). |
| C11 | Strengths table: "379+200 tests, 94–95% coverage, hygiene 419/0, drift/hash gates" as repo facts | **SCOPE ERROR.** Those are unmerged-PR-head, author-reported figures. On this branch + delivery: root Research = **120 tests**; coverage scope is **top-level modules only** (F27); hygiene = **167 tracked/0**; gates hash drift **present** (F21). The analysis systematically presents PR-head state as `main` state. |
| C12 | "Zero real market data; no MT5 connection; no DEMO execution" (whole project) | **OVERBROAD.** True for root Research `data/` in a fresh clone (`.gitkeep` only, F33) and for execution authority (none anywhere). But Guardian (delivery) contains read-only MT5 adapters and recorded real DEMO-market collections, plus a 214,692,947-byte broker M1 export on the owner's machine (gitignored; SHA-256 `e539f777…`, characterized in `data/metadata/xauusd_m1_2016_2026.json`). Correct statement: *no committed market data and no valid candidate OOS — grid/strategy validation blocked; data exists locally, uncommitted, with unverified timezone provenance.* |
| C13 | Omissions | The analysis (snapshot ≈2026-12-17/18) predates and omits: the **delivery branch** and its Dec-29 state (D-060/D-064/D-066/D-067/D-070 CI PASS, Phase 12 blockers — see the G-R2 record `docs/GUARDIAN_D060_D070_ACCEPTANCE_RECORD.md`); **20+ other open PRs** (#43–#47 incl. this branch's PR #47, drafts #37 Phase-12 trust boundary, #27 Phase-9 audit, #16–#26 phase PRs — verified open 2026-12-30); F44 (prereg sidecar mismatch on this lineage); the ML v2 prototype branch; the EA package. Its "379 nested tests" is also superseded on delivery by 1,265 CI tests (D-066/D-067). |

**Net assessment of the external analysis:** directionally sound and honest about PR #40/#41 limits (independently re-confirmed here, including the exact PR #42 ZIP hash), but **not safe to quote as repo state**: every strength number is scoped to an unmerged PR head, the delivery lineage and the 2026-12-29 state are missing, and "no real data / no MT5" is overbroad for Guardian. Its practical recommendations (don't merge PR #40 before CI + independent inspection; harden PR #41 with OS isolation + attestation before using it as an acceptance gate) **agree with this audit's blockers** and stand.

**Execution note (2026-12-30):** everything in G-R2 that does not require owner authority or false independence was executed — this Part III verification, the standalone G-R2 acceptance record (`docs/GUARDIAN_D060_D070_ACCEPTANCE_RECORD.md`), and publication of both to this branch. What remains genuinely open and **cannot** be executed by this audit: independent F5/Phase-8 acceptance of D-060…D-070 (requires an Inspector independent of the authors — and PR #41's workflow cannot provide it until D-069 is fixed), the attestation positive path, owner decisions (A-04, numeric policy, D-003), real OOS data + preregistered execution, and every merge decision.

---

## Part IV — Verification of an external "ML does not exist" analysis, executed 2026-12-30

A second external analysis concluded that the ML section "effectively does not exist" / is a deliberately disabled dangling module, citing PR #39's "unwired" note, the stdlib-only dependency set, and the absence of numpy/pandas/sklearn and model files. Verified against this branch @ `1bc21a0`, PR #39 head @ `2d7d6fac…`, the delivery Guardian subtree @ `973901e`, and branch `feat/ml-v2-geometry-features-dnn` @ `5bb82d7` (PR #5, OPEN). Verdict: **the practical conclusion is correct; the literal existence claim is false.**

| # | Claim | Verdict (evidence) |
|---|---|---|
| M1 | "`ml_engine/indicators/regime` remain unwired pending a new prereg with real data" (PR #39 'deliberately left open') | **CONFIRMED verbatim** — PR #39 body, line 26 (via `gh pr view 39`). It is a PR-body statement, not a code/test artifact. Consistent with ISSUE-2026-0017 (PR #39 head `docs/OPEN_ISSUES.md:22`, BLOCKED: no real `data/sample_300k.tsv`/`XAUUSD_M1_*.csv` in workspace). |
| M2 | Core `src/xauusd_research/` has no ML; only mention is the unwired note | **FALSE as stated.** Identical on this branch and the PR #39 head: `ml_engine/regime_tree.py` (164 LOC), `ml_engine/feedback_loop.py` (168 LOC), `ml_engine/__init__.py` (12 LOC), plus top-level `meta_labeling.py` (57 LOC, triple-barrier), `fracdiff.py` (26 LOC), `regime.py` (30 LOC) — ≈457 LOC of ML-named code, created by DEC-2026-028 (`docs/DECISION_LOG.md:111,127`), with evidence doc `docs/evidence/tv_indicators_ml_feedback.md` (DEC-2026-029). Absence from the README MVP-1 pipeline list proves only that it is not part of the evaluated pipeline — which M1 already says. |
| M3 | ML code exists but is wired into nothing | **CONFIRMED.** Zero imports/calls of `ml_engine`, `meta_labeling`, `fracdiff`, or `regime` in `cli.py`, `backtest.py`, `stream.py`, `report.py`, `strategy_generator.py`; the only pipeline reference is a docstring in `strategies.py:43`. Only callers are the tests: `tests/test_ml_feedback.py` (5 tests), `tests/test_ml_integration.py` (4), `tests/test_institutional.py` (3) — **re-run by this audit 2026-12-30: 12 passed** (shape/classification/persistence assertions; no learned-parameter or predictive-quality check). Cf. finding F13 ("No caller outside tests"). |
| M4 | No ML dependencies; stdlib only; no numpy/pandas/sklearn/xgboost/torch; `requirements.lock` has only test deps | **CONFIRMED for this branch, PR #39 head, and Guardian delivery** (zero `numpy/pandas/sklearn/xgboost/torch/joblib` imports in tracked `src/tests/scripts/validation`; root `pyproject.toml`: `dependencies = []`, description "stdlib only"). **Correction of scope:** on the unmerged ML v2 branch @ `5bb82d7`, `ml_engine/{features_v2,inference,inference_v2,trainer,trainer_v2}.py` import numpy/sklearn/joblib — while its `pyproject.toml` still declares `dependencies = []`, so that branch cannot run from a clean install either (this audit's MLV2-001). |
| M5 | No model files (`.joblib`/`.pkl`), no training loop, no live inference | **CONFIRMED everywhere checked:** zero tracked `.joblib/.pkl/.pickle/.onnx/.pt` files on this branch, the PR #39 head, delivery, or the ML v2 branch. There is nothing to load and no trained artifact at any SHA examined. |
| M6 | The residue is deliberately disabled because fail-closed + prereg gates forbid wiring without real data | **CONFIRMED as the recorded rationale** (M1 + ISSUE-2026-0017 + Part I F33/F44). It is also what the code shows: `regime_tree.py:115-152` is a fixed threshold tree (`shock_vol_threshold`, `trend_slope_threshold`, confidence = uncalibrated constants such as `0.65 + abs(slope)*50`) with **no fit/train/predict and no learned parameters** (finding F12); `feedback_loop.adapt_parameters()` is a heuristic ratchet with no production caller (F13). "ML Engine" is a naming label, not a trained model. |
| M7 | Comparison with external XAUUSD ML bots (XGBoost/HistGradientBoosting, `.joblib` files) proves this repo has no ML | **INVALID evidence (cherry-picked externals).** Two unrelated GitHub repos say nothing about this codebase. The premise "real ML would require at least numpy/pandas" is also false in general — the modules in M2 are pure-stdlib. The correct internal evidence is M3–M6, which is sufficient without the externals. |
| M8 | Omission: the ML v2 prototype branch | The analysis misses that a **separate, unmerged ML v2 line exists**: `feat/ml-v2-geometry-features-dnn` @ `5bb82d7`, PR #5 OPEN, "triple-barrier geometry + strong features + DNN (honest NOT-TRADABLE evidence)" — `features/features_v2/inference/inference_v2/trainer/trainer_v2.py`, self-reported ≈ base-rate accuracy, `NOT-TRADABLE`, with recorded defects MLV2-001…013 (incl. HIGH: joblib load before digest verification; virtual-hash fallback) — line-read in this audit, zero Guardian `src/` integration. It changes nothing about usability: broken dependency declaration (M4), no artifacts (M5), never merged, self-declared not tradable. But "no ML code anywhere in the repo's branches" would be false, and the analysis's blanket wording invites exactly that misreading. |
| M9 | Guardian has no ML either | **CONFIRMED for delivery @ `973901e`** (this audit's full line-read: no `*ml*/*dnn*/*brain*/*model*` files; no numpy/sklearn/joblib imports under `src/guardian`). |

**Corrected statement (replaces "ML بخش وجود ندارد"):** *No trained, evaluable, or wired ML capability exists in this repository at any examined SHA — that part of the analysis is right. But ML-named code does exist: ≈457 LOC of stdlib-only heuristic/label/feature modules (`ml_engine/regime_tree.py`, `feedback_loop.py`, `meta_labeling.py`, `fracdiff.py`, `regime.py`; DEC-2026-028/029) with 12 passing shape-level tests and zero production callers, deliberately unwired pending a preregistration with real data (PR #39 body; ISSUE-2026-0017); plus a separate unmerged ML v2 prototype (PR #5) that imports numpy/sklearn/joblib against an empty dependency declaration, ships no model artifact, and is self-declared NOT-TRADABLE. Guardian production contains no ML at all.* This matches Part I findings F10–F13/F27 and recommendation R9 (wire behind A2.5 with numeric reference-value tests, or mark experimental) — no Part I correction is required; the error was in the external analysis's existence wording, not in this audit.

---

## Part V — Remediation batch executed on this branch, 2026-12-30

Executed under explicit owner instruction ("fix the code on this branch, register it in the repo, do the work properly"). This Part supersedes the *status* of the listed findings only; the original findings above remain as the audit trail. All changes are on branch `arena/76d86df6-ketabkhane-ai-xauusd` (PR #47, still unmerged). Regression evidence: `tests/test_audit_regressions_20261230.py` (23 tests, each class naming its finding).

| Finding | Fix applied | Evidence |
|---|---|---|
| F1 | `schema.iter_candles`: non-blank rows with field count ≠ header now raise `SchemaError` (blank lines still skipped). | `test_short_row_is_fatal_not_skipped`, `test_extra_field_row_is_fatal` |
| F2 | `parse_date`: mixed separators (`2024.01-01`) rejected and pinned by test. | `test_mixed_date_separators_rejected` |
| F4 | `validation.StreamingValidator`: deltas keyed by float seconds, not `int(delta)`. | `test_subsecond_gaps_counted` |
| F5 | Trend warmup fail-closed in both `strategies.signals` and `stream.StreamingBacktester` (identical code paths). | `test_no_bullish_entry_during_trend_warmup`; parity PASS |
| F7 | `tick_value` now used: `net_pnl` values moves in ticks; `from_dict` enforces `tick_value == tick_size × contract_size`, both positive. | `test_inconsistent_tick_value_rejected`; existing cost tests unchanged numerically |
| F8 | `verified=true` now requires `verification_ref="<evidence-id>@sha256:<64-hex>"`; `label` also fails closed for direct construction. All shipped profiles are `verified=false`, unaffected. | `test_verified_requires_provenance_ref`, `test_costs.test_labels` |
| F10 | Triple-barrier: same-bar double touch now counts stop-loss first (conservative); `point_size` is a validated parameter (default 0.01 kept); long-only scope stated in module docstring. | `test_same_bar_both_barriers_counts_as_stop_first`, `test_point_size_is_a_parameter` |
| F11 | `fracdiff`: validates `d ∈ [0,1]` finite, `size ≥ 1`, `thres ∈ (0,1]`; empty series → `[]`; warmup contract documented (leading `None`, never fabricated). | `test_invalid_inputs_raise`, `test_empty_series_returns_empty` |
| F12 | `MarketRegime.UNKNOWN` + `MIN_HISTORY=20`: `extract_features` returns `None` on insufficient history (bounds-checked); `evaluate_series` emits UNKNOWN / risk 0.0 / `INSUFFICIENT_HISTORY`. Module renamed honestly: fixed heuristic tree, no learned parameters. **Residual:** confidence formulas remain uncalibrated constants — calibrating them needs data this repo does not have. | `test_insufficient_history_is_explicit_unknown` |
| F13 | `adapt_parameters()` recomputes from an immutable base snapshot → idempotent for unchanged evidence; thresholds are named class constants. | `test_adapt_parameters_is_idempotent` |
| F14 | `_rma` causal warmup (expanding mean before the SMA seed); prefix-never-repaints property. | `test_rma_short_series_is_causal`, `test_rma_prefix_never_repaints` |
| F15 | `_sma` warmup divergence documented in docstring; length validated. Semantics intentionally unchanged. | code + coverage (tv_indicators exercised) |
| F16 | `calculate_halftrend`: dead ATR/deviation removed (incl. the unused `channel_deviation` parameter — **API change**); flip triggers now compare close vs *previous-bar* extremes gated by rolling high/low means (adapted from `legacy/source/module/indicators.py`, the prior current-window comparison made flips unreachable for valid candles); trend starts indeterminate (0). **Behavior change is intentional**; bar-for-bar Pine equivalence remains `NOT_VERIFIED` (F28). | `test_halftrend_starts_indeterminate_and_can_flip_bull`, updated `test_tv_indicators.test_halftrend` |
| F17 | Donchian preceding-bars-only deviation documented in docstring and pinned. | `test_donchian_uses_preceding_bars_only` |
| F18 | AlphaTrend catalog entry downgraded to `UNVERIFIED_PENDING_AUDIT`, `implementation_fn` removed. | `test_alphatrend_is_not_claimed_verified` |
| F19 | `StrategySpec.__post_init__` rejects non-positive / `fast ≥ slow` windows; generator non-MA items now carry `spec=None` + `params` instead of `slow=0`. **API change** (`spec` is now optional). | `test_invalid_spec_rejected_at_construction`, `test_non_executable_items_have_no_spec` |
| F23 | `validation/ledger.append` reads only the tail record hash (backwards scan, malformed tail fails closed) instead of parsing the whole file per append; `count` streams lines; new `verify_chain()`; `generate_and_evaluate(ledger_path=…)` injectable and A4 tests now use a temp ledger — test runs no longer dirty the tracked evidence file. Historical canonicalisation unchanged: the pre-existing tracked ledger (30 rows) verifies under the new code. | `test_chain_verifies_and_tampering_is_detected`, `test_malformed_tail_fails_closed`; post-run `git status` clean of ledger churn |
| F27 | `scripts/quality.py` coverage is now recursive over `src/xauusd_research/**` + `validation/*.py` with repo-relative module names; `docs/evidence/coverage.md` regenerated by the script. | QUALITY_GATE PASS (below) |
| F29 | Boundary tests for `verdict.evaluate` (trades below min, PF exactly at limit, PF `None`, DD at/over limit) and direct ledger tamper tests (no longer only indirect). | `test_boundaries` + ledger tests above |

**Validation results (this branch, after the batch):** `pytest tests` — **143 passed** (120 baseline + 23 new regression tests), 0 failed; the full configured suite (`pytest`, root tests + EA package tests per `pytest.ini` testpaths) — **252 passed, exit 0**, after mechanically re-syncing two stale hashes in the EA package's `SHA256SUMS.txt` (`reports/GAP_ANALYSIS_ROUND4.md`, `tests/test_gap_round4.py` — pre-existing staleness at `df52062`, unrelated to this batch; only those two lines changed); `scripts/quality.py` — **QUALITY_GATE PASS**, recursive-scope coverage **86.09% (1919/2229)**, tests 143/0/0; `check_parity.py --csv tests/fixtures/synthetic_500.csv --strategy ma_5_20` — **PARITY PASS**; `check_encoding.py` — 0 files; `check_repo_hygiene.py` — 0 violations; `compileall` OK; tracked ledger `verify_chain` — True.

**Explicit API/behavior changes (implementers beware):** malformed CSV rows are now fatal instead of skipped; `StrategySpec` construction validates windows; `GeneratedStrategy.spec` may be `None`; `RegimeDecisionEngine.extract_features` may return `None`; `calculate_halftrend` drops `channel_deviation` and its outputs change where the old unreachable flips now fire; same-barrier labels are pessimistic; broker profiles with `verified=true` need a provenance ref and an inconsistent `tick_value` is rejected; `generate_and_evaluate` gained an optional `ledger_path`.

**Deliberately NOT changed in this batch (still open, with reasons):** F3/F24/F33/F42/F43 (need real/provenanced market data — absent from the repo by design); F20/F21/F22 + R1/R2 (binding `verdict` to `config/gates.yaml`, regenerating the gates hash, and implementing DSR/PBO change pre-registered/locked artifacts — requires a DEC-level decision like PR #39's chain, not a silent code edit; `hash_gates.py` still targets the deprecated stub and the stored hash still matches neither file); F25 (`risk.yaml` remains unconsumed dead config), F26 (UI frozen; `create_server` still accepts any host), F28 (numeric Pine reference-value verification — no reference vectors exist in-repo), F31 (UI test coupled to one committed audit artifact), F35 (history rewrite needs explicit owner authorization), F36–F39/F41 (documentation sync of `vault/STATUS.md` etc. — documentation work, not code defects). None of these is claimed fixed by this batch.

---

## Part VI — Five open questions on batch 062e5b2: documented answers and follow-up fixes (2026-12-30)

Each question was answered from code at `062e5b2` first; where the answer was "gap", the fix below was applied on this branch with regression tests. Line numbers are post-fix.

### Q1 — F23 ledger: was `verify_chain` running in the append path?

**At `062e5b2`: no — confirmed gap.** `verify_chain` existed (`validation/ledger.py:81`) but its only callers were the regression tests (`tests/test_audit_regressions_20261230.py:277,283` pre-fix). `append()` used only `_last_record_hash` (tail line), so a ledger with rewritten history but intact tail would have been extended happily.

**Fixed:** `append()` now re-verifies the **full chain** before every write and refuses (`ValueError`, file untouched) on any break — `validation/ledger.py:59-74` (call at `:70-73`, refusal message `:72`), verifier at `:92`. Cost is O(n) per append by design (integrity over throughput at experiment-ledger scale, documented in the docstring). Test: `test_append_refuses_a_tampered_history` (`tests/test_audit_regressions_20261230.py:371`) — tampering row 0 (tail intact) blocks the next append and leaves the file byte-identical. The pre-existing tracked ledger (30 rows) still verifies under the new code path.

### Q2 — F8: did `verification_ref` actually bind to evidence content?

**At `062e5b2`: no — confirmed gap.** Validation was a regex only (`costs.py:84-91` pre-fix: any `<id>@sha256:<64 hex>` string passed; the tests themselves used fabricated refs like `"ev-1@sha256:" + "a"*64`).

**Fixed:** `_validate_verification_ref` (`src/xauusd_research/costs.py:47-83`) now requires `<relative-evidence-path>@sha256:<digest>`, rejects absolute/traversal paths (`:67`), resolves the file under allowed roots (explicit `evidence_root`, profile directory on `load()`, repo root fallback — `from_dict` `:111`, call `:148`, `load` `:156`), recomputes SHA-256 over the file bytes, and rejects missing files (`:83`) and digest mismatches (`:79`). Negative tests: `test_verified_requires_real_evidence_content` (`tests/test_audit_regressions_20261230.py:324` — fabricated digest, missing file, `../` traversal, absolute path, then a real match) and updated `test_labels` (`tests/test_costs.py:39`). All seven shipped profiles (`verified=false`, no ref) still load as `PROVISIONAL_COST_SCENARIO`; the example profile is still rejected as incomplete. **Residual:** the digest binds content, but *who* produced the evidence file remains a process control (no signature registry) — content-binding is now real, authorship is not cryptographically established.

### Q3 — F16: complete consumer list for `calculate_halftrend`; is `channel_deviation` really gone?

Complete tracked `git grep` at `062e5b2` (post-fix line numbers may differ by a few):

- **Definition:** `src/xauusd_research/indicators/tv_indicators.py:284`.
- **Export:** `src/xauusd_research/indicators/__init__.py:6,27`.
- **Catalog string:** `src/xauusd_research/indicators/catalog.py:82` (`implementation_fn="calculate_halftrend"`).
- **Tests:** `tests/test_tv_indicators.py:15,77,107`; `tests/test_audit_regressions_20261230.py:29,216,224` (pre-fix numbering).
- **Docs (historical):** `docs/evidence/tv_indicators_ml_feedback.md:18` (still describes the old ATR-based version — a historical evidence record, not updated); this audit report.
- **Production callers:** none outside tests/export/catalog — consistent with F10–F14's "reachable only from tests".

`channel_deviation` in tracked code: **zero occurrences in `src/`, `tests/`, `scripts/`, `validation/`** post-batch-062e5b2. Remaining occurrences are (a) this audit's own historical text, and (b) the **separate legacy-archive functions** `legacy/source/backtest/indicators.py:511` (`backtest_half_trend`), `legacy/source/module/indicators.py:1139` (`half_trend`), and `legacy/source/backtest/optimizer.py:45,110` — different functions in the byte-preserved legacy archive (`.gitattributes`: `legacy/source/** -text`), not consumers of `calculate_halftrend`, deliberately untouched. Compatibility pin added: `test_halftrend_signature_has_no_channel_deviation` (`tests/test_audit_regressions_20261230.py:279`) asserts the parameter is absent from the signature and that positional/keyword `amplitude` call shapes still work.

### Q4 — F1: are existing fixtures / real MT5 samples compatible with the strict schema?

**Fixture: yes, now explicitly tested.** The only tracked market-data-shaped file is `tests/fixtures/synthetic_500.csv` (500 data rows, generated by `scripts/make_fixture.py`); it is consumed by `tests/test_cli.py`, `tests/test_stream.py`, `tests/test_ui_runs.py`, and `tests/test_a4_pipeline.py` (fallback), all green. New pin: `test_tracked_synthetic_fixture_loads_under_strict_schema` (`tests/test_audit_regressions_20261230.py:78`) loads all 500 rows through the strict `len(raw) != len(headers)` check (`src/xauusd_research/schema.py:124-127`).

**Real MT5 sample: NOT verified — migration risk, stated plainly.** `data/sample_300k.tsv` is gitignored and absent from this repo (`data/` contains only `.gitkeep`); ISSUE-2026-0017 remains **BLOCKED**. Strict field-count equality will reject real exports that carry trailing delimiters, ragged optional columns, or embedded blank-ish lines with separators. Before any production run on owner-held MT5 data, the file must be dry-run through `load_candles`/`scripts/audit_dataset.py`; if real exports trip the strict check, that is a deliberate fail-closed stop to resolve with a schema decision — not a reason to silently skip rows again.

### Q5 — F12: can UNKNOWN fall back to CHOPPY_RANGE or vanish in records?

**At `062e5b2`: partially confirmed gap.** `evaluate_series` emitted UNKNOWN correctly (`ml_engine/regime_tree.py:193-215`; test at `:167` pre-fix), so the classifier path never substituted CHOPPY_RANGE during warmup. But **downstream**, `AdaptiveFeedbackLoop.diagnose_trade` had no UNKNOWN handling: an UNKNOWN-regime trade fell through to `NONE`/`GENERIC_LOSS`/`SPREAD_OVERRUN` etc. and was recorded as such — the fail-closed state vanished in the ledger.

**Fixed:** `diagnose_trade` now checks UNKNOWN first (`src/xauusd_research/ml_engine/feedback_loop.py:93-105`, category at `:101`, enum comment `:35`): any trade touching UNKNOWN on entry or exit is recorded as `UNKNOWN_REGIME` with recommendation `REJECT_ENTRIES_UNTIL_REGIME_KNOWN`, win or lose. Tests: `test_unknown_never_falls_back_to_another_regime` (`tests/test_audit_regressions_20261230.py:193` — first 20 bars all UNKNOWN, none CHOPPY_RANGE) and `test_unknown_regime_trade_is_recorded_explicitly` (`:225` — winning and losing UNKNOWN trades both land in the ledger breakdown as `UNKNOWN_REGIME`, with no `CHOP_WHIPSAW`/`GENERIC_LOSS` entries). **Residual:** a caller who hand-constructs `RegimeFeatures` equal to the old warmup defaults and calls `classify()` directly can still obtain CHOPPY_RANGE — the supported series path (`evaluate_series`/`extract_features is None`) is the fail-closed contract, and direct `classify()` on fabricated features is caller error, now documented at `regime_tree.py:73-83`.

**Validation after this follow-up:** root tests **148 passed** (143 + 5 new Q1–Q5 tests; `tests/test_costs.py` label test rewritten in place), full configured suite **257 passed** (exit 0), `scripts/quality.py` **QUALITY_GATE PASS** at recursive-scope coverage **86.19% (1966/2281)**, tracked ledger `verify_chain` True, no ledger churn in `git status` after test runs.

**Fixed in this follow-up:** Q1 (full-chain verification in `append`), Q2 (content-hash binding for `verification_ref`), Q5 (UNKNOWN explicitly diagnosed/recorded). **Closed by evidence + test:** Q3 (consumer inventory complete; parameter gone from all live code; legacy archive distinguished), Q4 fixture half. **Explicitly not fixed / still open:** Q4 real-MT5 half (no real data in repo; ISSUE-2026-0017 BLOCKED — migration risk documented above), Q2 authorship/signature registry (content binding done; signer identity remains a process control), Q5 direct-`classify()` caller-error residual (documented). No DEMO/LIVE readiness is claimed anywhere in this batch.
