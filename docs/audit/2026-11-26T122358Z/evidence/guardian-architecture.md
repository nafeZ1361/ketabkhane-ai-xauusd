# Guardian — line-level architecture audit (local checkout `a121855`)

- **Target** `ایجنت/xauusd-guardian/` at `HEAD = a12185544473a57e565a0efde513f7be1d92d3f9`
- **Date** 2026-11-26 (batch `2026-11-26T122358Z`)
- **Scope** `src/guardian/**` (25 modules, 4 629 LOC), `scripts/**` (11), `migrations/**` (3 forward + 1 rollback), `configs/config.toml`, `pyproject.toml`, `requirements.lock`, `requirements-hashed.lock`
- **Method** every module read in full; import graph computed by AST over `src/`, `scripts/`, `tests/`; symbols located by exact grep. No test suite run, no project script executed, no package installed, no file outside this `evidence/` directory written.

## 0. Provenance, method limits, and one false lead

| Item | Finding | Tag | Evidence |
|---|---|---|---|
| Audited code == commit | Only 5 tracked files under the subproject are modified (`AGENTS.md`, `HANDOFF/00`, `01`, `03`, `README.md`) — none under `src/`, `scripts/`, `configs/`, `migrations/`. The audited code is therefore identical to `a121855`. | VERIFIED | `git status --porcelain -- ایجنت/xauusd-guardian` (5 `M` entries, all docs) |
| Graph freshness | `graphify-out/graph.json` carries `built_at_commit = 15a210a05c16…` ≠ HEAD. It is stale; rule 8 forbids rebuilding without permission, so the audit used direct source reads (the permitted fallback). | VERIFIED | `graphify-out/graph.json` → `built_at_commit` |
| Tests were not executed | The "Tests" column below means *which test module imports the unit*, not *the test passes*. Batch constraint (test execution is a separate stream). | BLOCKED | batch constraints |
| Redaction artifact | `configs/config.toml:25` renders as `required_path_token=[redacted]` in some tool outputs. Byte inspection (`ord()` of each character) proves the value belonging to that path-token key is the ordinary broker string `Spot Metals` (chars: `S p o t   M e t a l s`) — a symbol-path marker, not a credential. The masking is triggered by the key name ending in `_token` in the output layer, **not** by repository content. | VERIFIED | `ord()` dump of line 25; `tomllib` parses the file and yields `'Spot Metals'` |
| Agent-log entry | Repo rule 9 asks for an entry under `docs/agent-log/` **and** `ایجنت/agent-log/`. The batch write constraint for this stream permits only `docs/audit/2026-11-26T122358Z/evidence/`. The entry is therefore **not written**; this line is the explicit record of that omission. | BLOCKED | batch constraints vs `AGENTS.md` rule 9 |

## 1. Verdict

**The checkout is a read-only market-data collector plus a closed-bar signal generator. It is not an execution system.** Seven of the ten declared pipeline stages are implemented and wired end-to-end; **risk** exists only as an unwired pure-number library, **firewall is absent**, and **audit is partial** (hash helpers + quarantine events, no decision chain).

- Overall confidence: **high** for the "absent/unwired" claims (exhaustive AST + literal grep over `src/` and `scripts/`), **high** for wiring, **not execution-verified** (no test run, no terminal).
- The strongest single fact: there is **no `firewall` module and no order path anywhere** — the only textual occurrence of "firewall" is a docstring at `src/guardian/contracts/schemas.py:180`, and the only occurrence of `order_send`/`order_check` is the negative claim in `src/guardian/adapters/mt5_market.py:7`.

## 2. Module table

Columns: **Module (LOC)** · Purpose · Inputs → Outputs · Dependencies (actual imports) · Callers · Persistence · Tests · Evidence · Phase.
Phase is the phase *declared* by the module's own docstring/decision id; it is not proof of acceptance.

| Module (LOC) | Purpose | In → Out | Deps | Callers | Persistence | Tests | Evidence | Phase |
|---|---|---|---|---|---|---|---|---|
| `guardian/__init__.py` (11) | Package identity | – → `__version__`, `SCHEMA_VERSION=1`, `PROJECT_NAME` | stdlib only | implicit (runs on every `guardian.*` import); no explicit importer | – | none | `:1` docstring "DEMO-only … execution system"; `:8` `SCHEMA_VERSION = 1` | 1 |
| `contracts/schemas.py` (201) | Shared enums + value objects | plain values → frozen dataclasses | stdlib | 7 src modules, 6 test files | – | `test_symbols`, `test_symbol_identity_v3`, `test_symbol_investigation`, `conftest` | `:17` `SCHEMA_VERSION = 2`; `:23` `ExecutionMode`; `:152` `SignalCandidate`; `:179` `RiskDecision` | 1 |
| `contracts/market.py` (163) | Market-data contracts | broker rows → `MarketBar`/`MarketTick`/`DataQualityReport`/`FeedRun` | `contracts.schemas` | 7 src modules | – | `test_market_quality`, `test_ema_cross`, `test_market_store`, +6 | `:53` `MarketBar`; `:72` `content_sha256`; `:120` `DataQualityReport`; `:151` `FeedRun` | 2 |
| `contracts/signals.py` (97) | Signal contracts | strategy output → `Signal`/`SignalRun`/`StrategySpec` | stdlib | `signal_service`, `ema_cross` | – | `test_signals_contract`, `test_ema_cross` | `:23` `Signal`; `:52` `StrategySpec`; `:78` `SignalRun` | 3 |
| `config/settings.py` (427) | Strict TOML loader, fail-closed | TOML file → `Settings` | `contracts.schemas`, `domain.market.session`, `domain.symbols` | `mt5_readonly` (for `APPROVED_TERMINAL_PATH`), 4 scripts | reads file only | `test_config` | `:23` allowed modes; `:345` DEMO rejected; `:365` account DEMO gate; `:421` `load_settings` | 1 |
| `domain/symbols.py` (301) | Gold-symbol identity resolution (3 policies) | `SymbolSpec[]` → `SymbolResolution` | `contracts.schemas` | `symbol_service`, `market_data_service`, `config.settings` | – | 6 test files | `:121` `_resolve_by_identity`; `:227` `identify_gold_symbol` | 1 (D-003) |
| `domain/market/session.py` (115) | Exchange calendar (CME gold hours, US DST in code) | UTC instant → `is_open`/`expected_bars` | stdlib | `quality`, `market_data_service`, `config.settings`, `collect.py` | – | `test_session_calendar` | `:62` `is_open`; `:79` `expected_bars` | 2 |
| `domain/market/broker_clock.py` (65) | Broker server clock model (EU DST, +2/+3) | server epoch → UTC | stdlib | `mt5_market` | – | `test_broker_clock` | `:48` `offset_for`; `:53` `to_utc`; `:64` `matches` | 2 (A6) |
| `domain/market/quality.py` (233) | Bar/tick validation, verdict-not-exception | bars + calendar → `DataQualityReport` | `contracts.market`, `session` | `market_data_service` | – | `test_market_quality` | `:27` `check_bar`; `:42` `check_tick`; `:52` `validate_bars`; `:219` `dedupe_ticks` | 2 |
| `domain/market/time_sync.py` (65) | Median+MAD offset estimator | `(tick_ms, received_utc)[]` → `TimeSyncResult` | `contracts.market` | **none** (tests only) | – | `test_time_sync` | `:25` `estimate_offset` | 2 |
| `domain/strategy/__init__.py` (0) | Empty package marker | – | – | implicit for `ema_cross` | – | – | 0 bytes | 3 |
| `domain/strategy/ema_cross.py` (84) | EMA 20/50 cross, closed bars only, `Decimal` | closed bars → `Signal[]` | `contracts.market`, `contracts.signals` | `signal_service`, `replay_signals.py` | – | `test_ema_cross`, `test_signal_service` | `:20` `ema`; `:36` `evaluate`; `:56` forming-bar refusal | 3 (S2) |
| `domain/risk/__init__.py` (10) | Re-exports sizing | – | `.sizing` | **tests only** | – | `test_risk_sizing` | `:7` `from .sizing import …` | 4 |
| `domain/risk/sizing.py` (108) | Decimal lot sizing, floor + caps | equity, stop, `RiskSpec` → lots | stdlib | **none** (no runtime caller) | – | `test_risk_sizing` | `:71` `position_size` | 4 (D-023) |
| `domain/risk/montecarlo.py` (307) | IID/block bootstrap drawdown engine | R-multiples + spec → `SimulationSummary` | stdlib | `scripts/montecarlo.py` | – | `test_montecarlo` | `:161` `simulate`; `:248` `sensitivity` | 4 (D-026) |
| `adapters/mt5_readonly.py` (152) | Approved read-only terminal adapter | MT5 terminal → fingerprint, `SymbolSpec[]`, identity map | `config.settings`, `contracts.schemas`, `MetaTrader5` (dynamic) | `mt5_market`, `preflight.py` | – | `test_market_adapter`, `security/test_boundaries` | `:56` `attach`; `:100` `symbol_specs`; `:135` `account_identity` | 1 |
| `adapters/mt5_market.py` (242) | Market-data adapter (`copy_rates_*`/`copy_ticks_*`) | symbol/window → `MarketBar[]`/`MarketTick[]` | `mt5_readonly`, `contracts.market`, `contracts.schemas`, `broker_clock` | `collect.py` | – | `test_market_adapter` | `:170` `rates`; `:192` `ticks`; `:115` `_require` | 2 |
| `application/symbol_service.py` (174) | Resolve symbol against a live terminal | settings + adapter → `ResolutionOutcome` | `contracts.schemas`, `domain.symbols` | `preflight.py`, `market_data_service` | – | `test_symbol_service` | `:28` `check_account_identity`; `:81` `resolve`; `:143` `build_resolver_service` | 1 |
| `application/market_data_service.py` (287) | attach→verify→collect→validate→persist→detach | adapter + store + calendar → `CollectionOutcome` | `symbol_service`, `quality`, `session`, `symbols`, `market_store` | `collect.py` | `feed_runs`, `bars`, `bar_revisions`, `ticks`, `data_gaps`, `time_sync`, `quarantined_series` | `test_market_service`, `test_collect_cli` | `:82` `_apply_clock`; `:110` `_guard`; `:134` `collect_bars`; `:155` `_collect_one`; `:215` `collect_ticks` | 2 |
| `application/signal_service.py` (268) | Closed-bar signal generation + idempotent persist | `sqlite3.Connection` + `now` → `SignalOutcome` | `contracts.market`, `contracts.signals`, `ema_cross` | `signals.py` | `signal_runs`, `signals` | `test_signal_service`, `test_signals_cli` | `:105` `load_closed_bars`; `:126` forming-bar skip; `:167` `run` | 3 (S5) |
| `storage/db.py` (833) | Connect, hash-verified migrations, non-executing reversal | path / migrations dir → `Connection`, versions, SQL text | stdlib `sqlite3` | 5 scripts, 10 test files | `schema_migrations`, `schema_objects`, `schema_object_identity` | `test_migration_reversal`, `test_sqlite_pragmas`, `test_storage` | `:92` `connect`; `:379` `apply_migrations`; `:759` `emit_reverse_sql`; `:819` `revert_migration` refuses | 1 |
| `storage/market_store.py` (336) | Market persistence, revisions, quota, quarantine | bars/ticks/runs → `UpsertResult`, counts | `contracts.market` | `market_data_service`, 4 scripts | `bars`, `bar_revisions`, `ticks`, `feed_runs`, `data_gaps`, `quarantined_series`, `audit_events`, `time_sync` | `test_market_store`, `test_quarantine`, `test_upsert_bars_golden` | `:106` `upsert_bars`; `:184` `insert_ticks`; `:234` `quarantine_run`; `:309` `health` | 2 |
| `audit/evidence.py` (55) | Hashes + immutable run manifest | bytes/text/path → `sha256:…`; payload → JSON file | stdlib | `preflight.py`, `record_approval.py` | writes a manifest file — **no caller** | none | `:16-33` hashes; `:36` `write_run_manifest` (never called) | 1 |
| `observability/logging_setup.py` (74) | Redacting JSON logging | log records → JSON lines | stdlib | `preflight.py` (`scrub_mapping`), tests | – | `test_logging_redaction` | `:16-22` patterns; `:24-26` sensitive-field denylist; `:72` `scrub_mapping` | 1 |
| `reporting/ranking.py` (21) | Ranked-symbol rendering | `(score, name)[]` → string | `contracts.schemas` | `preflight.py` | – | `test_reporting` | `:14` `format_ranked` | 1 |

### 2.1 Scripts (entrypoints)

| Script (LOC) | Role | Guardian units touched | Runnable as documented? | Evidence |
|---|---|---|---|---|
| `preflight.py` (170) | Read-only environment gate, writes `evidence/preflight-*.json` | `symbol_service`, `mt5_readonly`, `config`, `audit.evidence`, `ranking`, `logging_setup` | yes (`sys.path.insert`) | `:18` bootstrap; `:90` service; `:158-161` evidence write |
| `collect.py` (194) | Bars/ticks collection CLI | `mt5_market`, `market_data_service`, `storage`, `session` | yes | `:16` bootstrap; `:160` service build; `:164` dispatch |
| `signals.py` (96) | Persist `ema_cross_v1` signals | `signal_service`, `storage.db` | yes | `:21`; `:66` `SignalService(...).run` |
| `replay_signals.py` (70) | Re-run strategy twice, compare digest | `ema_cross`, `contracts.market` | yes | `:28` read-only URI; `:66` digest compare |
| `quarantine.py` (77) | Apply/lift reversible run quarantine | `market_store`, `storage.db` | yes | `:35`; `:62` apply / `:65` restore |
| `data_health.py` (49) | Health report, no terminal | `market_store`, `storage.db` | yes | `:32` health / `:34` last_bar |
| `montecarlo.py` (185) | Monte Carlo report writer | `domain.risk.montecarlo` | yes | `:28` import; `:137` spec |
| `record_approval.py` (73) | Hash-chained approval record | `audit.evidence.sha256_text` | yes | `:23` import; `:64` hash |
| `bench_upsert.py` (36) | Upsert benchmark | `storage.db`, `market_store` | **no** — no `sys.path` bootstrap | `:6-8` imports; no `sys.path.insert` |
| `research_edge.py` (175) | ML edge study (70/30 split) | none (no `guardian` import) | **no** — needs `pandas`+`sklearn`, absent from lock | `:20-26` imports; `requirements.lock:11-18` |
| `build_wheelhouse.py` (80) | Build offline wheelhouse | none | yes (needs network) | `:52-55` `pip download` |

## 3. Architecture and dependency map (from actual imports, not docs)

### 3.1 Layering that holds

```
scripts/ (11 entrypoints)
   │
   ├── application/  market_data_service, signal_service, symbol_service
   │        │
   │        ├── domain/   symbols, market.{quality,session,broker_clock}, strategy.ema_cross
   │        ├── storage/  market_store ──►  contracts.market
   │        └── contracts/ schemas, market, signals
   │
   ├── adapters/  mt5_readonly ──► config.settings (APPROVED_TERMINAL_PATH), contracts.schemas
   │              mt5_market   ──► mt5_readonly, contracts, broker_clock
   │
   └── storage/db.py (stdlib only)  ◄── all CLIs
```

- No `domain/`, `contracts/` or `config/` module imports `guardian.adapters` — verified both by AST (zero such edges) and by the enforcing test `tests/security/test_boundaries.py:89-95`.
- `contracts/` imports nothing but `contracts.schemas`; `contracts.schemas` imports only stdlib.
- Highest fan-in: `contracts.market` (7 src importers), `contracts.schemas` (7), `domain.market.session` (3), `domain.symbols` (3).

### 3.2 Real edges (AST, `from X import Y` resolved to submodules)

- `application.market_data_service` → `application.symbol_service`, `contracts.market`, `domain.market.quality`, `domain.market.session`, `domain.symbols`, `storage.market_store`
- `application.signal_service` → `contracts.market`, `contracts.signals`, `domain.strategy.ema_cross`
- `application.symbol_service` → `contracts.schemas`, `domain.symbols`
- `adapters.mt5_market` → `adapters.mt5_readonly`, `contracts.market`, `contracts.schemas`, `domain.market.broker_clock`
- `adapters.mt5_readonly` → `config.settings`, `contracts.schemas`
- `config.settings` → `contracts.schemas`, `domain.market.session`, `domain.symbols`
- `domain.symbols` → `contracts.schemas`; `domain.market.quality` → `contracts.market`, `domain.market.session`; `domain.strategy.ema_cross` → `contracts.market`, `contracts.signals`
- `storage.market_store` → `contracts.market`; `storage.db` → stdlib only
- `reporting.ranking` → `contracts.schemas`; `audit.evidence`, `observability.logging_setup`, `domain.market.{session,broker_clock,time_sync}`, `domain.risk.*` → no intra-package imports (leaf modules)

### 3.3 Dead / unreferenced surface

| Symbol | Where | Status | Evidence |
|---|---|---|---|
| `estimate_offset` | `domain/market/time_sync.py:25` | **unused** — module's only importer is `tests/test_time_sync.py`; the adapter re-implements offset estimation itself | `adapters/mt5_market.py:139` `estimate_server_offset` is the one actually called at `market_data_service.py:90` |
| `write_run_manifest` | `audit/evidence.py:36` | **unused** — zero call sites in `src/`, `scripts/`, `tests/` | grep across all three trees |
| `SignalCandidate` | `contracts/schemas.py:152` | **unused** — never instantiated | grep |
| `RiskDecision`, `RiskStatus` | `contracts/schemas.py:179`, `:62` | **unused** — class never constructed; `RiskStatus` referenced only inside its own class | grep |
| `SymbolSpec.is_tradable` | `contracts/schemas.py:109` | **unused** property | grep |
| `count_crossed_quotes` | `domain/market/quality.py:215` | **unused** — the service inlines the same predicate at `market_data_service.py:255` | grep |
| `position_size` | `domain/risk/sizing.py:71` | **unwired** — reachable only through `domain/risk/__init__.py:7`, which only tests import | AST fan-in |
| Table `quarantined_series` | `migrations/0002_market_data.sql:83` | **write-only** — single INSERT at `market_store.py:228`; no SELECT anywhere | grep `quarantined_series` across `src/`, `scripts/`, `migrations/` |
| Table `risk_decisions` | `migrations/0001_init.sql:32` | **never written or read** by `src/` or `scripts/` | grep |
| Table `symbol_snapshots` | `migrations/0001_init.sql:4` | **never written** by `src/`/`scripts/` (one test inserts a row) | grep; `tests/unit/test_storage.py:79` |

### 3.4 Packaging facts

- Only **3** `__init__.py` exist: `guardian/`, `domain/risk/`, `domain/strategy/`. `adapters/`, `application/`, `audit/`, `config/`, `contracts/`, `domain/`, `domain/market/`, `observability/`, `reporting/`, `storage/` are implicit namespace packages.
- `pyproject.toml` has **no `[build-system]`** and no package declaration → the project is not installable; `import guardian` fails from the repo root (`ModuleNotFoundError`) and every entrypoint bootstraps `sys.path` manually (`sys.path.insert(0, ROOT/"src")`, e.g. `preflight.py:18`). 8 of 11 scripts do this; the 3 that do not are `build_wheelhouse.py` (no guardian import) and `bench_upsert.py` / `research_edge.py` (both import `guardian.*`).
- Runtime dependency is exactly one third-party package: `MetaTrader5==5.0.6231` (`pyproject.toml:11-13`, `requirements.lock:11`); everything else in the lock is pytest/transitive (`requirements.lock:12-18`).

## 4. Stage-by-stage trace of the declared execution path

Declared path: MT5 read-only data → validation → symbol/clock → storage → closed bars → strategy → signals → risk → firewall → audit.

| # | Stage | Status | Performed at (exact) | What the code actually does |
|---|---|---|---|---|
| 1 | MT5 read-only data | **PRESENT** | `adapters/mt5_readonly.py:56` (`attach`), `:100` (`symbol_specs`), `:135` (`account_identity`); `adapters/mt5_market.py:170` (`rates`), `:192` (`ticks`) | `initialize` (:60) → `terminal_info` (:64) → path check (:72-77); `copy_rates_from_pos` (:173) / `copy_ticks_from` (:212) |
| 2 | Validation | **PRESENT** | `domain/market/quality.py:52` (`validate_bars`), called at `application/market_data_service.py:168`; per-bar filter `:191`; tick filter `:256` | Verdict object; `BLOCKED` branch quarantines and returns before any insert (`:185-189`) |
| 3 | Symbol / clock | **PRESENT** | `application/market_data_service.py:110` (`_guard` → `:113` identity, `:123` symbol), `:82` (`_apply_clock`); `domain/symbols.py:227`; `domain/market/broker_clock.py:48/53/64` | Account identity gate first, then exact-alias symbol resolution, then measured-vs-modelled clock check (`:97`) with MAD ≤ 2 s (`:102`) |
| 4 | Storage | **PRESENT** | `storage/market_store.py:106` (`upsert_bars`), `:184` (`insert_ticks`); `storage/db.py:92` (`connect`), `:379` (`apply_migrations`) | Revisions preserved in `bar_revisions` before overwrite (`market_store.py:171-174`); quota enforced per 10 000-tick chunk (`:199-208`) |
| 5 | Closed-bar gate | **PRESENT** | `application/signal_service.py:105-141`, skip at `:126` | `if bar_time + timeframe_minutes > moment: continue` — a forming bar is dropped, never trimmed; second, independent refusal at `domain/strategy/ema_cross.py:52-56` |
| 6 | Strategy | **PRESENT** | `domain/strategy/ema_cross.py:36` (`evaluate`), `:20` (`ema`) | SMA-seeded EMA 20/50 over `Decimal`; requires strictly increasing bars (`:58`) |
| 7 | Signals | **PRESENT** | `application/signal_service.py:167` (`run`) → evaluate `:178`; persist `signal_runs`/`signals`; CLI `scripts/signals.py:70` | Idempotent: identical recomputation counts as `identical`; a *different* signal at the same bar raises (`:239-244`) |
| 8 | Risk | **ABSENT as a stage** (library only) | `domain/risk/sizing.py:71`; `domain/risk/montecarlo.py:161` | Pure functions. No service calls them; `RiskDecision` is never constructed; `risk_decisions` is never written. `sizing` has **zero** callers outside tests; `montecarlo` is used only by the offline `scripts/montecarlo.py` |
| 9 | Firewall | **ABSENT** | — | No module, class or function named `firewall` exists. Only the docstring `contracts/schemas.py:180` mentions it |
| 10 | Audit | **PARTIAL** | `audit/evidence.py:16-33`; `storage/market_store.py:249` and `:281` | Hashes are computed (preflight, approvals) and `audit_events` receives exactly two event types — `QUARANTINE_APPLIED` / `QUARANTINE_LIFTED`. No per-bar, per-signal, per-decision audit row; `write_run_manifest` is never called |

### 4.1 Direct answers to the four questions asked

- **Is there a `firewall` module in this tree?** **No.** Literal grep over `src/` + `scripts/`: the string `firewall` appears once, in a docstring (`src/guardian/contracts/schemas.py:180`). There is no `RiskStatus` producer, no independent revalidation step, no pre-trade gate. [VERIFIED]
- **Is there a closed-bar gate?** **Yes, one, on the read side**: `application/signal_service.py:126`, backed by `domain/strategy/ema_cross.py:56`. Note the *collection* path stores the forming bar too — `copy_rates_from_pos(..., start_pos=0, ...)` at `adapters/mt5_market.py:173` includes bar 0, and `upsert_bars` writes it. The gate exists only where bars are consumed, not where they are captured. [VERIFIED]
- **Is there an audit/evidence chain?** **Partial.** Hash primitives (`sha256_bytes`/`sha256_text`/`sha256_file`, `audit/evidence.py:16-33`) and an unused manifest writer (`:36`); DB `audit_events` used only by run quarantine (`market_store.py:249`, `:281`). There is no chain from bar → signal → risk decision → (would-be) order, and no linkage of `run_id` from `signal_runs` back to `feed_runs`. [VERIFIED]
- **Is there any order-send path?** **No.** Zero occurrences of `order_send`, `order_check`, `order_calc_margin`, `order_calc_profit`, `positions_get`, `history_deals*`, or any trade request in `src/` or `scripts/`. The only textual mention is the negative claim at `adapters/mt5_market.py:7`. Enforced statically by `tests/security/test_boundaries.py:13`, `:27-38`. [VERIFIED]

### 4.2 Where the path *breaks* if you read it left to right

`signals` is terminal. The next declared stage (risk) has no consumer of `Signal`, the stage after that (firewall) does not exist, and nothing consumes `RiskDecision`. A signal produced at `signal_service.py:167` is persisted and never read again by any module in this tree (grep: `SELECT … FROM signals` appears only inside `signal_service.py:162` for the idempotency check).

## 5. Component classification

| Component | Classification | Basis |
|---|---|---|
| `adapters/mt5_readonly.py` | **implemented, wired** | used by `preflight.py:90` and by `mt5_market` |
| `adapters/mt5_market.py` | **implemented, wired** | used by `collect.py:160` |
| `application/market_data_service.py` | **implemented, wired** | `collect.py:164` |
| `application/symbol_service.py` | **implemented, wired** | `preflight.py:90`; also reused by `market_data_service._guard` |
| `application/signal_service.py` | **implemented, wired** | `signals.py:66` |
| `domain/symbols.py`, `market/quality.py`, `market/session.py`, `market/broker_clock.py` | **implemented, wired** | called from the application layer |
| `domain/strategy/ema_cross.py` | **implemented, wired** | `signal_service.py:178` |
| `storage/db.py`, `storage/market_store.py` | **implemented, wired** | 5 CLIs + application |
| `config/settings.py` | **implemented, wired** | 4 CLIs + adapter constant |
| `observability/logging_setup.py` | **implemented, partially wired** | only `scrub_mapping` is used (`preflight.py:105`); `setup_logging` has no production caller |
| `reporting/ranking.py` | **implemented, wired (one site)** | `preflight.py:125` |
| `audit/evidence.py` | **implemented, partially wired** | hashes used; `write_run_manifest` unused |
| `contracts/schemas.py` | **implemented, partially used** | `SignalCandidate`, `RiskDecision`, `RiskStatus`, `is_tradable` unused |
| `domain/market/time_sync.py` | **implemented, unused** | no runtime importer |
| `domain/risk/sizing.py` | **implemented, disconnected** | no caller outside tests |
| `domain/risk/montecarlo.py` | **implemented, offline tool** | `scripts/montecarlo.py` only |
| Firewall | **missing** | no module |
| Risk service / decision producer | **missing** | no `RiskDecision(...)` construction |
| Execution / order layer | **missing** | no order API, no `ExecutionMode.LIVE` |
| Audit chain writer (per decision) | **missing** | no such table/writer |
| `quarantined_series` enforcement | **disconnected** | written, never read |
| `risk_decisions`, `symbol_snapshots` | **planned schema, no code** | tables exist, no writer |
| Trade-mode `LIVE` | **missing by design** | `ExecutionMode` has only `DRY_RUN`/`SIMULATED`/`DEMO` (`schemas.py:23-29`) |

### 5.1 Docstring / documentation claims that exceed the code

| Claim | Location | Code reality | Tag |
|---|---|---|---|
| "DEMO-only trading research and **execution** system" | `src/guardian/__init__.py:1`; repeated at `README.md:24` | No execution path of any kind; no order API; modes are DRY_RUN/SIMULATED only (`config/settings.py:23`) | CLAIMED vs VERIFIED-ABSENT |
| "Risk manager verdict, independently revalidated by the **firewall**" | `contracts/schemas.py:180` | No firewall module; the class is never instantiated | CLAIMED vs VERIFIED-ABSENT |
| "This is the **ONLY** module allowed to import `MetaTrader5`" | `adapters/mt5_readonly.py:3-5` | Two import sites in `adapters/`: `mt5_readonly.py:34`, `:59` **and** `mt5_market.py:77`. The enforced rule is package membership (`tests/security/test_boundaries.py:60-70`, test at `:66`), not module identity | CLAIMED vs VERIFIED-CONFLICT |
| "Every read that returns market data must **exclude runs a human quarantined**" | `storage/market_store.py:22-23` | True only for *run-level* status `QUARANTINED` (`:24`, used at `:311-314`, `:330-336`, `signal_service.py:33`, `replay_signals.py:24`). The series-level table `quarantined_series` written at `:228` is consulted by **no** reader | VERIFIED-PARTIAL |
| "a re-run at a different wall-clock time … is **byte-identical**" | `application/signal_service.py:8-11` | Signal *content* is reproducible (`run_id` from bars, `:144-158`), but persisted rows carry wall-clock `created_utc` (`:183`, and the INSERT at `:195-214`), so stored rows differ between runs | CLAIMED vs VERIFIED-CONFLICT |
| "never reads balance, equity, margin or profit" | `scripts/preflight.py:3-5`; `adapters/mt5_readonly.py:5-6` | Holds: `account_identity` returns only trade_mode/server/company/currency/leverage (`mt5_readonly.py:135-147`) | VERIFIED |
| "No MT5, no account, no orders" (risk modules) | `domain/risk/montecarlo.py:20`; `sizing.py:14`; `risk/__init__.py:4` | Holds: both import stdlib only | VERIFIED |

## 6. Safety facts verified in code

| # | Question | Finding | Tag | Evidence |
|---|---|---|---|---|
| S1 | DEMO/LIVE switch | **No LIVE mode exists.** `ExecutionMode` = `DRY_RUN`, `SIMULATED`, `DEMO` only. Loader rejects `DEMO` outright; only `DRY_RUN`/`SIMULATED` are allowed. The shipped config is `DRY_RUN`. Independently, the account gate refuses any terminal whose account `trade_mode` is not `DEMO`. | VERIFIED | `contracts/schemas.py:23-29`; `config/settings.py:23`, `:345-350`; `configs/config.toml:6`; `settings.py:365-367`; `symbol_service.py:37` |
| S2 | `order_send` / `order_check` / trade request | **None.** Zero call sites; the API surface used is read-only: `initialize`, `last_error`, `terminal_info`, `shutdown`, `symbols_get`, `symbol_info`, `account_info`, `symbol_info_tick`, `copy_rates_from_pos`, `copy_ticks_from`, `COPY_TICKS_ALL`. Statically enforced by a forbidden-call AST test. | VERIFIED | `mt5_readonly.py:60,61,64,87,103,130,138,151`; `mt5_market.py:157,173,212,239`; `tests/security/test_boundaries.py:13`, `:27-38` |
| S3 | Account financial fields (balance/equity/margin/profit) | **No MT5 financial field is read.** `account_identity` returns 5 identity strings only. The words appear as: (a) a denylist for log scrubbing, (b) parameter names in pure risk arithmetic, (c) a docstring. No `account_info().balance`-style access exists. | VERIFIED | `mt5_readonly.py:135-147`; `logging_setup.py:24-26`; `sizing.py:71`; `montecarlo.py:190-204` |
| S4 | `MetaTrader5` import outside `adapters/` | **None.** Exactly two dynamic import sites, both inside `adapters/`. `preflight.py` reaches the version through the adapter (`package_version()`), not a direct import. | VERIFIED | `mt5_readonly.py:34`, `:59`; `mt5_market.py:77`; `preflight.py:81` (test: `test_boundaries.py:60-70`, `:66`) |
| S5 | Secret / credential literal | **None found.** `configs/config.toml` holds a terminal path, broker name/server, symbol profile and risk limits — no login, password, token or key. Redaction patterns exist for logs. | VERIFIED | `configs/config.toml:1-55`; `logging_setup.py:16-22` |
| S6 | Network egress | **None at runtime.** No `requests`/`urllib`/`socket`/`http.client`/`httpx` anywhere in `src/` or `scripts/`. One build-time egress: `pip download` against `https://pypi.org/simple`. | VERIFIED | grep (zero hits for all HTTP/socket modules); `build_wheelhouse.py:23`, `:52-55` |
| S7 | Destructive DDL | **Refused by design.** `revert_migration` always raises; reversal is emitted as SQL for a human. | VERIFIED | `db.py:819-833`; `db.py:759-816` |
| S8 | Write-only quota / storage bound | Enforced per chunk before INSERT. | VERIFIED | `market_store.py:71-77`, `:199-208` |

## 7. Defects and inconsistencies found (static, not execution-confirmed)

| ID | Severity | Finding | Evidence | Tag |
|---|---|---|---|---|
| D1 | Low (latent crash) | `Mt5MarketAdapter._require` raises `MarketDataError`, a name that is **never defined or imported** in the module → `NameError` when any data method is called on an unattached adapter. Not on the normal path (`attach()` sets `_mt5` first), but it masks the intended error. | `adapters/mt5_market.py:115-118`; no `MarketDataError` anywhere else in `src/` | VERIFIED (static) |
| D2 | Low (latent trap) | `evaluate` rebinds its `now` parameter to a `Decimal` inside the signal loop. The forming-bar check runs before the loop, so behaviour is currently correct, but any future post-loop use of `now` would read a Decimal, not the instant. | `domain/strategy/ema_cross.py:36`, `:66` | VERIFIED |
| D3 | Low | `bench_upsert.py` imports `guardian.*` without the `sys.path` bootstrap every other runnable script uses → `python scripts/bench_upsert.py` fails from the repo root with `ModuleNotFoundError`; `import guardian` from the root is confirmed to fail. Also `if True:` scaffolding. | `scripts/bench_upsert.py:6-8`, `:15` | VERIFIED |
| D4 | Medium (tool unusable) | `research_edge.py` imports `numpy`, `pandas`, `sklearn`; the lock pins only `MetaTrader5`, `numpy`, `pytest` + transitive. `pandas` and `scikit-learn` are absent, so the study cannot run in the locked environment. | `scripts/research_edge.py:20-26`; `requirements.lock:11-18` | VERIFIED |
| D5 | Medium (gate not enforced) | Series-level quarantine writes a row no reader consults; only run-level status is honoured. Two quarantine concepts, one enforced. | `market_store.py:225-232` (INSERT) vs `:24` (enforced predicate) | VERIFIED |
| D6 | Low (schema ahead of code) | `risk_decisions` and `symbol_snapshots` are created by migration 0001 but never written by production code. | `migrations/0001_init.sql:4`, `:32`; grep | VERIFIED |
| D7 | Low (consistency) | Two different `SCHEMA_VERSION` constants: `1` in the package, `2` in contracts. The package-level one is imported by nothing. | `guardian/__init__.py:8` vs `contracts/schemas.py:17` | VERIFIED |
| D8 | Info (provenance nuance) | On a bar revision, `bars.run_id` is overwritten with the revising run, so provenance moves to the newest run that changed the bar; quarantining the original run no longer hides it. | `market_store.py:171-174` (`run_id=?` in the UPDATE) | VERIFIED |
| D9 | Info | `build_resolver_service` hardcodes `sample_spread=True`, ignoring config. | `application/symbol_service.py:173` | VERIFIED |

## 8. Gaps — what this audit does **not** establish

1. **Test outcomes.** No test was executed. "Tests" above maps coverage, not pass/fail. Statements such as "enforced by test_boundaries" mean the assertion exists in source, not that it currently passes.
2. **Terminal-dependent behaviour.** `attach`, `symbols_get`, `copy_rates_from_pos`, `copy_ticks_from`, `account_info` cannot be exercised without a running MT5 terminal. Their mapping from MT5 fields to contracts (`mt5_readonly.py:100-127`, `mt5_market.py:170-235`) is read, not run.
3. **DB behaviour at scale.** Quota accounting and revision handling were read, not measured; `upsert_bars` issues one range read per (symbol, timeframe) plus batch writes (`market_store.py:117-135`), but no timing was taken here.
4. **Remote branch.** `work/guardian-phase5-entry-20261123` (`58878fd`) is a divergent reference and was **not** inspected. Everything above describes `a121855` only.
5. **Graph tooling.** `graphify-out/graph.json` is stale relative to HEAD; no rebuild was attempted (write constraint), so graph-based leads were not used at all.

## 9. Suggested next steps (highest value first)

1. **Fix D1** (`MarketDataError` → import a defined exception or use `TerminalGuardError`) and add a unit test for the unattached-adapter path; it is a one-line, zero-risk correction that currently converts a clear error into a `NameError`.
2. **Decide the fate of the risk layer**: either wire `position_size`/`RiskDecision` into a producer that consumes `Signal` and writes `risk_decisions`, or mark `domain/risk` explicitly as an offline research package and delete the unused contracts (`RiskDecision`, `SignalCandidate`) so the schema stops advertising an unimplemented stage.
3. **Resolve D5**: make `quarantine()` either enforce (add `quarantined_series` to every read predicate) or remove the table; today it silently does nothing.
4. **Package the project or document the bootstrap**: add `[build-system]` + `[tool.setuptools] package-dir` so `import guardian` works without `sys.path` surgery, and fix `bench_upsert.py`/`research_edge.py` (D3/D4) or mark them non-runnable.
5. **Only then** consider a firewall: it would need a real `RiskDecision` producer first; building a firewall over a stage that does not exist would produce exactly the kind of docstring-only component this audit flags.

## Appendix A — commands used (all read-only)

```
git rev-parse HEAD
git status --porcelain -- "ایجنت/xauusd-guardian"
python -c "ast walk over src/, scripts/, tests/ → import edges + fan-in"
python -c "tomllib.load(configs/config.toml)"
python -c "ord() dump of config.toml line 25"
python -c "import guardian            # → ModuleNotFoundError (no src on path)"
Get-ChildItem … | Select-String -Pattern "order_send|order_check|…"
```

No file was created or modified outside `docs/audit/2026-11-26T122358Z/evidence/`. No test suite, project script, package install, or git state change was performed.
