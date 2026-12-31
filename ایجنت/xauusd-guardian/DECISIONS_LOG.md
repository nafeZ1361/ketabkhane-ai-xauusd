# DECISIONS_LOG

Append-only. One entry per decision that changes a contract, a rule, or the stack. Newest last.

---

## D-001 — Approved runtime stack
**Status:** ACCEPTED (2026-11-04, A-02)
**Decision:** Python 3.11.8 x64 from `C:\Python311\python.exe`, isolated venv at `.venv\`, dependencies pinned in `requirements.lock`. AutoClaw's bundled 3.13 interpreter is excluded from the trading core.
**Reason:** Phase 0 evidence — MetaTrader5 5.0.6231 present only on 3.11; the vendor 3.13 interpreter lives inside the app install and can be replaced by updates.
**Rollback:** delete `.venv\`; no system state touched.

## D-002 — Terminal binding
**Status:** ACCEPTED
**Decision:** `mt5.initialize(path=<approved exe>)` always; assert `terminal_info().path` equals the approved directory; refuse to start otherwise. Never use the last-used terminal, never depend on `APPDATA`.
**Reason:** three MT5 installations exist on this host; `APPDATA` is absent in this execution environment while attach still works with an explicit path (verified 2026-11-04).
**Rollback:** config-only change (`configs/config.toml`).

## D-003 — Symbol resolution policy
**Status:** **ACCEPTED AND IMPLEMENTED** (2026-11-04, Phase 1 authorization)
**Decision:** `xauusd_identity_v3` is the default policy.
- **Stage A — exact identity:** the symbol name must equal one entry of a configurable alias list (`[symbol_expectations].aliases`, default `XAUUSD` / `XAUUSD.`), case-insensitive, no substring matching, no scoring.
- **Stage B — corroboration:** live metadata must match the versioned broker profile — path token `Spot Metals`, `currency_profit` = account currency, `contract_size` 100, `tick_size` 0.01, `digits` 2, `trade_mode` 4. Any deviation returns `METADATA_MISMATCH` listing every `(field, expected, actual)`.
- **No substitution.** A missing or invalid `XAUUSD.` returns `NOT_FOUND` / `METADATA_MISMATCH`; the resolver never falls back to another symbol.
**Deviation from proposal P1:** the Stage-C fallback scoring was **dropped**, because the implementation authorization states "Do not guess another symbol if `XAUUSD.` is missing or invalid". Recorded here rather than silently omitted.
**Reason:** the §7 weighted score cannot separate the target from two US equities on this broker (4-way tie at 6; see `reports/D-003_symbol_investigation.md`).
**Effect:** preflight now returns `VERIFIED` on `XAUUSD.`; the strict policy is retained for replay and still blocks — that is expected, not a regression.
**Rollback:** set `symbol_policy = "xauusd_strict_v1"` (restores the blocking behaviour).

## D-011 — Phase 2 market data
**Status:** ACCEPTED AND IMPLEMENTED (2026-11-05, Phase 2 authorization)
**Decisions:**
1. **Broker clock is modelled, not measured per timestamp.** MT5 stores bar/tick times in server time; the server is UTC+2 winter / UTC+3 summer (EU DST). A single measured offset mis-shifts half the year by an hour, which reads as a fake daily gap. The measured offset at attach must agree with the model (±90 s) or the run blocks.
2. **Session calendar is exchange-anchored** (America/New_York, DST rule in code): Sunday 18:00 open, Friday 17:00 close, Mon–Thu 17:00–18:00 halt. Verified against live data: M1 stops after 21:55Z and resumes 23:00Z in winter, exactly as modelled.
3. **Bars are revision-safe**: current row updated only after the prior version is written to `bar_revisions`.
4. **Ticks dedupe on `(symbol, time_msc, bid, ask)`** and are quota-bounded per chunk (refuse, never evict).
5. **Resolution floor**: a series whose density falls below `min_bars_per_day` of the session calendar is quarantined (`DAILY_RESOLUTION_DETECTED`), never stored as intraday.
6. **Dependency direction**: `contracts.market` holds shapes; `domain.market.*` holds rules; the adapter is the only MT5 importer.
**Rollback:** drop `data/guardian.sqlite3*`, revert migration 0002 + new modules.

## D-012 — Data root stays in-project
**Status:** ACCEPTED (2026-11-05)
**Decision:** `data_root = "data"` (in-project) rather than the recommended `D:`. With the 2 GB tick quota and 6 h window cap, C: (15.8 GB free) is sufficient, and provenance stays inside the repository.
**Deviation:** Q2 recommendation was D:. Recorded here instead of silently changed.
**Rollback:** change one config key.

## D-009 — Ranked display ordering
**Status:** ACCEPTED AND IMPLEMENTED (2026-11-04)
**Decision:** `ranked` entries are canonically `(score, name)` (`contracts.schemas.RankedSymbol`), rendering goes through `guardian.reporting.ranking.format_ranked`, and regression tests assert `"GOLD.:6"` (name first, score second).
**Reason:** audit finding 1 — the annotation said `(str, int)` while producers emitted `(int, str)`, so `preflight.py` printed `top=6:XAUUSD.` with the fields swapped in the very line meant to evidence the tie.
**Rollback:** revert the two files; tests would fail immediately.

## D-010 — Audit remediation (F1–F4)
**Status:** ACCEPTED AND IMPLEMENTED (2026-11-04) — remediation cycle 1 of max 3
**Decision:**
1. `ResolutionStatus.RESOLVED` is **no longer an alias of `VERIFIED`**. It keeps its own value and is non-permissive, so the legacy scoring policies can never open the gate (F1).
2. New `GoldExpectations.required_symbol_name`; shipped config pins `aliases = ["XAUUSD."]` and `required_symbol_name = "XAUUSD."`. A widened alias list can therefore never silently accept a different instrument (F2).
3. Account/server/currency refusals are reported as `account_gate_failed` → `BLOCKED` / exit 2, distinct from a real connection fault (F3).
4. The policy registry is single-sourced from the domain layer, and `ValueError` is re-raised instead of being masked as `CONNECTION_FAILED` (F4).
5. Audit F5/F6: `expected_company` is enforced in the account gate; `reject_on_mismatch` must be `true` (fail-closed is not configurable).
6. Audit F7/F8: blank account identity fields are rejected by the loader; service construction is centralised in `build_resolver_service` and covered by end-to-end tests.
**Reason:** independent audit `reports/AUDIT-PHASE1-D003.md` — 2 must-fix, 2 worth-considering. F1 was a regression introduced by this implementation; F2 was a latent gap in the proposed design.
**Evidence:** suite 88 passed; preflight `PASS` with `VERIFIED XAUUSD.` (17:46Z).
**Rollback:** revert the commit-level diff; the new tests fail on the old behaviour.

## D-004 — Dependency policy
**Status:** ACCEPTED
**Decision:** stdlib-first. Allowed now: `MetaTrader5==5.0.6231`, `pytest`. `PyYAML` and `pydantic` rejected — `tomllib` (stdlib) covers config, `dataclasses` covers validation.
**Reason:** ~1.2 GB free RAM, low-power CPU, offline-first requirement.
**Rollback:** add packages only with justification + approval.

## D-005 — No packaging install
**Status:** ACCEPTED
**Decision:** `src/` layout without an editable install; pytest resolves the package through `pythonpath = ["src"]`.
**Reason:** avoids a build backend dependency and keeps the environment reproducible offline.
**Rollback:** add `[build-system]` and install editable.

## D-006 — Storage
**Status:** ACCEPTED
**Decision:** `sqlite3` with a file-based migration runner (`migrations/NNNN_*.sql`, recorded with version + SHA-256 in `schema_migrations`).
**Reason:** reproducibility, tamper evidence, zero dependencies.
**Rollback:** drop the DB file; migrations are additive.

## D-008 — Interim offline venv
**Status:** ACCEPTED_PROVISIONAL (2026-11-04)
**Decision:** `.venv` is created from `C:\Python311\python.exe` with `--system-site-packages` and inherits `MetaTrader5==5.0.6231` and `pytest==9.2.0` from the approved base interpreter.
**Reason:** `pip install` failed — the configured index `https://mirror.runflare.com/pypi/simple` is unreachable (`ProxyError: Cannot connect to proxy`), and no local wheel cache exists. Nothing was installed globally; the venv itself is still prefix-isolated (`sys.prefix != sys.base_prefix`).
**Consequence:** the environment is not hermetic yet. A base-interpreter package upgrade would silently change the venv.
**Exit criteria:** before Phase 5, either restore index access or build a local wheelhouse, then recreate `.venv` hermetically and re-run the full suite.
**Rollback:** delete `.venv\` and recreate.

## D-007 — Execution modes
**Status:** ACCEPTED
**Decision:** `DRY_RUN` (default) and `SIMULATED` allowed in Phase 1–4. `DEMO` is defined but rejected by the config loader until approval A-05 exists. No live mode is defined anywhere.
**Rollback:** config-only.

## D-013 — Tick freshness is a two-sided age; one clock authority
**Status:** ACCEPTED AND IMPLEMENTED (2026-11-05, Phase 2 remediation A1/A6)
**Decision:**
1. `tick_age_seconds` returns the **signed age** `(now + model) - tick.time`: positive = the tick is older than server-now, negative = it is stamped ahead of it. Freshness is `abs(age) <= 5 s` and `tick.time > 0`. The previous `0..5` window measured a *lead*, so every tick ≥1 s old was rejected and quiet runs fell into `clock_unverified`.
2. The modelled `BrokerClock` (EU DST) is the **only** offset source for conversion. A measured offset is evidence (`time_sync`), never a conversion input: one constant offset would shift history across a DST switch by an hour. `set_server_offset` and `measured_offset_s` are removed; the service records the measurement instead.
**Reason:** `reports/AUDIT-PHASE2-CLOCK.md` A1, A6. Live probe 2026-11-05T15:22Z measured `age = -2 s` on every sample — accepted by the new rule, rejected by the old one.
**Rollback:** restore `0 <= age <= 5` and the measured-offset branch (not recommended).

## D-014 — Tick window request is a server-wall epoch
**Status:** ACCEPTED AND IMPLEMENTED (2026-11-05, A2 fix, authorized in-session by the human)
**Decision:** `ticks()` passes `int(start_utc.timestamp()) + BrokerClock.offset_for(start_utc)`. The terminal reads an integer as a **server wall-clock** epoch and subtracts its own offset; a naive datetime is resolved through the host zone first and double-shifts the window.
**Reason:** live probe 2026-11-05T16:52Z — `datetime.fromtimestamp(start − 7200)` returned the first tick 4 h early; `start + 7200` returned it at 0 s. The previous test asserted the wrong value, so the suite could not catch it (`AUDIT-PHASE2-CLOCK` A2).
**Effect:** the UTC-side filter no longer hides a 4 h over-request; at peak rates the 200 k cap now begins at the intended window instead of exhausting 4 h early.
**Rollback:** restore `datetime.fromtimestamp(start − offset)` (not recommended).

## D-015 — Absolute tick windows, isolated evidence DB, enforced quarantine
**Status:** ACCEPTED AND IMPLEMENTED (2026-11-05, Phase A/B of the master prompt)
**Decision:**
1. `collect.py` gains `--ticks-start` / `--ticks-end` (zone-carrying ISO-8601). Explicit bounds are never mixed with `--ticks-minutes`, are never replaced by `now()`, and reversed, empty or negative windows are refused *before* any file is opened.
2. A tick run that inserts zero rows is `FAILED` (`inserted_zero:no_new_rows`), never a silent `OK`.
3. Recollection targets a separate evidence database (`--db`), so `PRIMARY KEY (symbol, time_msc, bid, ask)` cannot swallow a replay.
4. Quarantine lives on `feed_runs.status = 'QUARANTINED'` with the previous status stored in `audit_events`; `health()` and `last_bar()` exclude quarantined runs; `scripts/quarantine.py apply|restore|status` restores exactly. `quarantined_series` stays series-only — its `timeframe` is `NOT NULL` and cannot describe a tick run.
**Reason:** the three verified blockers from `reports/PHASE2-REMEDIATION-REPORT.md`; the old quarantine was write-only.
**Effect:** replay run `3087c765…` reproduces the original digest `799bc8c7…` exactly; the original 7 840 rows are unchanged and the run is quarantined pending human review.
**Rollback:** drop the evidence DB; `python scripts/quarantine.py restore --run-id e01f4fe7…`.

## D-016 — Signal persistence: exact Decimal, bar-derived identity, fail-closed conflicts
**Status:** IMPLEMENTED (2026-11-08, Phase 3 / S5); pending independent Inspector sign-off
**Decision:**
1. `migrations/0003_signals.sql` is additive only and adds `signals` (PRIMARY KEY `(symbol, timeframe, bar_time_utc, strategy_id)`) and `signal_runs`. Applied migrations 0001/0002 are untouched.
2. `signals.strength` is stored as `TEXT`, not `REAL`. The contract requires a finite `Decimal`; a REAL column would round-trip through binary floating point and silently change the replay digest. Bars stay `REAL` because they arrive from the broker as floats.
3. `signal_runs` carries `symbol` in addition to `strategy_id`/`timeframe`, so a run that emits zero signals is still attributable to one instrument.
4. The run window and `run_id` are derived from the bars alone: `from_utc` = first bar time, `to_utc` = last bar close, `run_id` = `run_` + SHA-256 over strategy, version, timeframe, symbol, window, bar count and bar digest. Wall-clock `now` never enters the identity, so re-running later over the same closed bars yields the same `run_id` and the same digest.
5. Closed-bar filtering is explicit in the service (`bar_time_utc + timeframe.minutes <= now`), because `mt5_market.rates()` starts at position 0 and therefore stores the forming bar. `ema_cross.evaluate()` keeps its own forming-bar refusal as defence in depth; the service must never hand it a forming bar.
6. Every signal read excludes quarantined feed runs (`run_id NOT IN (SELECT run_id FROM feed_runs WHERE status = 'QUARANTINED')`), including `scripts/replay_signals.py`, which previously read bars unfiltered.
7. A stored signal that disagrees with a recomputation (`direction`, `strength` or `reason_code`) raises `SignalError` and rolls the transaction back. The service never overwrites a published signal; resolving a revised bar is a human decision.
8. S6 reversibility is implemented in `db.py` as four layers. (a) `apply_migrations` refuses to record a migration whose declared objects already exist, comparing names case-insensitively and accepting every identifier spelling SQLite accepts (bare, double-quoted, bracketed, backticked, schema-qualified). (b) Each apply measures what it actually created — the difference in `main.sqlite_master` before and after — and records it in `schema_objects`, so the ledger stores provenance rather than intent. (c) `reversal_plan` refuses when provenance is missing, a later version is still applied, or the forward file changed; it requires exactly one strict `NNNN_name.down.sql`, and allows only `DROP TABLE`/`DROP INDEX` of objects recorded as created by that migration, targeting `main`. (d) `revert_migration` runs those drops, each qualified with `main.`, inside one `BEGIN IMMEDIATE ... COMMIT`, then requires that no recorded object survives in any schema (main, temp, attached) and that no object the migration did not create disappeared from any schema; otherwise the whole reverse rolls back. A database applied before provenance tracking existed (commits `2e56ae7`, `3deaf8c`) has no provenance and is refused a reverse: audit or rebuild it instead. Reverses are DROP-only by policy; a reverse whose logic needs `ALTER` requires a new decision.
- **Correction (2026-11-19):** layer (d) is **withdrawn**. The automated reverse was removed (owner option 3, 2026-11-16): `revert_migration` raises `MigrationError`, and `emit_reverse_sql` validates a reverse and returns the script a human runs. The in-database ownership claim was refuted by CASE A2 (`REPORT-F1-INSPECTION.md`). See D-019.
**Reason:** S5 of `PHASE3_PLAN.md`; independent Inspector review of the plan returned four must-fix defects (forming bar, silent `INSERT OR IGNORE`, unfiltered replay read, missing decision record), all incorporated before implementation.
**Effect:** 252/252 tests passed at the time of S5, up from 220; suite exit 0; `compileall` exit 0. Five existing assertions that pinned the migration inventory were updated to include `0003_signals.sql`; no assertion was weakened or removed.
**Rollback:** `DROP TABLE IF EXISTS signals; DROP TABLE IF EXISTS signal_runs;` and delete `0003_signals.sql` from any database that never applied it.
## D-017 - 2026-11-16 - Keep idx_bars_tf_time; defer the composite index

- **Decision:** keep `idx_bars_tf_time (timeframe, time_utc)`; do not add a
  `(symbol, timeframe, time_utc)` index in this phase.
- **Reason:** the project is single-symbol (XAUUSD.), so `symbol` is constant and the
  existing index is effectively equivalent. Adding migration 0004 would change the applied
  version in every database and invalidate 30 exact-version assertions, for a marginal gain
  measured at noise level.
- **Revisit:** if the project becomes multi-symbol, add `0004_bars_symbol_index.sql` with
  `DROP INDEX idx_bars_tf_time; CREATE INDEX idx_bars_symbol_tf_time ON bars (symbol,
  timeframe, time_utc);` and update the version assertions.
## D-018 - 2026-11-17 - ML edge test on XAUUSD M1: no exploitable edge found

- **Test:** walk-forward (70/30 chronological), features from past bars only, labels
  = sign of forward return, cost 2 bps round trip; 300k M1 bars ending 2026-10.
- **Models:** logistic (AUC .508/.511), decision tree depth 4 (.510/.507),
  HistGradientBoosting (.509/.522) for horizons 15 and 60 minutes.
- **Result:** AUC ~0.51, i.e. barely above chance. Best net per trade: tree +0.0022%
  (h=15, n=2174) and +0.0101% (h=60, n=4366) - inside sampling noise and not
  consistent across horizons or models. Always-long is negative after cost.
- **Conclusion:** these features and this labelling do not produce a tradeable edge on
  this data. Recorded as a negative result; do not present the backtest as profitable.
- **Correction (2026-11-17):** the sentence "Always-long is negative after cost" is
  misleading and is withdrawn: the reference line is the mean of overlapping forward
  returns over every test bar, which is neither buy-and-hold nor a tradeable strategy.
  Also "walk-forward" is inaccurate: this was a single 70/30 holdout, not sequential
  folds. See STAGE-A-AUDIT.md D9/D10.
- **Revisit only with:** different label (triple-barrier), microstructure features, or a
  strictly out-of-sample period that was never inspected.

## D-019 — Test collection scoped to this project; stale reverse documentation corrected (2026-11-19)

- **Problem 1 (blocking).** `python -m pytest` aborted at collection (exit 2):
  `tests/unit/test_stageB_leakage.py` and `tests/unit/test_research_features.py`, added by the
  research commits `c192c16`/`1d489dd`, import `pandas`/`sklearn` (banned here by AGENTS rule 7)
  and execute `scripts/research_edge.py` at import time. The Guardian suite could not run at all.
- **Fix.** `tests/conftest.py` now declares `collect_ignore` for those two paths. The two files
  are byte-identical to HEAD; only collection is scoped. No test was deleted or weakened and
  Guardian's own 300 tests still run. **Owner decision still required:** relocate them to the
  research project.
- **Problem 2 (documentation, W2 from `REPORT-OPT3-INSPECTION.md`).** Five places still described
  the removed executed-reverse model. Corrected to emit-terms: `PHASE3_PLAN.md` §5,
  `migrations/0003_signals.sql` header, `migrations/rollback/0003_signals.down.sql` header,
  `tests/unit/test_migration_reversal.py` docstring, and the correction note on the S6 entry above.
  No behaviour change; no DDL touched.
- **W3 (fixed 2026-11-19).** The three `DELETE FROM schema_*` lines in the emitted script are now
  `DELETE FROM main.schema_*`; regression test `test_emitted_script_targets_main_despite_a_temp_homonym`
  proves both directions. Verified as advisory only (`evidence/phase3-w3-20261119T203654Z.txt`).
- **Verification.** `.venv\Scripts\python.exe -m pytest` → 300 passed, exit 0;
  `-m compileall -q src scripts tests` → exit 0. Raw output:
  `evidence/gate-verify-20261119T194038Z.txt` (+ `.sha256`).
- **Correction after inspection (2026-11-19).** The first evidence file printed its hash table as
  `System.Object[]` (PowerShell array stringification) and quoted a manifest digest `c9630697…`
  that does not reproduce; both are **withdrawn**. Superseded by
  `evidence/gate-verify-20261119T195437Z.txt`, which lists the file hashes and the exact manifest
  command. Canonical manifest: 120 files, lines `<sha256>  <relpath>`, globally sorted by relpath,
  joined with `\n` (no trailing newline), sha256 of that text. The docstring edit also dropped the
  UTF-8 BOM at the head of `tests/unit/test_migration_reversal.py`; it is **not** restored in the
  current worktree (bytes `22 22 22`) — this sentence is superseded by D-020.

## D-020 — F-1: SQLite durability returned to its default; BOM claim withdrawn (2026-11-20)

- **Finding F-1** (inspection `artifacts/phase3-independent-inspection-20261120.md` §5.2): `connect()`
  carried `PRAGMA synchronous = NORMAL`. It arrived in commit `7613f69`, which recorded D-017 for an
  *index* decision only; no entry covered the pragma, and AGENTS rule 10 requires one for a contract
  change. With WAL, NORMAL keeps the file consistent but can lose the **last committed transaction**
  on power/OS failure.
- **Decision: revert.** The pragma is removed; every connection now uses SQLite's default
  (`synchronous = FULL`, value 2). WAL is retained. Rationale: the migration ledger and published
  signals are durability contracts, and no throughput measurement or accepted loss window was ever
  approved.
- **Reintroduction rule.** A future NORMAL opt-in needs measured throughput evidence, a written loss
  window accepted by the owner, a decision id, and inspection of the change. Never silently.
- **Tests.** `tests/unit/test_sqlite_pragmas.py` asserts `synchronous == 2` on a fresh connection
  and on three further connections (regression fence).
- **BOM correction.** D-019 stated the UTF-8 BOM at `tests/unit/test_migration_reversal.py` "has been
  restored". It has not: the worktree file starts `22 22 22` (`"""`), the HEAD blob starts
  `EF BB BF`. The claim is withdrawn; bytes are reported as observed, not adjusted to fit the note.
- **W3 correction.** D-019 recorded W3 as "not fixed"; it was fixed on 2026-11-19
  (`evidence/phase3-w3-20261119T203654Z.txt`) and is verified as advisory only.
- **Not changed.** No dependency installed, no research test executed, no MT5 call, no commit.

## D-021 — Phase 3 scope decisions: research tests out of scope; correction record and inspection package prepared (2026-11-20)

- **Research modules (`tests/unit/test_stageB_leakage.py`, `test_research_features.py`): `out_of_scope`.**
  Source: `PHASE3_PLAN.md` §1 (in-scope list is indicator primitives, strategy contract, one
  reference strategy, signal persistence, replay determinism; the same section states "No orders, no
  account access, no ML frameworks") and §8 (non-goals: no profitability claim, no optimisation).
  Both modules test `scripts/research_edge.py`, which imports `pandas`, `numpy` and `sklearn`
  (HistGradientBoosting/LogisticRegression). They are research-harness files added by commits
  `c192c16`/`1d489dd`, not Phase 3 deliverables.
- **Effect.** Their status remains `NOT_RUN` and they are **not** acceptance requirements for Phase 3.
  `tests/conftest.py` `collect_ignore` is a collection-scope measure only and is not PASS evidence.
  Executing them needs a separate external venv with `pandas` + `scikit-learn` (owner-approved) or
  the D-019 relocation; neither is done here. Scope was not changed unilaterally: the plan already
  excluded them.
- **BOM correction record.** `evidence/phase3-bom-correction-20261119T212414Z.txt`
  (`99762d78…5388`) explicitly supersedes the false "BOM restored" statements in D-019 and in
  `evidence/gate-verify-20261119T195437Z.txt`. Originals are preserved unmodified.
- **Inspection package prepared** (not executed): `artifacts/phase3-inspection-package.md` at the
  workspace root, outside the project snapshot. It lists requirements, files, commands, expected
  evidence, snapshot identity and the independence prerequisite.
- **No production code change** in this pass; the only project edits are this entry and
  `PROJECT_STATE.md`.

## D-022 — Phase 3 accepted (S7 PASS by isolated inspector run); D-019 formally deferred; Phase 2 clock split out (2026-11-20)

- **Phase 3 ACCEPTED.** Basis: an inspector execution run entirely under the `GuardianInspector`
  token (standard local account, non-admin, member of `Users` only, explicit deny of every
  write-class right on the frozen snapshot, verified by the inspector's own access-mask probes;
  ACL inheritance check 146 objects / 0 problems) against revision
  `1d489dde + c4bb33565fbec4af549f8d7788c7bdf080f34f1ece5f6c39198075ade823ac83` (120 files;
  manifest reproduced independently by the inspector before/after and by the preparer on the live
  tree). Results: junit **302 tests / 0 failures / 0 errors** (exit 0), **46**
  `test_migration_reversal` cases, **2** `test_sqlite_pragmas` cases, `journal_mode=wal` +
  `synchronous=2` (FULL — the D-020 fence holds), in-memory syntax gate green, storage probes all
  green (`revert_migration` refuses with ledger `[1,2,3]`; W3 `main.` qualification; malformed
  TEMP homonym fails closed; missing provenance refuses). Evidence:
  `artifacts/inspector-run-20261120T124202/` (raw logs with hashes) and
  `artifacts/phase3-closure-20261120T1255Z.md` (verdict `PASS`, machine-readable RESULT_JSON).
- **Authorization.** Owner mission "FINAL PHASE 3 CLOSURE" (2026-11-20): create/configure
  `GuardianInspector`, fix the four recorded documentation defects, and run the closure. The four
  docfixes are recorded in `evidence/phase3-docfix-20261120T1045Z.txt` (`2eb2a3a0…9093` + sidecar):
  stale `db.py` hash in `PHASE3-FINAL-HANDOFF.md` (now `177c3330…5c20`; `eab4ad1a…1d31b` was the
  pre-revert file), worktree-count scopes made explicit, missing probe sidecar added, FileStream
  preamble corrected (the two overloads exist; CreateFileW retained deliberately). No prior
  evidence file was modified.
- **D-019 formally DEFERRED.** Relocating the two research test modules
  (`tests/unit/test_stageB_leakage.py`, `tests/unit/test_research_features.py`) is postponed by
  owner decision (2026-11-20). They remain `out_of_scope` / `NOT_RUN` (D-021), are not Phase 3
  acceptance criteria, and are excluded from collection. Revisit when the owner approves the
  relocation or an owner-approved external research venv.
- **Phase 2 clock item split out.** `DEGRADED: clock_unverified:no_fresh_ticks` is recorded as a
  separate ticket `PHASE2-CLOCK-RECHECK-1` (re-run the smoke between 23:00Z and 21:00Z); it is not
  a Phase 3 acceptance condition and was never treated as one.

## D-023 — Phase 4 risk sizing: authorised scope and PRE-REGISTERED acceptance criteria (2026-11-21)

- **Authorisation.** Owner mission "FINISH & PUBLISH" (2026-11-21) authorises "the entire Phase 4
  scope from the proposal" (`artifacts/phase4-proposal-minimal.md`). That scope is deliberately
  narrow and is fixed here **before** implementation.
- **In scope.** A pure `Decimal` position-size function: caller-supplied equity number, risk
  fraction, stop distance in points, value per point per lot, lot step, min/max clamps; fail closed
  on any inconsistent/non-finite input. Module: `src/guardian/domain/risk/sizing.py`; no new
  dependency (stdlib `decimal` only).
- **Out of scope (unchanged).** Account access (`A-04` not requested), order construction (`A-05`),
  `MetaTrader5`, portfolio/correlation limits, kill switches, Phase 5, the existing strategy/risk
  rules, migrations `0001`–`0003`.
- **PRE-REGISTERED acceptance criteria (frozen before code):**
  1. `position_size` never risks more than `equity × risk_fraction` (checked over a numeric grid);
  2. result is always a non-negative multiple of `lot_step` and never above `max_lot`;
  3. monotonic: non-decreasing in `risk_fraction`, non-increasing in stop distance;
  4. fail-closed: zero/negative/non-finite equity or stop, float inputs, `risk_fraction` outside
     `(0, 1)`, non-positive `lot_step`/`min_lot`, `max_lot < min_lot`, `min_lot` not a multiple of
     `lot_step`, and a size below one lot step all raise `RiskError`;
  5. no trading surface: the new module imports no `MetaTrader5` and contains no
     `order_send`/`order_check`/`account_info`/`positions_get` reference (AST/source scan test);
  6. full suite green and `compileall` clean;
  7. independent PASS on the snapshot — **required for acceptance**, cannot be self-issued.
- **Status at registration:** criteria frozen; implementation not yet written. Results are appended
  after the tests run; the criteria above are not edited afterwards.
- **Results (2026-11-21).** Implemented `src/guardian/domain/risk/sizing.py` (`RiskError`,
  `RiskSpec`, `position_size`) and `tests/unit/test_risk_sizing.py` (29 tests). Full suite:
  **331 passed**, exit 0; `compileall` exit 0. S1–S5 hold by test; S6 green. **S7 is not
  obtained** — no read-only inspector is currently available, so Phase 4 stays *implemented but
  unaccepted*. No migration `0001`–`0003` was touched; no MT5, account or order surface added.
- **Disclosed residual (recorded, accepted with the mission).** The verification harness scripts
  were prepared by sessions sharing the assistant identity with earlier implementer/reviewer
  sessions. Mitigations: harness files pinned by SHA-256; the W3 protection was mutation-proven
  the same day (breaking the line fails both the suite test and the probe); all raw outputs
  archived with hashes; the executed checks derive verbatim from the official documents; the
  inspector token could not modify anything it judged (six/six write-class probes DENIED).
- **Consequences.** Phase 4 (risk) remains NOT STARTED and requires explicit human authorization
  before planning (`HANDOFF/04_PROMPT_TEMPLATES.md` §4). No commit/push was performed; the
  accepted revision is pinned by the manifest hash above, not by a commit id. The
  `GuardianInspector` password is never stored; a future inspector run needs an administrator
  password reset first.
- **Not changed.** No dependency installed, no research test executed, no MT5 call, no commit,
  no evidence file rewritten.

## D-024 — Phase 4 ACCEPTED (S7 PASS by isolated inspector run on commit 15a210a) (2026-11-21)

- **Phase 4 ACCEPTED.** Basis: an inspector execution run entirely under the `GuardianInspector`
  token (standard local account, non-admin, member of `Users` only; every write-class right
  explicitly denied on the frozen snapshot — six/six access-mask probes DENIED by the inspector
  itself; ACL inheritance check 247 objects / 0 problems) against commit
  `15a210a05c16744b9f114b13a86a76871b77b27c` ("guardian(phase4): Decimal risk sizing per
  pre-registered D-023"), snapshotted read-only via `git archive`; snapshot manifest
  `e939719fb6c3aed5fa98291cc844d9f50948116eb082702d92e0e8c0d8956ca1` (124 files) reproduced by the
  inspector before/after and independently by the preparer; `git diff 15a210a -- <Guardian
  subtree>` empty (worktree == commit).
- **All pre-registered D-023 criteria verified green** (independent PASS report
  `artifacts/phase4-inspection-20261121T1720Z.md`, raw evidence
  `artifacts/inspector-run-20261121T164943/` with hashes): S1 risk bound over 384 grid points plus
  the clamp-to-`max_lot` case; S2 lot_step multiple, range and cap; S3 monotonicity; S4 the full
  fail-closed matrix (21 cases, including `float`/`int` refusal per `PHASE4_PLAN.md` §2); S5 no
  trading surface (AST stdlib-only imports, no `MetaTrader5` import, no
  `order_send`/`order_check`/`account_info`/`positions_get` reference); S6 junit **331 / 0 / 0**
  (exit 0; 46 migration + 2 pragma + 29 risk cases), in-memory syntax gate green, durability fence
  `wal`/`synchronous=2` (D-020), storage probes green (migrations `0001`–`0003` untouched). Pinned
  hashes: `sizing.py fdebd07c…ea1f3`, `test_risk_sizing.py 0f335f5a…0153e53`, `db.py 177c3330…5c20`.
- **S7 obtained** — the gap honestly recorded in D-023 ("S7 is not obtained… implemented but
  unaccepted") is closed by this decision; the pre-registered criteria of D-023 were not edited.
- **D-019 unchanged: DEFERRED.** The research modules remain `out_of_scope` / `NOT_RUN` (D-021);
  this decision does not touch D-019's deferral.
- **R1 residual carried forward (disclosed).** The inspection harness was prepared by sessions
  sharing the assistant identity with earlier implementer/reviewer sessions. Mitigations: harness
  scripts pinned by SHA-256, criteria taken verbatim from `PHASE4_PLAN.md` §2/D-023, the executing
  token could not modify anything it judged, raw outputs archived with hashes, and the W3 shield
  remains mutation-proven. Two first-run scan false positives (a docstring mention of
  `MetaTrader5` and a relative intra-package import) were harness bugs, corrected and re-run;
  both runs' evidence is preserved (`b51fda69…e4f5`, `855f2cb2…5041`).
- **Consequences.** Phase 5 remains NOT STARTED and requires explicit human authorization. No
  commit/push was performed by the inspector; acceptance is pinned by the manifest hash and the
  commit id. `GuardianInspector` password is never stored; a future run needs an administrator
  password reset.
- **Not changed.** No source or migration edited by this decision; no dependency installed; no
  research test executed; no MT5 call; no evidence file rewritten.

## D-025 — D-024 registration published; PHASE2-CLOCK-RECHECK-1 attempt 1 blocked by a closed market (2026-11-21)

- **D-024 registration published** in this commit (`DECISIONS_LOG.md` + `PROJECT_STATE.md`),
  pinned to the independent PASS report `artifacts/phase4-inspection-20261121T1720Z.md`
  (`539a38e7…f51b`) and raw evidence `artifacts/inspector-run-20261121T164943/`
  (`inspector-evidence-v3…` = `855f2cb2…5041`). No source, migration or accepted evidence was
  touched; **D-019 remains DEFERRED, unchanged**.
- **PHASE2-CLOCK-RECHECK-1 — attempt 1 (2026-11-21T17:10Z).** Executed inside the nominal
  window (23:00Z–21:00Z) via `scripts/collect.py --bars M1 --count 5`. The DEMO terminal
  connected and returned 5 historical M1 bars (0 gaps), but the session is **Saturday — the
  market is closed**, so no fresh ticks exist and the broker clock offset cannot be measured.
  The run correctly reported `DEGRADED: clock_unverified:no_fresh_ticks`.
  **Verdict: BLOCKED — window unavailable; no PASS claimed or simulated.**
  Evidence: `evidence/phase2-clock-recheck-20261121T171004Z.txt` (`2b298b75…cb21` + sidecar).
- **Consequences.** The ticket stays OPEN; re-run between the Sunday open (23:00Z) and the next
  21:00Z halt. Full Guardian closure is **not** claimed while this ticket is open.
- **Not changed.** No code, migration or accepted evidence edited; no dependency installed;
  no MT5 order path touched (read-only DEMO collect); the only DB writes landed in

## D-026 — Monte Carlo risk engine: PRE-REGISTERED scope and acceptance criteria (2026-11-21)

- **Authorisation.** Owner mission "FINAL EXECUTION PROMPT" §2 (2026-11-21). Scope is fixed here
  **before** code.
- **In scope.** `guardian/domain/risk/montecarlo.py` + `scripts/montecarlo.py`: IID and moving-block
  bootstrap resampling, seeded reproducibility, drawdown distribution and threshold-exceedance
  probabilities, explicit configurable ruin definition with measured frequency, cost stress
  multipliers (1×/1.5×/2×/3×), dynamic equity-based sizing (risk fraction of *current* equity,
  `Decimal`), win-rate / risk-reward sensitivity, multi-strategy comparison, and a reproducible
  JSON+Markdown report (inputs, seed, data digest, assumptions, software revision, hashes).
- **Out of scope.** Market data fetching, MT5, orders, account access, parameter optimisation,
  new dependencies, Phase 5, changes to accepted Phases 1–4, migrations `0001`–`0003`.
- **PRE-REGISTERED acceptance criteria (frozen before code):**
  1. determinism: identical `(trades, seed, spec)` ⇒ identical result and identical report digest;
     a different seed changes the sample;
  2. IID and moving-block modes are distinct; `block_size >= n` reproduces the original sequence
     order (block contiguity proof);
  3. drawdown exceedance probabilities are monotone non-increasing in the threshold;
  4. ruin frequency is 0 for a strictly positive series at small risk and 1 for a guaranteed-loss
     series at high risk (the configured ruin definition is stated and measured);
  5. cost stress: increasing the multiplier never decreases mean max-drawdown or ruin frequency;
  6. sizing uses the *current* equity (equity compounds), all arithmetic `Decimal`, floats refused;
  7. fail-closed validation of every spec field (counts, ranges, finite values, block size);
  8. sensitivity grid returns one cell per (win-rate delta, RR multiplier) pair, deterministically;
  9. no trading surface: no `MetaTrader5`, no order/account calls (AST/source scan);
  10. full suite green, `compileall` clean, report includes data SHA-256 and software revision;
  11. independent PASS on the frozen snapshot (S11) — required for acceptance, never self-issued.
- **Status at registration:** criteria frozen; no Monte Carlo code exists in the repository
  (verified by search). Results appended after implementation; criteria are not edited afterwards.
- **Results (2026-11-21).** Implemented `src/guardian/domain/risk/montecarlo.py`,
  `scripts/montecarlo.py` and 30 tests in `tests/unit/test_montecarlo.py`; documented in
  `MONTE_CARLO.md`. Full suite: **361 passed**, exit 0; `compileall` exit 0. CLI smoke on a
  **synthetic demonstration input** (explicitly not market data): 2000 paths, seed 7, block 5,
  risk 1 %, ruin 50 %, cost ×1/1.5/2/3 → `content_sha256 = 01bc10455123f4bd0b5f7ebe54b8ed58…`;
  identical on a second run. Pinned hashes: `montecarlo.py = a901fca6…25c4`,
  `scripts/montecarlo.py = ed19b021…5be3`, `test_montecarlo.py = 8f7e2b14…a571`.
  **S11 not obtained** — no read-only inspector credential is available; the engine is
  implemented and tested, not accepted. One pre-existing test (`test_risk_sizing`
  allow-list) was corrected to admit the new stdlib imports; its `MetaTrader5` ban is intact.
  `data/guardian.sqlite3` (gitignored, never committed).

## D-027 — D-026 Monte Carlo risk engine ACCEPTED (S11 independent PASS) (2026-11-21)

- **Decision.** D-026 is **ACCEPTED**. Its pre-registered acceptance criteria remain unchanged; criterion 11 is satisfied by the independent S11 PASS. This entry records the result and does not expand D-026 scope.
- **Inspected revision.** Developer commit `701a4ddbee1d410d6accbec483e0096670c1f443`; frozen read-only snapshot SHA-256 `0eadf45eb82b0b27a62657a03836da5344ccdd6d33561b981d00eeff67e12192` (128-file manifest; 225 raw files). The inspector reproduced the snapshot hash before and after inspection; snapshot unchanged.
- **Inspector.** `DESKTOP-2NLF7CP\\GuardianInspector`, standard account, `admin_in_token=False`, `users_in_token=True`; six of six write probes DENIED on the snapshot; ACL review: 253 objects, zero problems. Inspection ran under the Inspector token in a separate execution context. Verdict: **PASS**.
- **Evidence.** Mirrored S11 record: `docs/agent-log/2026-11-21-s11-inspection.md` and `ایجنت/agent-log/2026-11-21-s11-inspection.md` (published in commit `8a33cdd867d4073a9ee1b280759fc1153abdaa0b`). Primary evidence file SHA-256: `7735b6a565f50cf7284b229f6a7075348754906e58c99098417112244c5d8c28`. JUnit SHA-256: `91bb5ab6d256ea786f56c1c45e303a09823a0baa0118543c50110fdf8617986a`. Additional probe hashes and first-run false-positive disclosure are preserved in the mirrored Inspector record.
- **Verification.** Full suite: 361 tests, 0 failures, 0 errors; 30 Monte Carlo cases; D-023 regression 31/31; independent D-026 probes C1–C10 PASS; CLI reproducibility confirmed by two runs with identical `content_sha256`. Snapshot and manifest matched; no technical finding remained.
- **Disclosures.** Three first-run red results were Inspector-probe false positives, corrected before the complete rerun; both evidence runs were retained. The 129-versus-128 file count difference is the local gitignored `data/guardian.sqlite3`, absent from the committed archive. No Monte Carlo source or test changes were made during S11.
- **Consequences.** Project state row 4b is updated to **ACCEPTED**. D-019 remains **DEFERRED**. `PHASE2-CLOCK-RECHECK-1` remains **OPEN** and separate from D-026 acceptance. This decision does not authorize Phase 5, live trading, order execution, PR merge, or other scope expansion.
- **Publication.** S11 evidence record was published at commit `8a33cdd867d4073a9ee1b280759fc1153abdaa0b`. This D-027 registration is a documentation-only follow-up; no source, tests, migrations, or accepted phase implementation are changed.


## D-028 — Phase 5 Firewall scope and weighted acceptance (2026-11-21)

- **Authorization:** Owner explicitly approved preparation and execution of permitted Phase 5 work in this conversation. This decision freezes scope and weights only; it does not waive entry gates.
- **Plan:** `PHASE5_PLAN.md` is the controlling Phase 5 plan.
- **Frozen weights:** F1=10, F2=12, F3=12, F4=15, F5=15, F6=15, F7=13, F8=8 (total 100).
- **Measurement:** A gate earns its weight only after a genuinely independent read-only Inspector PASS on a frozen snapshot. In-progress, blocked, failed, and unverified work earns zero. Phase completion = accepted weighted points / 100.
- **Entry blockers:** D-008 remains ACCEPTED_PROVISIONAL until a hermetic, hash-verified, reproducible environment and full verification evidence are recorded. Redaction bypass remediation and nested AGENTS scope clarification are required before Phase 5 implementation begins.
- **Safety:** DEMO remains disabled; A-05 and A-04 remain absent. This decision authorizes no broker order request construction/submission, no LIVE mode, no account financial-field access, no PR merge, and no live execution.
- **Phase 6–11:** No criteria or weights are implied; each requires a separate pre-registered owner-approved plan.

## D-029 — Full completion path with deferred Live Verification (2026-11-22)

- **Owner direction:** continue the Guardian project through all engineering phases to final readiness; defer live-environment verification until after engineering completion.
- **Scope:** Phase 5 remains governed by D-028/PHASE5_PLAN.md. Phases 6–11 require separate pre-registered plans before implementation; this decision does not invent their acceptance criteria or weights.
- **Completion:** engineering completion requires approved criteria, evidence, and independent read-only Inspector PASS for each applicable phase. Developer self-approval never counts.
- **Live verification:** no live execution is required for engineering completion and no LIVE mode is authorized. After completion, the owner may perform a separately authorized real-environment validation and return the raw evidence for review.
- **Safety unchanged:** DEMO remains disabled pending A-05 + explicit owner authorization; A-04 remains absent; no order construction/submission is authorized by this decision; no destructive operations, force-push, history rewrite, or unrelated-project changes.
- **Current blocker:** D-008 remains the immediate Phase 5 entry gate and must be closed with real hermetic/provenance/hash evidence, not documentation alone.


## D-008 — Offline dependency closure addendum (2026-11-22)

The D-008 engineering package from commit `234e73ea2586e393deb401a289681cbd9bcf6165` is being carried onto the current integration branch without replacing later Phase 4/5/11 records. Its original independent inspection verdict applies only to its frozen source snapshot; this integration snapshot requires a fresh independent inspection. The recorded engineering evidence reports a hermetic Python 3.11.8 venv, eight pinned distributions with hashes, offline installation with an unreachable index, clean `pip check`, 361 tests passed, and clean `compileall`. Residual limitation: read-only attributes are not an ACL boundary; wheelhouse binaries remain external to Git. D-008 is not marked accepted on this integration snapshot until the independent Inspector verifies it.

## D-030 — Owner-authorized post-completion autonomous DEMO validation (2026-11-23)

- **Owner instruction:** the owner explicitly authorized Guardian to autonomously open, manage, modify and close its own positions on the owner's DEMO account for one bounded 4-hour-30-minute validation. No per-trade human approval is required after all prerequisites pass.
- **Approval record:** `approvals/A-09.json`, record SHA-256 `sha256:a9f8d36cf8cee605773377a25bf929afc0e67e95ba74ccf80257b5754e893919`; previous record hash `sha256:d7126270255acacc2badfc3836ba8106fc4efc0670e3882457a9286d6d6acdf9`. The hash chain is tamper evidence only, not a cryptographic human signature.
- **Execution timing:** this authorization applies only to the separate Phase 12 validation, after Phases 5–11 are accepted and Phase 11 receives an independent read-only Inspector PASS. It does not accelerate or waive any engineering phase.
- **Instrument/account scope:** DEMO only, approved Aron Markets DEMO server/company, exact symbol `XAUUSD.`; LIVE and CONTEST are prohibited. One test only, exactly 4 hours 30 minutes, no restart/extension without new authorization.
- **Trading controls:** orders and order lifecycle are permitted only through the future isolated firewall execution process. Stop-loss, take-profit, risk, exposure, spread, freshness, clock, audit and kill-switch checks remain mandatory. A signal is never itself an order authorization.
- **Account-data boundary:** A-04 remains NOT GRANTED. This decision does not authorize reading balance, equity, margin or profit. If the existing sizing model requires equity, Phase 12 remains BLOCKED until A-04 is separately granted or a separately accepted fixed-volume risk contract is implemented and inspected.
- **Risk parameter:** the existing `0.25` value must be validated for exact unit and calculation path before use; no interpretation, increase or override is permitted.
- **Supersession:** this decision supersedes D-029 only to the extent that D-029 deferred the post-completion DEMO validation to an owner-operated run. The validation may instead be operated autonomously by Guardian under A-09. D-029's engineering sequence, independent inspection rules and prohibition on LIVE trading remain unchanged.
- **Non-authorization:** no Phase 5–11 order activity, no LIVE mode, no per-trade risk escalation, no credentials in logs, and no execution before all entry gates pass.
- **Plan:** `PHASE12_DEMO_EXECUTION_PLAN.md` is the controlling protocol. Its status remains BLOCKED until every prerequisite is accepted.
- **A-05 relationship:** A-09 supersedes the A-05 requirement solely for the single post-completion Phase 12 test after Phase 11 independent PASS. A-05 remains NOT GRANTED; no order activity is authorized in Phases 5–11.

## D-008 final independent inspection addendum (2026-11-23)

- Exact inspected code snapshot: `integration/d008-offline-closure-20261122` / `cc106b557586e3e4cd867897c642ae7dc7d3fd16`.
- Independent Inspector verdict: **PASS**; external report SHA-256 `029d9e9546514b4c058786c950abb542ef117a1361ae8fbe4f5318714b17079c`.
- Inspector reproduced the 140-file snapshot manifest (`912dbd85…0626`) with zero differences; wheel closure 8/8, builder verification exit 0, hermetic offline install exit 0, `pip check` clean, suite **374/0/0**, `compileall` exit 0.
- External evidence: primary `97d43f1b…1cec`; JUnit `7f6ccb45…d6c6`; builder `6af40108…e3f0`; offline install `1517a57a…529a`.
- Both mirrored logs are byte-identical; SHA-256 each `3ead974ca6109d9754e3c3fe3195f801fb60950036c475d0fc3534abdc2c474a`.
- D-1 remains pending local Windows ReadOnly verification (not ACL protection); D-2 remains an owner decision (no ACL change/risk acceptance); D-3 is verified mismatched, UNUSED and preserved (external SHA `404f36ed4512d1ac97c4b5d4a64f3bff152b07a3e3754224e734c28670126b8c`, committed lock SHA `ed42dbdc2c65bb1393c1313e9ffdc897badb615d41e41e337ab8109db1b81970`); D-4 omission is disclosed and Inspector evidence supplies final results.
- Status: **ACCEPTED_CLOSURE_PENDING_OWNER_DECISION**, not CLOSED. Phase 5 entry remains blocked until the outstanding administrative and formal Phase 5 entry gates are evidenced.


## D-008 — Owner disposition for D-2 and local verification record (2026-11-23)

- **Owner decision (explicit):** D-2 is accepted as a **non-blocking follow-up**. The existing ACL configuration must remain unchanged; no ACL modification is authorized by this decision.
- **Forward control:** all future D-008 or comparable verification snapshots must be created beneath an Owner-only root/path with restrictive inheritance, followed by independent effective-access verification. This is a prospective requirement, not a claim that the current ACL has been repaired.
- **D-1:** Windows ReadOnly attributes are **APPLIED / INDEPENDENTLY VERIFIED** on the exact WHEELHOUSE.sha256 and requirements-hashed.lock files in the PR #8 verification worktree. Their hashes remained unchanged and write-open was denied. ReadOnly is an operational guard, not an ACL boundary.
- **PR #8 verification:** exact inspected head c3b5ca9efe2d8fea9168a712c47d1482f814769e; local verification report pr8-verification-report-20261123T1550Z.md, SHA-256 60cd8d923ae7341a56c7f96526240672f557347d0ed6750b08bfdd25a697b29b. Reported checks: 377/0/0 tests, compileall, hermetic offline install, clean pip check, wheel verification, and 19/19 PR content checks.
- **Disposition:** D-008 is accepted with the disclosed non-blocking D-2 follow-up. No ACL was changed; D-3 remains unused/preserved; D-4 remains disclosed. Phase 5 entry remains subject to its own formal gate closure. This record does not authorize DEMO or LIVE trading, merge PR #8, or alter any other approval.

## D-031 - AP-7 independent PASS on PR #8 (177cf62); D-008 inspection satisfied; Phase 5 entry blocked on preflight evidence (2026-11-23)

- **Independent inspection.** AP-7 executed under a separate Windows logon for `DESKTOP-2NLF7CP\GuardianInspector` (SID `S-1-5-21-1658039738-1563145307-1783916748-1004`; logon ID `S-1-5-5-0-1350151026`; session 25; Medium integrity; not an administrator; no `SeTakeOwnership`/`SeRestore`/`SeBackup`/`SeDebug`/`SeSecurity` privilege). Target HEAD `177cf62d2cce6b69fd7ecbe92d2bfde9a789c59d`; tree `ec607842883e25832e08478210ff55fa69e24166`; snapshot 243 files.
- **Result: PASS.** Manifest before/after `34ac2f2244b3799e04d70838c4809c4096f0dd01340f44fb981cad3a9affda9f`; baseline listing `24,730` bytes/`34ac...`; all 20 access probes matched (snapshot write/delete/ACL/owner/append denied; read allowed; work Modify); hermetic Python 3.11.8 venv with `include-system-site-packages=false`, eight pinned wheels with hashes, offline install exit 0, `pip check` clean, `builder --verify` OK, **377/0/0** tests, `compileall` exit 0. Remote PR head `177cf62...`; GitHub API base `cc106b5...`, 11 changed files; diff SHA-256 `9d28fa70...07b7`.
- **Evidence.** Report `artifacts/ap7-inspector-run-20261123T175859Z/INSPECTION-REPORT.md` SHA-256 `47a9e1f67d56a73f88d4a062780ecf1d02771260023598a2883261b2a1780f0d`; Inspector evidence `18ab43b2d40aedd098e0fdb00c558895e2e1f2d9dfe06d3961f8569d698e443c`; JUnit `793cf5c86f5d177bf56c8442ba68234b95cc7a8ded6a0e393dec21e69d132b21`; corrected content recheck `62a8ac0164d99de1b334ced6603ba742cae9d1cb3604058e49db28fa3e3758d1` (39/39). Full hashes are in the report.
- **Residuals preserved (not downgraded).** D-4 remains **OPEN/ADVISORY** and non-blocking under the owner's D-008 disposition; no document explicitly states the `git archive`-bytes vs Git-blob contract (a partial CRLF/checkout note exists in `HANDOFF/00_READ_ME_FIRST.md`). D-2 old-root exposure remains owner-accepted non-blocking; custody is Owner-only and independently access-verified. D-3 remains preserved/unused.
- **Execution limitations disclosed.** The Inspector harness report-writer threw after the after-manifest check; the report was assembled from the Inspector evidence log (no substantive check lost). The GI-run content check had a case-sensitivity false negative; the corrected static recheck is 39/39. The preparer wrapper's fallback `INDEPENDENCE_NOT_ESTABLISHED` was caused by the missing result file, not by identity or read-only failure; the GI identity/access evidence is PASS.
- **D-008 status.** The D-008 addendum requirement for a fresh independent inspection of the integration snapshot is satisfied. D-008 remains **ACCEPTED with the disclosed D-2/D-4 residuals**; this decision does not claim ACL remediation.
- **Phase 5 entry evaluation (PHASE5_PLAN.md gates).**
  1. **MET** - D-024 report SHA-256 `539a38e708b885141cd91a2de754e7f95f297baa9ab3a467c89572b8e33df51b` and raw evidence hashes `b51fda69...e4f5`/`855f2cb2...5041` verified; D-027 primary evidence `7735b6a565f50cf7284b229f6a7075348754906e58c99098417112244c5d8c28` and JUnit `91bb5ab6d256ea786f56c1c45e303a09823a0baa0118543c50110fdf8617986a` verified. The acceptance records are committed; raw artifacts are local/gitignored and are traced by hash.
  2. **PARTIAL / BLOCKING** - hermetic Python 3.11.8, pinned hashes, no system-site-packages, reproducible offline install, full suite 377/0/0 and compileall are verified by AP-7; **preflight evidence for the current D-008 target is absent** (the only preflight JSONs are Phase 2-era 2026-11-04/05; AP-7 did not run `scripts/preflight.py`). D-008 is accepted with residuals, but this component of gate 2 is not closed.
  3. **MET** - D-028 records the owner-approved Phase 5 scope and frozen F1-F8 weights (100).
  4. **MET** - redaction cannot be disabled by API or config; negative tests and AP-7 content checks pass.
  5. **MET** - nested `AGENTS.md` authority/precedence is unambiguous.
- **Phase 5 verdict.** **`PHASE5_ENTRY_BLOCKED`** on the missing current preflight evidence. F1-F8 remain **NOT STARTED** (0/100). No merge, no Phase 5 implementation, no DEMO activation, no order construction/submission, no MT5 order, no account financial-field access.
- **CI at exact HEAD.** GitHub Actions runs `45214875542` (`guardian-ci`), `45214875514` (`CI - Test & Evidence Gate`) and `45214859520` (`guardian-ci`) all completed SUCCESS at `177cf62...`; check-runs `test`, `test (3.10)`, `test (3.12)` and `test` all success. CI is corroborating evidence only; the AP-7 local suite is the inspection result.
- **No code/ACL change.** Documentation-only acceptance record; no source, test, ACL, Git history rewrite or PR merge.

## D-032 — Phase 5 Gate 2 current preflight closure (2026-11-24)

- **Decision.** The current D-008 / Phase 5 Gate 2 preflight component is **CLOSED / MET** on the exact current PR #8 evidence. This supersedes D-031 only for its then-current Gate 2 status; D-031 remains immutable historical record of the 2026-11-23 inspection.
- **Current preflight evidence.** `artifacts/preflight-20261123T194424Z/preflight-20261123T194424Z.json` SHA-256 `1d80668eeb25b3c9e08c55c87391eb2e3e6707ec82a9141f3e0ac066d50a72bc`; 9/9 checks PASS, exit 0. Approved terminal `C:\\Program Files\\Aron Markets MT5\\terminal64.exe` build 6230, SHA `d17c4212…6dca`, server AronMarkets-Demo, exact symbol `XAUUSD.`. Isolated Python 3.11.8, eight pinned offline wheels, MetaTrader5 5.0.6231; no orders, credentials, or account financial fields accessed.
- **Independent review.** GuardianInspector independently verified the same preflight evidence: report SHA-256 `ced929a1…b9f2`; result SHA-256 `fa07fc49…5d5d`; verdict `PHASE5_ENTRY_READY`. All five Phase 5 entry gates were independently verified as MET.
- **Residuals preserved.** D-4 remains OPEN/ADVISORY and non-blocking; D-2 remains owner-accepted with no ACL remediation; D-3 remains preserved/unused; D-019 remains DEFERRED; `PHASE2-CLOCK-RECHECK-1` remains OPEN. A-04/A-05 status and safety boundaries are unchanged.
- **Scope.** This decision is documentation-only. F1-F8 remain NOT STARTED (0/100). No merge, Phase 5 implementation, DEMO activation, order construction/submission, LIVE trading, or authorization expansion is permitted by this record.
- **Consequence.** `PHASE5_PLAN.md` may now record Gate 2 as MET from the current evidence. A fresh independent inspection of the exact post-D-032 commit is still required before merge or Phase 5 implementation.

## Phase 5 F1 — External Inspector evidence intake (2026-11-24; administrative record, not a numbered decision)

- The owner supplied the body of report `PHASE5-F1-INSPECTION-e48729c`, which states verdict **PASS** for target `e48729cbd92df86b63d3941d67fdcb8635210bf9`, and supplied the declared report SHA-256 `f8b8ae53f70b1112fa36d5b2c822ffcd433ad0d86ee105891b3485e2d2d29854`.
- Registration: `evidence/external-inspector/PHASE5-F1-INSPECTION-e48729c-REGISTRATION.md`.
- **Integrity limitation:** original report bytes and detached sidecar were not provided as files; the declared digest could not be recomputed. Raw result JSON, test logs, compileall log, harness output and manifest were not independently checked. Inspector identity and frozen-snapshot claims are recorded as claims from the supplied report, not independently re-executed.
- GitHub Actions exact-target PR runs `45452649612` and `45452649554` were queried and both returned SUCCESS. CI status does not authenticate the report.
- **No acceptance decision is made here.** F1 remains **0/10 / INDEPENDENT ACCEPTANCE PENDING**; F2-F8 remain NOT STARTED; Phase 5 remains 0/100. Independent review of the registered evidence and its limitations is still required.
- PR #8 remains Draft and unmerged. No source/test/dependency/approval/trading change, order activity, or authorization expansion is made by this intake.


## D-033 — Replace local F1 Inspector setup with isolated GitHub Actions Inspector (2026-11-26)

- **Owner authorization:** the owner explicitly authorized design and execution of a GitHub-native alternative to the local Windows GuardianInspector setup.
- **Decision:** for Phase 5 F1 only, the required independent inspection execution context may be a separate ephemeral GitHub-hosted Windows runner/job with a newly created non-administrator local Windows account, distinct SID/logon token, and ACL-enforced read-only harness/frozen snapshot/evidence rather than a second account on the owner's local machine. The new method is specified in PHASE5_F1_GITHUB_INSPECTOR_PLAN.md.
- **Required controls:** exact-commit source archive; artifact SHA-256 verification; separate freeze and Inspector jobs/runners; separate writable test copy; separately pinned Inspector harness commit; contents/actions read-only token permissions; checkout credentials not persisted; no repository secrets passed to target tests; exact hash-verified wheelhouse and offline install; focused/full tests; compileall; independent black-box, static and mutation probes; raw evidence artifact and recomputed hashes.
- **Scope:** F1 only. F1 technical deliverables, frozen criteria, and 10-point weight are unchanged. No partial credit. F2-F8 remain NOT STARTED until F1 earns 10/10 under the new method.
- **Limitations:** this is independent CI execution, not a separate human reviewer or local Windows account/ACL proof. Hosted-runner network isolation is not claimed. Workflow/harness changes require a new inspection. Repository administration remains within the trust boundary.
- **Disposition:** method implementation is in progress; no F1 acceptance is recorded by this decision. The first successful run must be tied to its exact target commit and evidence artifact. PR #8 remains Draft/unmerged; no merge, trading, DEMO activation, or order activity is authorized.


## D-034 — Accept Phase 5 F1 on isolated GitHub Actions evidence (2026-11-26)

- **Decision:** F1 is **ACCEPTED / 10 of 10** on exact target commit `1cee6409d6bdf0355e80e7e93ba83e3d49efd1e5`, under the owner-approved D-033 inspection method.
- **Run:** GitHub Actions run [45893671363](https://github.com/nafeZ1361/ketabkhane-ai-xauusd/actions/runs/45893671363); freeze job `140162833609` and Inspector job `140162929296` both SUCCESS. Source TAR SHA-256 `e5f3eb806c0bf4f598dd2c1ab752ccfaa7d89d2d584bdee97edff05ca0c62125`.
- **Inspector harness:** immutable commit `9d0d8ed0bee62d7947a45cfab3c4b8c1aa03bec5`; workflow and launcher reviewed. Contents/actions permissions are read-only, checkout credentials are not persisted, and target child processes receive only an allowlisted environment without GitHub tokens or repository secrets.
- **Identity and boundaries:** ephemeral standard non-admin `GuardianF1Inspector` SID `S-1-5-21-3414932011-3134797172-3625386099-1003`, distinct from runner SID `S-1-5-21-3414932011-3134797172-3625386099-500`; all five write probes passed; account removed after evidence upload.
- **Reproducibility:** Python 3.11.8; all eight wheel hashes matched; offline installation and `pip check` passed. Focused tests **66/0/0**, full suite **443/0/0**, compileall exit 0. Black-box probes **11/11**, static findings **0**, mutation control detected the deliberate mutant, frozen manifest **253 files unchanged**.
- **Evidence integrity:** evidence artifact ID `15152603251`, ZIP SHA-256 `4a821504395909a2d77db8943d347d3bed05d8a12f36efaff73f0648325322b4`; all 25 SHA256SUMS entries independently recomputed and matched. Frozen artifact ID `15152478189`, ZIP SHA-256 `fd0d3dbc18e216083f3c7fc72ae43f658e5763daba0d01269e4b28530900fd43`. Full record: `PHASE5_F1_GITHUB_INSPECTOR_PLAN.md`.
- **Limitations preserved:** this is independent CI execution under D-033, not an external human reviewer or proof of a local GuardianInspector account/ACL on the owner's Windows machine. No network isolation of the hosted runner is claimed.
- **Consequence:** Phase 5 is **10/100**. F2-F8 remain NOT STARTED. This decision does not authorize PR merge, DEMO activation, order construction/submission, account financial-field access, or LIVE trading. PR #8 remains Draft and unmerged.


## D-035 — Phase 5 F2 fail-closed policy implementation (2026-11-27)

- **Scope:** Implement the frozen F2 deliverable from D-028: central fail-closed policy and authorization checks. No approval scope or trading capability is expanded.
- **Implementation:** `src/guardian/firewall/policy.py` and `tests/unit/test_firewall_policy.py` on `work/guardian-phase5-f2-policy-20261127`, based on accepted F1.
- **Policy:** only empty `POLICY_STATUS` is allowed in exact Phase-5 / DEMO context. DEMO execution/order operations, LIVE operations, account financial reads, unknown operations, malformed context and non-empty status payloads are denied. A-09 is Phase-12-only and cannot authorize Phase-5 actions.
- **Regression evidence:** GitHub Actions `guardian-ci` run `45895035484` SUCCESS; 468 full-suite tests passed; compileall exit 0. Python hosted runner was 3.11.9. This CI run is not an independent Inspector review.
- **Disposition:** F2 is **IMPLEMENTED / INDEPENDENT INSPECTION PENDING / 0 of 12**. No points are earned until a read-only Inspector independently passes the frozen candidate and evidence. Acceptance criteria are in `PHASE5_F2_POLICY_PLAN.md`.
- **Safety:** no approval file changed; no order construction/submission, MT5 execution, DEMO activation, LIVE mode, account financial-field access, PR merge, or changes outside the Guardian project.


## D-036 — F2 policy request-state revalidation hardening (2026-11-27)

- **Finding:** prior to independent inspection, a security review identified that a frozen `FirewallRequest` could be altered through low-level object mutation after construction. Authorization must not trust constructor-time validation alone.
- **Correction:** `authorize_request` now serializes and reparses the exact request before inspecting its operation or payload; every validation exception maps to DENY. Three adversarial tests cover schema-version injection, privileged-operation injection, and non-JSON payload injection.
- **Exact candidate:** `c35705ab1a3ee8bfc184eea3864402f98499da00`.
- **Evidence:** GitHub Actions run `45895338899` SUCCESS; full suite **471 passed**, compileall exit 0.
- **Disposition:** hardening is implementation evidence only. F2 remains **0/12 / INDEPENDENT INSPECTION PENDING**. No approval or execution scope is expanded.


## D-037 — Phase 5 F2 independent acceptance (2026-11-27)

- **Verdict:** ACCEPTED — F2 **12/12**. Phase 5 progress **22/100** (F1 10/10 + F2 12/12).
- **Exact target:** `a85bfc13ebb99ed034113540c7936ab57725341a`.
- **Independent evidence:** GitHub Actions run `45896771516` SUCCESS; Freeze job `140172493274`; Inspector job `140172600121`; immutable harness commit `0297a23415b15824f176067d355ba2c09aa95788`.
- **Results:** focused **28 passed**, full suite **471 passed**, both JUnit reports zero failures/errors/skips; compileall exit 0; independent black-box **15/15**; static boundary findings **0**; deliberately execution-permissive mutant detected (seven expected black-box failures).
- **Integrity:** frozen manifest **256 files stable**; source archive SHA-256 `30ee63f9be0b2615ceb9cf6ddc1bb83a8d461b1003546c42a6dde6121a743222`; evidence artifact `15154865015`, ZIP SHA-256 `fc7cf9a5273bcfbfc3e3b2c69d5eda59e9aa64d74a507857d2964d879f5bf0c8`; all 25 sidecar hashes independently recomputed and matched.
- **Inspector controls:** distinct non-admin ephemeral SID; harness/frozen/evidence writes denied; test-copy/temp writes allowed; eight pinned wheels verified; offline hash-locked install and pip check passed; temporary account removed.
- **Disposition:** F2 earns full **12/12**. F3–F8 remain NOT STARTED. No order construction/submission, MT5 connectivity, DEMO activation, LIVE trading, financial account-data access, approval mutation, or PR merge is authorized. PR #8 remains Draft/unmerged.
- **Limitations:** independent CI execution context is not an external human review and does not establish local Windows ACLs/account on the user's PC; hosted-runner network isolation is not claimed. Full evidence and exact hashes are recorded in `PHASE5_F2_POLICY_PLAN.md`.


## D-038 — Phase 5 F3 pre-registration (2026-11-27)
**Status:** PRE-REGISTERED; implementation not yet verified.
**Decision:** F3 will add a pure firewall-boundary risk validator. It will reconstruct/revalidate the supplied Phase 4 RiskSpec, independently recompute the maximum safe lot size using Phase 4 `position_size`, and fail closed unless the proposed Decimal lot size is within the recomputed bound and broker step/min/max constraints. The risk spec is supplied separately from untrusted request payload; equity/stop are explicit inputs. The validator returns a risk-validation decision only and does not authorize execution. F2 remains deny-by-default and unchanged.
**Safety boundary:** No A-04 account-field reads, account/broker/MT5 access, order construction or submission, DEMO activation, LIVE path, approval change, dependency addition, Phase 4 rule change or migration change. Provenance of equity/spec is explicitly not established by F3 and must be handled by a separately authorized future integration.
**Acceptance:** Frozen criteria in `PHASE5_F3_RISK_PLAN.md`; focused positive/negative/adversarial tests, F2 regression, static boundary scan, independent mutation detection, full suite/compileall, exact frozen snapshot, pinned Inspector and raw hash-verified evidence. No points until independent PASS.


## D-039 — Phase 5 F3 independent acceptance (2026-11-27)
**Status:** ACCEPTED — 12/12.
**Evidence:** Exact target `3f02fc28cc8dfb3685d75e037588493cbbf998c6`; independent workflow `45898985819` SUCCESS; pinned harness `0205030532305303941cdc58b05876182ec63fc0`; focused 35/0/0, full suite 506/0/0, compileall 0; black-box 10/10, static findings 0, mutation detected; frozen 259-file manifest stable; source TAR SHA-256 `a0b2c9b11d3b9bfddbfa198e9a998766cf14dba28a554ba8a62f6aa7ba2927e5`; evidence artifact `15154967843`, ZIP SHA-256 `00183d71ab05132de38cc4e5d93b95b1d0326bcafb59ad19234d41f8583c8f9c`, 25/25 sidecar hashes matched.
**Decision:** F3 is accepted at 12/12; Phase 5 progress is 34/100. The new module performs only pure arithmetic validation against a separately supplied RiskSpec and explicit inputs; it is not execution authorization and does not authenticate equity/spec provenance. A-04 remains absent; no account reads, MT5, orders, DEMO activation, LIVE path or PR merge. See `PHASE5_F3_RISK_PLAN.md` for complete evidence and limitations.


## D-040 — Phase 5 F4 implementation and security hardening — 2026-11-27

**Status:** IMPLEMENTED / INDEPENDENT INSPECTION PENDING — 0/15.

F4 implements the frozen restricted-worker and authenticated replay-resistant IPC boundary on branch `work/guardian-phase5-f4-worker-20261127`, based on accepted F3 HEAD `9a4113be8a5b16ebd141c2b429f40f6946c0688f`. The launcher uses Windows `CreateRestrictedToken` with `DISABLE_MAX_PRIVILEGE`, an anchored Python executable, one-shot stdin bootstrap, loopback-only IPC, per-launch HMAC-SHA256 key/session nonce, monotonic sequence numbers, freshness checks, authenticated handshake, and fail-closed lifecycle cleanup.

A first security review identified that UAC elevation type alone is not a valid restriction predicate. The implementation was hardened to verify `TokenHasRestrictions`; elevation type remains diagnostic only. No unrestricted fallback is permitted.

Acceptance is explicitly withheld until an independent Inspector verifies the exact frozen candidate, Windows token boundary, IPC replay/forgery resistance, lifecycle failure paths, mutation controls, full regression suite, compileall, and immutable evidence hashes. No F4 points are awarded yet.

Safety remains unchanged: no A-04 account reads, A-05 DEMO activation, MT5 connectivity, order construction/submission, LIVE path, approval mutation, merge, force-push or destructive operation.


## D-041 — Phase 5 F4 independent acceptance (2026-11-27)

**Status:** ACCEPTED — 15/15.

**Evidence:** Exact target `4e43e360351b5886720825234941cb454d6374ff`; independent workflow `46058148029` SUCCESS; `Freeze exact F4 source` job `140705579991`; `Independent F4 inspection` job `140705685452`; pinned harness `ce48e5994970d133f38633b171ce1b2037445a57`; focused 12/0/0, full suite 518/0/0, compileall 0; black-box 6/6, static findings 0, mutation detected; frozen 266-file manifest stable; source archive SHA-256 `a165d43985712b360f9a975434d6c492f65a6814fdcd70511545ec74b2aa180c`; inspector identity `GuardianF4Inspector`, separate from the runner account and removed after the run.

**Decision:** F4 is accepted at 15/15; Phase 5 progress is 49/100. The boundary is a restricted Windows worker with authenticated replay-resistant loopback IPC, an anchored interpreter, one-shot stdin bootstrap and fail-closed lifecycle; it grants no execution authority and contains no order, MT5, account or LIVE path. No merge: PR #10 remains Draft/open/unmerged. PR #8 is unchanged. F5 is not started.

**Limitations:** The worker has no execution capability by design (`F4_WORKER_NO_EXECUTION_CAPABILITY`); transport size bounds remain with the future caller gate. The F4 branch copy of `run_as_inspector.ps1` is unused by CI and still carries the environment-reset defect that was fixed in the pinned harness.


## D-042 — Phase 5 F5 independent acceptance (2026-11-29)

**Status: ACCEPTED — F5 15/15. Phase 5 progress: 64/100.**

- Exact inspected target: `de122c6da462b8b92cc29b768d8d99a297ac188d`.
- Independent workflow: `46278025391` SUCCESS; Freeze job `141393608327`; Independent F5 inspection job `141393686724`.
- Pinned independent harness: `e5c9f39ddf3fd5b3dc736c997987bbd0c79f3033`.
- Focused F5 suite: **13/0/0**; full Guardian suite: **527/0/0**; compileall exit 0.
- Static forbidden findings: **0**; mutation control detected; independent Inspector verdict **PASS**; Inspector identity was distinct from the runner and removed after evidence upload.
- Evidence artifact: `15316978067`; artifact digest `sha256:e85f63596034d0a4c89b409e4a6a3290232946b4c09f82ceebad567d9b7e6a5d`.
- Source probe verified the current-generation recovery test and the corrected recovery rule: any integer generation that is not the current generation is classified as stale; non-integer recovery input remains invalid. Missing/corrupt/non-canonical state fails closed to ACTIVE; persistence is verified after atomic replacement.
- Safety boundary unchanged: F5 is persistent safety state only; no order construction/submission, MT5 execution, account financial reads, DEMO activation, LIVE path or approval mutation.
- Workflow defect corrected before acceptance: the F5 Inspector push path had an incorrect Guardian directory spelling, preventing the push-triggered independent workflow from firing. The path filter was corrected and the acceptance run then executed on the exact frozen target.
- F5 earns full **15/15**. F6–F8 remain open. PR #11 remains Draft/open/unmerged; PR #8 and accepted F4 remain unchanged.


## D-043 — Phase 5 F6 independent acceptance (2026-11-29)

**Status: ACCEPTED — F6 15/15. Phase 5 progress: 79/100.**

- Exact inspected target: `7d90cfdf31e15677d922918a2c5d3a34b2af945f`.
- Independent workflow: `46279035100` SUCCESS; Freeze job `141397251419`; Independent F6 inspection job `141397313132`.
- Pinned independent harness: `83d12a57eb4b7a637a6395b8eb53d1fdfa00f1f8`; Inspector identity was distinct from the runner and removed after evidence upload.
- Focused F6 suite: **9/0/0**; full Guardian suite: **544/0/0**; compileall exit **0**.
- Static forbidden execution findings: **0**; mutation control detected; independent Inspector verdict **PASS**.
- Evidence artifact: `15317119070`; artifact SHA-256 `9e334e3fa6eae66b220da4219d5db1e2f75a0ef07e1f09fb10136763d0a769e6`; Inspector exit evidence **0**.
- F6 verifies that Phase 5 has no order construction/submission capability: execution/LIVE operation names are denied, policy exposes no order API, and an independent AST scan finds no calls to order_send/order_check/order_modify/order_close in Guardian production code.
- Safety boundary unchanged: no MT5 execution, account financial reads, DEMO activation, LIVE path, credentials, approval mutation or merge.
- F6 earns full **15/15**. F7 and F8 remain open. PR #12 remains Draft/open/unmerged; PR #11 remains Draft/open/unmerged; PR #8 unchanged.


## D-044 — Phase 5 F7 independent acceptance (2026-11-29)

**Status: ACCEPTED — F7 13/13. Phase 5 progress: 92/100.**

- Exact inspected target: `8288e95813d4812907f630df3e813de39901745b`.
- Independent workflow: `46280017465` SUCCESS; Freeze job `141400468591`; Independent F7 inspection job `141400549683`.
- Pinned independent harness: `c0a2a6ca71fa7e9463ced183e44443e31bf36c1e`; Inspector identity was distinct from the runner and removed after evidence upload.
- Focused redaction suite: **11/0/0**; focused audit-trail suite: **9/0/0**; full Guardian suite: **549/0/0**; compileall exit **0**.
- Static forbidden execution findings: **0**; redaction mutation detected; audit-integrity mutation detected; independent Inspector verdict **PASS**.
- Evidence artifact: `15317543341`; artifact SHA-256 `212d0bbb8555c168aeb1622c730a7b80e652a8b4d7764e9523d764455199b59c`.
- F7 provides mandatory nested redaction plus a cryptographic append-only audit chain with sequence, previous-hash linkage, canonical record hashing and an explicit seal that makes tail deletion detectable. A sealed trail refuses further append.
- Safety boundary unchanged: no order construction/submission, MT5 execution, account financial reads, DEMO activation, LIVE path, credentials or approval mutation.
- F7 earns full **13/13**. F8 remains open. PR #13 remains Draft/open/unmerged; PR #12 remains Draft/open/unmerged; PR #11 and PR #8 unchanged.


## D-045 — Phase 5 F8 final independent acceptance (2026-11-29)

**Status: ACCEPTED — F8 8/8. Phase 5 completion: 100/100.**

- Exact inspected target: `f098952ed0de97127d2ab7d502599049033f03ae`.
- Independent workflow: `46282000073` SUCCESS; Freeze job `141406094904`; Independent F8 Inspector job `141406183161` SUCCESS.
- Pinned independent harness: `b6028bc8ea12b388fb7d305cee2b6bcd53f9ad01`.
- Nine required focused suites: **183/0/0**; full Guardian suite: **549/0/0**; compileall exit **0**; adversarial probe exit **0**; static forbidden execution findings **0**.
- Mutation controls: execution-policy mutant detected (exit 1); audit-integrity mutant detected (exit 1).
- Inspector verdict: **PASS**. Distinct temporary non-admin Inspector identity verified against runner identity and removed after evidence upload.
- Evidence artifact: `15318457893`; ZIP SHA-256: `43d75990b17d17b9933d9f112a3f2f3d56ad7c302ad1791295a9db86116f878c`.
- F8 closes the Phase 5 verification gates only. No merge, DEMO activation, MT5 order submission, account financial reads, credentials, or LIVE capability is authorized.
- PR #14 remains Draft/open/unmerged; PR #13 remains Draft/open/unmerged; PR #12, PR #11 and PR #8 remain unchanged.

## D-046 — Phase 6 deterministic historical backtest scope pre-registration (2026-11-29)

- **Owner direction:** the owner instructed continuation of Guardian through final engineering completion. This entry registers the separate Phase 6 plan required by D-029; it does not derive or assign Phase 6 weights from prior phases.
- **Controlling plan:** `PHASE6_PLAN.md`. The plan freezes a deterministic, offline, read-only historical backtest of the existing `ema_cross_v1` M5 strategy using stored BID OHLC bars and explicit caller-supplied spread/point-size/slippage/commission assumptions; LONG entries pay ASK, LONG exits receive BID, SHORT entries receive BID, and SHORT exits pay ASK.
- **Acceptance:** B1–B11 are mandatory. In particular, next-bar-only fills, closed-bar timing, no-lookahead, deterministic report hashing, quarantined-run exclusion, static safety checks, full suite/compileall, and a genuinely independent read-only Inspector PASS on the exact frozen snapshot are required.
- **Non-authorization:** no optimization, ML, risk sizing, account financial reads, MT5 access, order construction/submission, DEMO/LIVE activation, new dependencies, destructive operations, or PR merge. No profitability claim is permitted.
- **Dependencies:** Phase 7 remains gated on Phase 6 independent acceptance; Phases 8–11 retain their existing registered plans and dependency order. Phase 12 remains separately governed by D-030/A-09 and its own blockers.
- **Status at registration:** plan registered; implementation and acceptance are NOT STARTED. The criteria are frozen before implementation and may only be changed by a new explicit owner decision, never silently edited after results are observed.

## D-047 — Phase 6 independent acceptance (2026-11-29)

**Status: ACCEPTED — Phase 6 B1–B11 PASS.**

- Exact frozen target `1f9db03cb157445d4567ed6fbd1ca2a40985bda0`; independent workflow `46286994967` SUCCESS (Freeze `141421790464`, Inspector `141421887187`).
- Pinned Inspector harness `659a622d7aacbaec6d4aec6a12ea87e6cbc6b1bb`; distinct non-admin Inspector identity; source snapshot read-only and unchanged.
- Focused tests 24/24; full Guardian suite 573/573; compileall exit 0; static forbidden findings 0; next-bar mutation detected (exit 1).
- Source manifest: 260 files, SHA-256 `4d2019c31b64967ace22337163a77c45cab585272d17124db18ddf33caa65702`. Evidence artifact `15320174199`, artifact digest `sha256:48d75edab89d70aa9904f50b90cae703a6cbb23b2d46b17868184d90df6b9423`; Inspector JSON SHA-256 `b664b2f77cbb2697758f3edb96eb17bd63365724ddede8d466db17576c1a0467`.
- Phase 6 remains offline/read-only research. No account financial reads, broker/MT5 access, order construction/submission, DEMO/LIVE activation, profitability claim, or PR merge is authorized.
- Phase 7's existing D-029 pre-registered plan is now unblocked. Phases 8–12 remain governed by their own plans, dependencies, and safety gates. PR #16 remains Draft/open/unmerged.

## D-048 — Phase 7 telemetry and alert contract pre-registration (2026-11-29)

- **Authority:** Phase 7 plan was already pre-registered under D-029 and became unblocked after D-047. This entry freezes its metric sources, types, units, validity rules, alert semantics and worker-state schema before implementation.
- **Controlling detail:** `PHASE7_PLAN.md`, section “Frozen telemetry contract — D-048”. Seven metrics: data quality, signal health, risk contract, process liveness, clock sync, safety boundary, storage health.
- **Clock:** one injected UTC observation time; alert timestamps share it. Heartbeat timeout is a required positive CLI input, never a silent default.
- **Failure policy:** missing, malformed, stale, future, contradictory or unverified inputs are DEGRADED/BLOCKED, never HEALTHY. Missing worker-state producer/file blocks.
- **Reproducibility:** canonical redacted input snapshot, source digests, deterministic report digest and stable deduplicated alert IDs.
- **Safety:** SQLite and audit trail read-only; no account financial fields, broker/MT5 APIs, order construction/submission, DEMO/LIVE activation, new dependency, or destructive action.
- **Status:** contract frozen; Phase 7 implementation may proceed. Acceptance still requires full suite, compileall, failure injection, evidence hashes and independent read-only Inspector PASS.


## D-049 — Phase 7 independent acceptance (2026-11-29)

**Status: ACCEPTED — all nine Phase 7 criteria PASS.**

- Exact frozen target: `a5efe8e72f78a493fb9d5e82e50a7f1bc816f1f1`.
- Independent workflow `46291217363` SUCCESS; Freeze `141435030665`; Inspector `141435100562`.
- Pinned Inspector harness `d36826eca589056e77ca09242693dae55bcc6884`; distinct non-admin identity; read-only ACL verified (read allowed/write denied).
- Source manifest: 270 files; SHA-256 `e94d0e0d1b30de3509ba9f0e17a43fbac6e077b25b3f058f17cec1cedda33255`; before/after equal.
- Focused 57/57; full suite 625/625; compileall 0; static forbidden findings 0; stale-heartbeat and audit-integrity mutation probes both detected; source unchanged.
- CI: `guardian-ci` `46291220856` SUCCESS; cross-version gate `46291220859` SUCCESS (Python 3.10 and 3.12).
- Evidence artifact `15322630784`, digest `sha256:4d1ddf2076ebe32f7bdb7a560adc785f6d87acc770241735fd48671628f4c044`; Inspector result JSON SHA-256 `ac80202c5d0534c052da27d597140f2198501554dbaa923a5cdfb71d8dd0728f`.
- Operational outputs: seven typed metrics; deterministic alerts and report digests; redacted input snapshot; JSON/Markdown reports and SHA-256 sidecars; atomic worker-state producer and authenticated restricted-worker heartbeat supervisor.
- Safety confirmation: monitor SQLite/audit inputs are read-only; no MT5/broker/account financial reads, order construction/submission, DEMO/LIVE activation, new dependency, destructive cleanup, or merge occurred. PR #17 remains Draft/open/unmerged.
- Phase 8 Integration is the next registered phase; this decision accepts Phase 7 only and does not authorize Phase 12 DEMO execution.


### D-049 verification addendum — latest Phase 7 snapshot (2026-11-29)

- Exact target: `66509a1861744230e8b3034c3fcafea6119d8fc7`.
- Independent workflow `46291735254` SUCCESS; Freeze job `141436636863`; Inspector job `141436705957`.
- The Inspector ran with a distinct non-admin identity, read-only source ACL, pinned independent harness, and successful identity/pin/PASS verification.
- Focused tests 57/57; full suite 625/625; compileall exit 0; static findings 0; stale-heartbeat and audit-integrity mutations detected.
- Source manifest: 271 files; SHA-256 `f84f1324f285c7b9bff33a173157f2008b2bce28e343fd5747b3fecf18e8547e`; before/after stable.
- Evidence artifact `15322497022`; SHA-256 `f1f9a08f83e484d197bcb020eaa48744a96ea5586b2b916bf99aad1ae9d93766`.
- This run re-verifies Phase 7 on the exact Phase 8 base commit; it does not inspect or accept Phase 8.

## D-050 — Phase 8 integration contract pre-registration (2026-11-29)

**Status: FROZEN BEFORE IMPLEMENTATION.** The controlling scope is `PHASE8_PLAN.md`, section “Frozen integration contract — D-050”.

- Compose only independently accepted Phase 5 firewall status policy and Kill Switch, Phase 6 deterministic offline backtest, and Phase 7 verified monitoring report.
- Recompute backtest results from typed bars plus mandatory explicit cost assumptions; never accept supplied trade outcomes or persist simulated trades.
- Require monitoring report integrity and HEALTHY status; require valid status-only firewall authorization and valid CLEAR Kill Switch state. Never mutate or recover safety state.
- Exact allow-listed schema versions, strict type checks, pinned software revision and complete provenance are mandatory.
- Stable integration ID/report digest is computed from canonical inputs; retries are deterministic. Evidence is create-once: identical retry is a no-op, conflicting content fails closed; no overwrite/delete.
- Any malformed, missing, stale, degraded, blocked or incompatible component produces BLOCKED with no partial success.
- **Non-authorization:** RESEARCH_READY is not a trading signal or permission. No MT5/broker, account financial reads, order construction/submission, DEMO/LIVE activation, new dependency, destructive action, or PR merge.
- All ten Phase 8 acceptance criteria remain open until tests, full suite, compileall, source/evidence hashes and independent read-only Inspector PASS succeed on one exact frozen snapshot.


### D-050 clarification — explicit integration clock and monitoring freshness

Before acceptance, the Phase 8 request was tightened to require a caller-injected timezone-aware observation instant and a positive explicit maximum monitoring-report age. A future-dated or stale HEALTHY monitoring report blocks; no wall-clock lookup or hidden age default is used. This is a clarification of the existing stale/contradictory-input fail-closed requirement, not a relaxation of the frozen acceptance criteria.


### D-050 provenance completeness clarification

The output manifest now exposes the full backtest cost/fill/position assumptions, the verified Phase 7 source-digest map (including config digest), and non-identifying runtime provenance (Python implementation/version, OS and architecture). All are covered by canonical hashes. This records implementation detail for the already frozen provenance criterion.


### D-050 configuration contract pin

The component-version allow-list now includes `config=1`; a valid HEALTHY Phase 7 report must include the 64-character SHA-256 of the source config file. Strict unknown-key/config parsing remains in the accepted Phase 7 settings loader.


### D-050 Kill Switch generation pin

The integration request now carries an explicit expected Kill Switch generation. A mismatch or invalid expected generation blocks before the backtest; no safety-state mutation or recovery is performed.


### D-050 cross-component scope binding

Integration now rejects historical bars with an incompatible market schema and requires the verified Phase 7 monitoring snapshot to match the backtest symbol/timeframe exactly. Cross-scope composition blocks before computing or publishing a backtest result.


## D-051 — Phase 8 technical verification evidence (2026-12-02)
**Status:** TECHNICAL GATES PASS; FORMAL ACCEPTANCE PENDING.
**Evidence:** Inspector run #70 passed on exact branch HEAD `dda96a341dc508e44b1f4aa96889e1a5c6b01e22` (22 focused, 647 full, compileall 0, static findings 0, read-only write probe denied, 292-file source manifest stable). Inspector run #71 passed on synthetic PR merge candidate `1a267f44f6f7c93c6da246eaede15dd7a4f64c04` with the same results. Both artifact and embedded result JSON SHA-256 values were independently recomputed and matched the GitHub artifact metadata; exact digests are recorded in `PHASE8_PLAN.md`. CI passed on the branch HEAD for Python 3.10, Python 3.12 and guardian-ci.
**Boundary:** These results establish technical verification only. This entry does not declare Phase 8 formally ACCEPTED, does not authorize Phase 9, and does not authorize PR merge. Because this evidence record changes the inspected source tree, CI and the read-only Inspector must be rerun against the resulting exact HEAD before a formal acceptance decision.


## D-052 — Phase 8 technical acceptance (2026-12-02)

**Status: ACCEPTED — all ten frozen Phase 8 acceptance criteria are satisfied.**

- Exact Phase 8 branch snapshot: `cf3119a79e0ed64de763371290d0569c31abc19e`; independent push Inspector run #81 passed (22/22 focused, 647/647 full suite, compileall 0, static findings 0, 292 source files, stable manifest, all-source read-only write probe denied, distinct non-admin Inspector identity).
- Exact GitHub synthetic PR merge candidate: `89bd1b67bbd05882efc5cde3985bdc9e4b489310`; independent PR Inspector run #82 passed with the same results. CI Test & Evidence Gate passed on Python 3.10 and 3.12 (120/120 each); guardian-ci passed.
- Both Inspector artifact ZIP digests matched GitHub metadata; all seven embedded manifest entries and result JSON sidecars were independently recomputed and passed. Source manifest SHA-256: `38752cb4fe00d390c0bc4fd673605c2708f7f4e73f96550d9c4043fd319cddca`.
- The acceptance evidence and exact run references are recorded in PR #18, D-052. This decision does not authorize merge or Phase 9.
- Safety boundary remains unchanged: no MT5/broker access, account financial reads, order construction/submission, DEMO/LIVE activation or trading permission. `RESEARCH_READY` is research orchestration only.


## D-053 — Phase 9 independent audit and Phase 10 remediation scope (2026-12-02)

**Phase 9 verdict: `AUDIT_COMPLETE_WITH_FINDINGS`.** The independent audit completed on the exact accepted Phase 8 source snapshot `517e644e431da4e8489a437665f3393576285465`, using pinned Inspector harness `43ccd4184bfc6d66e2b1c1b8f1a8e5474ed44ab3`.

- Final pinned Inspector workflow `46899217027`: SUCCESS; Freeze and Inspector jobs passed.
- Final Phase 9 CI workflow `46899222592`: SUCCESS on Python 3.10 and 3.12.
- Results: 286 focused tests, 647 full tests, compileall 0, hash-locked install/pip check 0, 4/4 mutation probes detected, read-only probes denied 30/30 directory writes and 292/292 file writes, 273-file source manifest unchanged.
- Source manifest SHA-256: `fb7c74d4d64364a90690e93245159ac47f430984d3e6ae826a0e517e857b7901`.
- Findings: nine MUST-FIX documentation/state inconsistencies, enumerated in `PHASE10_PLAN.md`; one ADVISORY remains: Phase 1 is provisional pending human sign-off.
- Evidence is retained outside the Guardian source tree under repository-level `evidence/phase9/`; report and artifact hashes are recorded in the Phase 9 report and PR #23.
- Independence is automated technical separation using a distinct non-admin Inspector identity; no external human review is claimed.

**Phase 10 activation:** opened only for the nine D-053 MUST-FIX documentation/state findings. No unrelated code changes, optimization, dependency expansion, destructive data operation, or safety-boundary change is in scope. Phase 1 provisional status remains unresolved pending human sign-off.

Safety unchanged: no MT5/broker access, account financial reads, order construction/submission, DEMO/LIVE activation or PR merge. PR #18 and PR #23 remain Draft/open/unmerged.


## D-054 — Phase 10 remediation acceptance (2026-12-02)

**Decision: ACCEPT Phase 10.** All nine MUST-FIX documentation/state inconsistencies from Phase 9 D-053 are corrected and independently verified. The Phase 9 ADVISORY `PHASE1-PROVISIONAL` remains open pending human sign-off and is not waived by this decision.

- Phase 10 branch Inspector run `46907632034`: SUCCESS on branch snapshot `4cbaf6fc62be0ec24ea6137a72b8824d7b61e5de`.
- Phase 10 PR Inspector run `46907645115`: SUCCESS on synthetic merge candidate `ac9c16f498b84bd4305479859fc135c31547b38f`; pinned harness `2bfbb7faf83f0640798325b9c58de4815b212d4d`.
- Focused/full tests: `286/286` and `647/647`; compileall 0; hash-locked install/pip check 0; mutation probes 4/4 detected.
- Read-only probes denied 30/30 directory writes and 292/292 file writes. Distinct non-admin Inspector identity verified. The 273-file source manifest remained unchanged before/after inspection.
- CI runs `46907645151` and `46907645114` both SUCCESS.
- Evidence artifact `15616439542`, ZIP SHA-256 `a473e568c207eccc692ae9dcf4405f1b7cc200507c91aee898ca0fd69772d1d1`; all 12 manifest entries verified. Report hashes and full results are recorded in `PHASE10_PLAN.md` and PR #24.
- No Guardian runtime behavior, dependencies, migrations, data, or safety boundaries changed.

No MT5/broker access, account financial reads, order construction/submission, DEMO/LIVE activation, external human-review claim, or PR merge. Phase 11 is not started and requires separate owner direction. PR #24 remains Draft/open/unmerged.


## D-055 — Phase 1 owner acceptance (2026-12-02)

**Decision: Phase 1 ACCEPTED.** The project owner explicitly approved Phase 1 based on the independent final review `reports/AUDIT-PHASE1-F7F8.md`, which records all seven checks PASS, F7/F8 closed, 93 tests passed, and no MUST-FIX findings.

**Accepted residual risks (WORTH CONSIDERING; retained, not silently closed):**
- **W1:** `scripts/preflight.py` has no direct automated test; its current call to `build_resolver_service` is correct, but a future entry-point refactor could bypass that wiring.
- **W2:** `expected_company` remains optional in the service constructor signature; current configuration rejects blank values, but a future additional construction site could omit the gate.
- **W3:** the two wiring tests cover config-to-service construction, not the `scripts/preflight.py` entry point itself. Documentation wording was corrected to avoid claiming end-to-end coverage.

The audit's separate schema-version note (`preflight.py` evidence schema version 1 versus contract schema version 2) remains disclosed as an observation; it was not one of the three W1–W3 Worth Considering items and was not changed by this acceptance.

**Owner authorization provenance:** explicit approval was given by the project owner in the ChatGPT conversation on 2026-12-02. This entry records that instruction; it does not claim a GitHub review, cryptographic signature, or approval by an independent Inspector.

**Effect:** removes the Phase 1 provisional owner-signoff gate. This decision does not authorize PR merge, DEMO activation, account-financial reads, order construction/submission, LIVE operation, or Phase 12 execution. Existing safety and approval boundaries remain unchanged.


## D-056 — Phase 11 engineering readiness acceptance (2026-12-02)

**Decision: Phase 11 ACCEPTED for engineering/readiness scope.** The final PR snapshot was independently inspected with the pinned read-only Inspector and passed. CI and Phase 11 readiness evidence also passed on the same inspected snapshot. The Inspector reported no findings after validating the D-055 Phase 1 owner decision.

**Evidence:** Inspector run `46922086061`; Guardian CI `46922085986`; readiness evidence `46922085981`; Inspector artifact `15629505970` (SHA-256 `13a5fe9805948726df22e839c3a8e5587bd7674fac47b2d955cd54eb815d2d4b`).

**Scope:** This acceptance covers engineering/readiness completion only. DEMO execution remains disabled; A-04 and A-05 remain unchanged/not granted; LIVE operation remains prohibited; no broker/MT5/account/order operation was performed; Phase 12 is not authorized by D-056. Phase 12, if pursued, requires its separate authorization and inspection gates under D-030/A-09.

## D-057 — Phase 12 boundary and gate hardening (v2): authorization as data, not as booleans (2026-12-02)

**Decision: the Phase 12 boundary and gate are re-frozen at `phase12.execution_boundary.v2`.** This is an engineering hardening decision taken by an automation agent. It grants nothing: no approval is created, no risk contract is accepted, and Phase 12 execution remains unauthorized.

**Defects closed.** All were reproduced before the change and are pinned by tests afterwards:

1. *Caller-supplied authorization booleans.* v1 accepted `a09_present`, `a09_hash_valid`, `risk_data_authorized`, `demo_window_authorized` as evidence, so a caller could assert its own authorization. v2 deletes them; the request carries the append-only records, whose digests, links, type, phase, scope, window, expiry, prerequisites and single-use state are recomputed by `scripts/phase12_boundary.py` with `scripts/phase12_records.py`.
2. *Exception instead of decision.* Malformed input (naive timestamp, `None` account, string window, `float('inf')` or `Decimal('NaN')` stop distance) raised out of the contract, leaving no decision at all. The contract now denies with a deterministic reason and never raises.
3. *Fail-open on infinity.* A stop distance of `Decimal('Infinity')` satisfied `stop_loss_points <= 0` as false and produced `allowed=True`. Numeric fields are now type- and finiteness-checked before comparison.
4. *Trust of an unverified chain root.* `phase12_gate._chain_intact` compared one link without verifying the parent digest. The gate now verifies every record and every link in the complete chain.
5. *Substring "frozen" test.* `boundary_contract_frozen` only looked for a version literal in the source text, so any edited file containing it passed. It now compares the module digest against `evidence/phase12/risk-manifest.json`.
6. *Boolean gate surface.* `evaluate_phase12_gates(...)` accepted seven booleans and returned PASS for truthy strings. It is replaced by `evaluate_phase12_gate(root)`, which derives every prerequisite from repository state.

**Evidence (local, this candidate).** Focused Phase 12 suite 181 passed / 0 failed; full Guardian suite 828 passed / 0 failed; `compileall src scripts tests` exit 0; `scripts/phase12_manifest.py --check` exit 0; `scripts/phase12_gate.py` exit 2 with `EXECUTION_AUTHORIZATION_MISSING`, `EXECUTION_AUTHORIZATION_UNUSABLE`, `RISK_DATA_CONTRACT_MISSING`, `INSPECTOR_PASS_MISSING`. Manifest digest `ff911840a1758f49200b605c4021be69827127b9cd177c5a50bfff691f811c75`.

**A-09 is intact but unusable.** Its digest and chain link verify; it predates the record schema and declares neither `record_type` nor `single_use` nor machine-checkable scope/expiry. Denying it is the intended fail-closed outcome. Historical A-08/A-09 are unchanged and were not rewritten.

**Not authorized by this decision:** DEMO execution, A-04, any risk contract, LIVE/CONTEST operation, MT5 connection, account-financial reads, order construction or submission. Phase 12 stays BLOCKED until the owner chooses a risk path and a fresh independent Inspector PASS exists on the exact candidate SHA.


## D-058 — Modular offline risk experiment and stop-defined replay (2026-12-04)

**Decision: add an isolated, experimental stop-defined replay to make risk tests measurable in R units.** This is an engineering/research decision only. It does not activate or approve any risk value, execution mode, account access, or trading permission.

**Implementation**
- Added `src/guardian/domain/backtest_stops.py` as a separate engine; the existing accepted `backtest.py` reference engine is unchanged.
- The experimental stop is ATR-SMA: simple rolling mean of true range over 14 closed M5 bars, multiplied by a configurable test multiplier (default 1.5). These are experiment defaults, not a selected or approved trading rule.
- Signals are calculated from closed bars and filled no earlier than the next bar open.
- Long stops use BID lows; short stops use ASK highs reconstructed from BID OHLC plus recorded spread. Gap-through-stop exits use the worse open.
- Each trade exports gross R, cost R, net R, initial stop-risk distance, stop level, and exit reason. Spread, two-sided slippage, and round-trip commission are included once in cost R.
- Added deterministic tests for repeatability, R export, ATR history boundary, insufficient history, invalid spec/data, and separation from the reference engine.
- Registered the new engine and tests in the Phase 12 manifest.

**Exact candidate evidence:** `266e4e45e4ac95c622249085346e10b84822edcc`.
- CI Test & Evidence Gate: run `47200848341`, Python 3.10 and 3.12 both PASS, 120/120 each (evidence artifacts use the GitHub PR merge-preview SHA; do not describe them as raw branch-SHA artifacts).
- Guardian CI: run `47200848349` PASS; push run `47200842047` PASS; full suite and compile step passed.
- Phase 11 readiness evidence: run `47200848350` PASS.
- Phase 11 independent Inspector: run `47200848348` PASS.
- Phase 12 independent Inspector: run `47200848344` PASS; exact target SHA matched; independence ESTABLISHED; 364 tests, 0 failures, 0 errors, 0 skipped; manifest and all five mutation probes PASS. Acceptance gate is `ELIGIBLE_FOR_OWNER_REVIEW`, not owner acceptance.

**Limitations and blockers**
- The repository contains synthetic fixtures only; no validated historical XAUUSD dataset with reliable spread/cost provenance was available in this run. Therefore no real-market comparison or ranking of the six equity percentages, fixed USD caps, aggregate caps, or adaptive multipliers has been completed.
- The OHLC stop engine cannot reconstruct the true tick path within a bar; its results are research approximations. It does not model swap, market impact, contract/tick value, account-currency P/L, or broker-specific stop rules.
- The 8-hour timebox is reserved for offline/Shadow validation only; it is not evidence of long-term profitability.
- 0.25% remains a comparison baseline only. All other parameters remain test-only.
- A-04 remains absent; account financial reads remain prohibited. DEMO execution remains unauthorized. LIVE/CONTEST remain forbidden. No MT5/account access or trade execution occurred.
- Phase 12 formal owner acceptance remains pending; Phase 13 remains gated. PR #26 remains Draft/open/unmerged.


## D-059 — Expose the Pine range-filter smoothing switch

**Status:** CI PASS on exact candidate `a9de1e9045cf1b84620e676aa9ba9ad40779399e` (run `49013730653`); independent Inspector and exact Python 3.11.8 local run pending. No acceptance claimed.

**Decision:** Extend the isolated research helper `range_filter` with an explicit `smooth: bool = True` argument. When true, preserve the current conditional-EMA range path. When false, use the original `ranges` series directly, matching the source expression `r = smooth ? rng_smooth : rng_`. Keep Type 1/Type 2 transitions, average-filter behavior, and all existing call sites unchanged.

**Pre-registered acceptance criteria**
1. Existing calls without the new argument retain their current output.
2. A deterministic fixture with `smooth_period > 1` distinguishes smoothed and raw range paths and pins the expected filter/band outputs.
3. Focused indicator tests, full Guardian suite, and `compileall` pass under the repository's Python 3.11 CI workflow.
4. No production signal/backtest integration is added; no lookahead, account, MT5, order, DEMO, or LIVE capability is introduced.
5. Exact-head CI is evidence only. Independent Inspector review and formal acceptance remain separate.

**Scope note:** This closes one documented API divergence only. It does not complete the Pine port or authorize use of the draft indicators in production.

## D-060 — Preserve complete bar revision identity and batch atomicity (2026-12-29)

**Status:** PRE-REGISTERED IMPLEMENTATION CANDIDATE. This is an engineering/data-integrity change, not phase acceptance and not a market-data validation claim.

**Decision:** Keep the delivery branch's canonical MarketBar v2 digest and strengthen MarketStore around it. The persisted current bar and every new revision must retain the full data identity, including spread_points and real_volume. The revision ledger receives an additive payload sidecar; legacy revision payloads are marked LEGACY_UNKNOWN because their values cannot be reconstructed safely. Repeated timestamps within one input batch are reconciled in input order and must not produce duplicate primary-key inserts. Bars, revision rows, and revision payload rows are one transaction and roll back together.

**Pre-registered acceptance criteria**
1. A spread-only change updates the current bars.spread_points value and creates a captured revision payload.
2. A real-volume-only change updates the current bars.real_volume value and creates a captured revision payload.
3. Identical duplicate timestamps in one batch produce one insert and one unchanged result; differing payloads for the same key are applied in input order and recorded as revisions.
4. Existing legacy revision rows migrate to LEGACY_UNKNOWN; no historical spread or real-volume values are invented.
5. A legacy digest is upgraded only when every persisted payload field matches the incoming bar; this is not counted as a market-data revision.
6. Failure while writing the payload sidecar rolls back the bars and revision writes from the same batch.
7. Focused migration/storage tests, full Guardian tests, and compileall pass on the exact candidate; Windows CPython 3.11.8 CI evidence is required.
8. No changes to broker access, account data, signals, risk policy, firewall authority, MT5 execution, or DEMO/LIVE permission.

**Scope:** additive migration 0005_bar_revision_payloads.sql; MarketStore.upsert_bars; focused regression tests. Historical migrations 0001–0004 remain untouched.

## D-061 — Preserve strict duplicate-batch rejection at the storage boundary (2026-12-29)

**Status:** ACCEPTED implementation clarification for D-060; no phase acceptance is implied.

**Decision:** A direct call to MarketStore.upsert_bars containing duplicate (symbol, timeframe, UTC timestamp) identities must raise sqlite3.IntegrityError before persistence and leave bars, bar_revisions, and bar_revision_payloads unchanged. MarketDataService remains responsible for classifying/deduplicating duplicate source candles before calling the store. This preserves the existing fail-closed storage contract and existing regression test; D-060's proposed input-order deduplication criterion is withdrawn.

**Verification requirement:** the duplicate-batch regression must prove zero partial rows across all three tables and no open transaction. The new revision-payload functionality must not weaken that boundary.

## D-062 — Recover payload only for the exact current revision during migration (2026-12-29)

**Status:** ACCEPTED implementation clarification for D-060; no phase acceptance is implied.

**Decision:** During migration 0005, a historical revision may be marked CAPTURED only when its complete revision identity (symbol, timeframe, UTC timestamp, content digest) exactly matches the current bars row. In that case the current row supplies the recorded spread_points and real_volume. All older/non-current revisions remain LEGACY_UNKNOWN. Do not infer missing values from adjacent revisions, defaults, or broker assumptions.

**Reason:** The pre-migration current bars row stores spread and real volume, but bar_revisions did not. This permits recovery of exactly one known revision per candle without fabricating historical values.

**Verification requirement:** migration tests must prove exact-current-revision recovery and preservation of unknown older revisions, with no mutation of bars or bar_revisions.

## D-063 — D-060 candidate CI evidence (2026-12-29)

**Status:** CI PASS; independent Inspector acceptance pending.

- Exact tested commit: `2aa8a11f4c2c4861c8e614ba1f09965f65ff3e48` on `delivery/guardian-audit-20261229`.
- Guardian CI run `52580369903`, job `162695436420`: SUCCESS.
- Windows `windows-latest`, CPython 3.11.8 x64; pytest progress confirms 1,261 passed, 0 failed, 0 skipped; `python -m compileall -q src scripts tests` succeeded.
- Evidence: `evidence/d060_storage_ci_20261229.md`; SHA-256 `08449f6aea32889f5385b72afd4b01e7f2b9ada687cd2848491b750a6776b552`.
- This is not independent Inspector acceptance, market-data validation, phase acceptance, profitability evidence, or execution authorization.

## D-064 — Reject standalone CLEAR after kill-switch marker loss (2026-12-29)

**Status:** IMPLEMENTATION CANDIDATE / CI PENDING; independent F5 Inspector acceptance remains pending.

**Decision:** When the active/CLEAR marker is absent, a canonical ACTIVE record may still be honored because it only denies. A canonical CLEAR record without its matching marker is ambiguous and must be treated as ACTIVE. This prevents marker deletion or loss from silently clearing the persistent kill switch in a fresh store/process.

**Regression:** after a valid ACTIVE→CLEAR recovery, delete only the marker and construct a fresh store. Both `read().active` and `is_active()` must return true.

**Scope:** `src/guardian/firewall/kill_switch.py` and its focused unit test only. No execution capability, MT5 access, account access, DEMO/LIVE permission, or approval state is added.

## D-065 — D-064 kill-switch marker-loss CI evidence (2026-12-29)

**Status:** CI PASS; independent F5 Inspector acceptance pending.

- Exact tested commit: `0e8cc753cde8b79cb4af76d968d346a270e5f7b8` on `delivery/guardian-audit-20261229`.
- Guardian CI run `52581419418`, job `162699039347`: SUCCESS.
- Windows `windows-latest`, CPython 3.11.8 x64; pytest progress confirms 1,262 passed, 0 failed, 0 skipped; `python -m compileall -q src scripts tests` succeeded.
- Evidence: `evidence/d064_killswitch_marker_loss_ci_20261229.md`; SHA-256 `88de7b66089aab619d4de027469ad4ffead08bbe584167da20ff432f97237c7d`.
- This does not resolve or conceal the separately reproduced total-persistence-failure limitation and is not an independent Inspector PASS.

## D-066 — Bind Phase 8 integration to persisted kill-switch state (2026-12-29)

**Status:** IMPLEMENTATION CANDIDATE / CI PENDING; Phase 8 historical acceptance is not silently rewritten.

**Decision:** IntegrationRequest must carry the exact KillSwitchStore, not a caller-supplied KillSwitchState value. run_integration reads the persistent state at invocation, validates the expected generation, and re-reads after backtest computation. A caller-constructed CLEAR state is rejected; a state that changes during the backtest produces BLOCKED rather than a stale RESEARCH_READY envelope. INTEGRATION_SCHEMA_VERSION is bumped to 2 because the request contract changed.

**Regression:** reject a forged CLEAR state, observe an activation made after request construction, and block when activation occurs during the backtest.

**Limit:** this improves provenance and stale-state detection in the research integration boundary. It is not a distributed execution lock and does not resolve total storage failure across processes. No trading capability is added.

## D-067 — Active kill-switch state dominates stale generation diagnostics (2026-12-29)

**Status:** IMPLEMENTATION CANDIDATE / CI PENDING.

**Decision:** In the integration gate, a persisted ACTIVE state is the primary deny reason and must be evaluated before the caller's expected-generation comparison. A concurrent activation necessarily advances the generation; returning only GENERATION_MISMATCH would obscure the actual active deny state. CLEAR states still require a valid positive expected generation and exact generation match.

**Regression:** the activation-after-request test expects `KILL_SWITCH_ACTIVE`; the separate stale-generation test continues to expect `KILL_SWITCH_GENERATION_MISMATCH` for a CLEAR state.

## D-068 — D-066/D-067 persisted kill-switch integration CI evidence (2026-12-29)

**Status:** CI PASS; Phase 8 re-acceptance and independent Inspector review pending.

- Exact tested commit: `fb2f11d1b4460685a58c90eaef4d3163279d7695` on `delivery/guardian-audit-20261229`.
- Guardian CI run `52582537594`, job `162702915382`: SUCCESS.
- Windows `windows-latest`, CPython 3.11.8 x64; pytest progress confirms 1,265 passed, 0 failed, 0 skipped; `python -m compileall -q src scripts tests` succeeded.
- Evidence: `evidence/d066_persisted_killswitch_integration_ci_20261229.md`; SHA-256 `859f8ead0608d5debbebd4b2c57f3b83baa24c573365eca5007ddc35952fffd1`.
- This does not resolve total persistence failure, establish a distributed execution lock, re-accept Phase 8, or grant execution authority.

## D-069 — Keep PR #41 Inspector blocked pending process isolation (2026-12-29)

**Status:** BLOCKED; owner approval required for root-level workflow changes.

**Finding:** PR #41's trusted inspector imports candidate code into the same Python process. Separate checkout directories do not isolate the candidate from the trusted process, user token, environment, or writable runner filesystem. The custom workflow is manual-dispatch only and has no exact-SHA Inspector artifact. The two ordinary PR checks are root A2.5 tests, both failing because `data/sample_300k.tsv` is absent (118 passed / 2 failed on each of Python 3.10 and 3.12); they are not Inspector evidence.

**Required remediation:** execute candidate behavior in a distinct restricted process identity or disposable isolated environment; make trusted code and candidate source read-only to the child; allow writes only to a scratch state directory; remove secrets and network access; have the trusted parent validate process identity, exact target commit/tree, state files and output; and let only the parent write the attestation artifact. Add adversarial tamper tests.

**Scope:** the required workflow files are at repository root (`.github/guardian-inspector/f5_trusted_inspector.py` and `.github/workflows/guardian-f5-trusted-inspector.yml`). The nested Guardian rules prohibit editing outside `ایجنت/xauusd-guardian/` without a specific owner-approved task. No such root-level edits or merge were made.

**Evidence:** `reports/INSPECTOR_TRUST_BOUNDARY_FOLLOWUP_2026-12-29.md`; SHA-256 `fbf4592b33e71464a69a4d2f3716daf75472784e79f1503a464232a881cac581`.


## D-070 — Combined Kill Switch activation-failure remediation CI evidence (2026-12-29)

**Status:** IMPLEMENTATION CANDIDATE / GUARDIAN CI PASS / INDEPENDENT F5 INSPECTOR PENDING.

- Exact tested commit: `957bfca734d3bcd3573c9a02695972d4ea9667fe` on `delivery/guardian-audit-20261229`.
- Remediation: invalidate and flush a pre-existing CLEAR marker before attempting atomic ACTIVE replacement; add a regression for marker replacement failure plus canonical fallback failure, with a fresh-store ACTIVE assertion.
- Integration regression: an ACTIVE persisted Kill Switch must return BLOCKED before `run_backtest` is called.
- Guardian CI run `52603263785`, job `162774360675`: SUCCESS; Windows Server 2025 runner, CPython 3.11.8 x64; Tests step SUCCESS; Compile step SUCCESS (`python -m compileall -q src scripts tests`).
- The retained job log does not expose a numeric pytest summary and the run produced no artifacts; therefore the exact full-suite test count is **NOT_VERIFIED**. The report's 25/25 focused isolated test claim is not independent Inspector evidence.
- The total durable-write-failure limitation remains explicit. The patch does not establish a distributed execution lock or an independent trust boundary.
- No merge to `main`, MT5 connection, account read, order operation, DEMO/LIVE execution, or authority change.

Evidence: [Guardian CI run 52603263785](https://github.com/nafeZ1361/ketabkhane-ai-xauusd/actions/runs/52603263785).

## D-071 — Evaluate stops on the next-bar entry candle and record the actual exit index (2026-12-31)

**Status:** IMPLEMENTATION CANDIDATE; local focused tests PASS; exact-head Windows/Python 3.11.8 CI and independent review PENDING.

**Finding:** On PR #48 pre-remediation HEAD \`b9272dd3d8f6496ccd1a8dfae189fce67d52464f\`, \`run_backtest\` skipped all stop/target checks on the candle whose open filled the signal, although the position existed from that open. A gap or later OHLC excursion through the stop on the entry candle was therefore ignored. Separately, \`close_position\` passed \`entry_index\` to \`record_exit\` for opposite-signal and end-of-data exits, so \`bars_held\` was recorded as zero regardless of the actual exit candle.

**Decision:** Evaluate stop/target conditions when \`index >= entry_index\`, including the entry candle after its next-bar-open fill. Pass the actual exit candle index to \`record_exit\`: \`index + 1\` for an opposite-signal close at the next candle open and \`len(bars) - 1\` for end-of-data close. Preserve the existing conservative stop-first rule when both stop and target are touched within an OHLC candle.

**Regression coverage:** five tests cover long gap-through-stop on the entry candle, long intrabar stop after entry open, short gap-through-stop on the entry candle, opposite-signal holding duration, and end-of-data holding duration.

**Verification:** Applied to a fresh scratch copy of the exact pre-remediation candidate files. Environment: Linux container, CPython 3.13.5, pytest 9.0.2. \`PYTHONPATH=src python -m pytest -q tests/unit/test_backtest.py\` → **29 passed**, exit 0. \`PYTHONPATH=src python -m compileall -q src scripts tests\` → exit 0. Patch SHA-256: \`b50ef87ad562bd518f3a6cd683f7f9b5c17b8d022a8056b514df657d607215f1\`.

**Limits:** This is not a full-suite result, not a Windows/Python 3.11.8 exact-HEAD result, not an independent Inspector result, and not market-data or profitability validation. No MT5 connection, account read, order operation, DEMO/LIVE execution, or authority change.

## D-072 — Resolve opening gaps before later intrabar stop/target touches (2026-12-31)

**Status:** IMPLEMENTATION CANDIDATE; local focused tests PASS; exact-head Windows/Python 3.11.8 CI and independent review PENDING.

**Finding:** During independent review of D-071, the intrabar resolver was found to check the candle's full stop-side range before checking whether the candle OPEN had already gapped through the take-profit level. For a long position, an open above target followed by a later low below stop was incorrectly classified as STOP_LOSS; the short-side inverse had the same ordering defect. The opening event is known to precede the later OHLC range, so this was not an ambiguous same-bar path.

**Decision:** Preserve immediate opening-gap stop checks first. Then evaluate an opening gap through take-profit before inspecting the later candle range. If the open is between levels and both stop and target are touched within the candle's remaining OHLC range, preserve the conservative stop-first policy.

**Regression coverage:** two tests cover long and short opening gaps through take-profit where the same candle later spans the stop. The tests assert the exit reason and opening-price fill adjusted for slippage.

**Verification:** Applied to the exact PR #48 D-071 source/test files in a clean scratch package. Environment: Linux container, CPython 3.13.5, pytest 9.0.2. \`PYTHONPATH=src python -m pytest -q tests/unit/test_backtest.py\` → **31 passed**, exit 0. \`PYTHONPATH=src python -m compileall -q src scripts tests\` → exit 0. D-072 patch SHA-256: \`fe9761a4ac6ed4a56c530bf5b519433ecd0fd66fbc81d148f5c1cc9a0282bbc6\`.

**Limits:** No full-suite result or Windows/Python 3.11.8 result is claimed for this commit yet. Independent review remains pending. This is a deterministic OHLC research-model correction, not market-data validation or profitability evidence. No MT5 connection, account read, order operation, DEMO/LIVE execution, or authority change.

## D-073 — D-072 PR merge-ref Windows CI evidence (2026-12-31)

**Status:** PR merge-ref Guardian CI PASS; exact branch push run still IN_PROGRESS; independent review PENDING.

- PR: #48, source head \`297166a1f3c0772a20e914e820ea40740e262490\`.
- Tested merge ref: \`1f0ce1a49856804e56afa1eabbc91b17cac15221\` (merge of PR head into base \`c667cdb5ed3ad2707a6205bb2c672c93f409c00e\`).
- Guardian CI run \`52841068435\`, job \`163574572277\`: SUCCESS on Windows Server 2025 / CPython 3.11.8 x64. Tests step SUCCESS; compile step \`python -m compileall -q src scripts tests\` SUCCESS. The workflow log does not expose a numeric pytest summary; count remains NOT_VERIFIED.
- Root CI run \`52841068518\`: Python 3.10 and 3.12 each report 120 passed, 0 failed, 0 errors on the same merge ref. These are root-project checks, not Guardian test counts.
- Exact branch push run \`52841059372\` on source head \`297166a...\` remained IN_PROGRESS at the time of this record.
- No merge to \`main\`, no Inspector PASS, no market-data/profitability validation, and no execution authority change. D1 remains BLOCKED.

## D-074 — D-072 exact-source-head Windows Guardian CI evidence (2026-12-31)

**Status:** PASS for Guardian CI execution on the exact PR source head; numeric pytest count NOT_VERIFIED; independent review PENDING.

- Exact source commit checked out: \`297166a1f3c0772a20e914e820ea40740e262490\`.
- Guardian CI push run \`52841059372\`, job \`163574543084\`: SUCCESS.
- Runner: Windows Server 2025; CPython 3.11.8 x64.
- Tests step: SUCCESS. Compile step: SUCCESS (\`python -m compileall -q src scripts tests\`).
- The retained log contains pytest progress and duration output but no numeric summary line; full-suite count is NOT_VERIFIED.
- This is engineering CI evidence only. It does not provide independent Inspector acceptance, validate market-data timezone/provenance, establish profitability, or grant DEMO/LIVE authority.
- No merge to \`main\`, MT5 connection, account read, order operation, DEMO/LIVE execution, or authority change.

## D-075 — Reject ambiguous and nonexistent broker wall-clock timestamps (2026-12-31)

**Status:** IMPLEMENTATION CANDIDATE; local clock/regression tests PASS; exact-head Windows CI and independent review PENDING.

**Finding:** The previous single-timestamp EU-DST conversion selected one offset by iterative guessing. At fall-back, a repeated server wall time such as 03:30 can represent two UTC instants (00:30 at UTC+3 or 01:30 at UTC+2); the old implementation silently chose winter time and shifted the first occurrence by one hour. At spring-forward, a server wall time such as 03:30 does not exist, but the old implementation still returned a UTC value.

**Decision:** Enumerate the configured winter and summer offset candidates. Return a UTC instant only when exactly one candidate is self-consistent with the broker calendar. Raise \`AmbiguousServerTimeError\` when two candidates are valid and \`NonexistentServerTimeError\` when none are valid. A future sequence-aware resolver may use neighbouring bars/ticks; until that exists, ambiguous/nonexistent timestamps block the conversion rather than being guessed.

**Regression coverage:** reject the repeated fall-back hour; reject the skipped spring-forward hour; confirm timestamps after both transitions remain unambiguous.

**Verification:** CPython 3.13.5/Linux, pytest 9.0.2. Combined \`test_broker_clock.py\`, \`test_server_time_rules.py\`, and \`test_time_sync.py\`: **34 passed**, exit 0. \`python -m compileall -q src tests\`: exit 0. Patch SHA-256: \`6dfaa62523d4fc7ce889dbc9ee65dd4c36e8e67258dbdea1fcd2ddf2c041c3fb\`.

**Limits:** This does not infer the broker's actual timezone rule, establish the absolute UTC offset, implement sequence-aware disambiguation, or validate historical market data. Phase 2 historical acceptance remains historical evidence only; current timezone/data provenance gate remains BLOCKED. No MT5 connection, account read, order operation, DEMO/LIVE execution, or authority change.

