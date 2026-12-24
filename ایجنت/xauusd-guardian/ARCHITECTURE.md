# ARCHITECTURE — XAUUSD Guardian

Canonical architecture document. Every claim below is tagged:

- **VERIFIED** — read from the file or computed from the tree named next to it.
- **UNVERIFIED** — asserted by a document or a docstring but not established by evidence.
- **PLANNED** — designed and not implemented in this tree.

**Which tree this describes:** the canonical candidate `5afffc2` (PR #33, D-061), where the engine,
firewall, reporting and research modules exist. The checked-out worktree at `fa642b7` is an older
Phase-4-era snapshot: it contains `domain/{market,risk,strategy}` but **no** `domain/backtest.py`, no
`firewall/`, no `reporting/`. Numbers below were computed from `5afffc2`, not from the worktree, and
that difference is itself an architectural fact (see §17).

Counts (VERIFIED, AST walk of `src/guardian/**/*.py` on `5afffc2`): **52 modules, 10,655 lines**.

---

## 1. Purpose and scope

A research and backtesting system for **XAUUSD** on **Aron Markets Ltd** (`AronMarkets-Demo`), built
around a strictly read-only market-data adapter. It answers one question — *how would a defined
strategy have behaved on this instrument, under stated costs* — and it is explicitly **not** a trading
system: there is no order path, and trading authorization is `NONE`.

**VERIFIED:** `domain/risk/__init__.py` states the module "never reads an account, and never
constructs an order"; `adapters/mt5_readonly.py` is the only place the MT5 package is reached (§11).

## 2. System context and external boundaries

| Boundary | Fact | Tag |
|---|---|---|
| Broker terminal | MetaTrader 5 reached through `importlib.import_module("MetaTrader5")`, only inside `adapters/` | VERIFIED |
| Local store | SQLite (`sqlite3`), file at `data/guardian.sqlite3`, gitignored | VERIFIED |
| Research dataset | `data/research/xauusd_research_utc_corrected.sqlite3`, 1.25 GB, gitignored | VERIFIED |
| Network | no HTTP client (`requests`, `aiohttp`, `urllib.request` absent). `urllib.parse.quote` is used once in `monitoring.py` for string escaping. A **loopback-only** socket IPC exists in `firewall/launcher.py` (`bind(("127.0.0.1", 0))`, `SO_EXCLUSIVEADDRUSE`) | VERIFIED (source scan) |
| Order submission | **absent** — no `order_send`, `order_check`, `positions_get` anywhere in `src/` | VERIFIED (source scan) |
| Account identity | `mt5.account_info()` **is** called, at `adapters/mt5_readonly.py:138`, but only four identity fields are returned (`trade_mode`, `server`, `company`, `currency`); no balance, equity, margin or profit is read | VERIFIED (file read) |
| CI | GitHub Actions, three workflows (§16) | VERIFIED |

## 3. Main components

| Package | Modules | LOC | Responsibility |
|---|---|---:|---|
| `domain` | 22 | 3,978 | market, risk, strategy, backtest, broker spec, research splits, ML metrics, experiment ledger |
| `storage` | 2 | 1,169 | schema/migrations runner (`db.py`), market store (`market_store.py`) |
| `firewall` | 9 | 1,163 | risk revalidation, policy, kill switch, IPC, worker security, supervisor, launcher |
| `contracts` | 4 | 771 | data and policy contracts — the dependency sink of the whole system |
| `monitoring` | 1 | 732 | telemetry and alerting |
| `application` | 3 | 729 | market-data, signal and symbol services (orchestration layer) |
| `adapters` | 3 | 600 | MT5 read-only, MT5 market feed, boundary helpers |
| `integration` | 1 | 537 | cross-component wiring |
| `config` | 1 | 429 | `settings.py` |
| `reporting` | 2 | 238 | ranking and the reproducible-run module |
| `audit` | 2 | 200 | evidence hashing |
| `observability` | 1 | 98 | structured logging setup |
| `(top level)` | 1 | 11 | package marker |

## 4. Actual source-directory structure

```
ایجنت/xauusd-guardian/
├── src/guardian/{adapters,application,audit,config,contracts,domain,firewall,
│                 integration,monitoring,observability,reporting,storage}
├── scripts/            29 entry points (§6)
├── configs/config.toml  the single configuration file
├── migrations/         0001_init, 0002_market_data, 0003_signals (+ .down)
├── tests/unit/         75 test modules
├── tests/security/     test_boundaries.py — enforces the MT5 import boundary
├── approvals/          6 hash-chained approval records + APPROVAL_RECORD.schema.json
├── reports/            audit and deliverable reports, patches/
└── evidence/           collected broker/data evidence
```

## 5. Component dependencies (computed, not asserted)

Package-level edges derived from AST imports on `5afffc2`:

```mermaid
graph TD
  contracts[contracts]
  domain[domain] --> contracts
  storage[storage] --> contracts
  config[config] --> contracts
  config --> domain
  firewall[firewall] --> contracts
  firewall --> domain
  application[application] --> contracts
  application --> domain
  application --> storage
  adapters[adapters] --> config
  adapters --> contracts
  adapters --> domain
  reporting[reporting] --> contracts
  reporting --> domain
  audit[audit] --> observability[observability]
  monitoring[monitoring] --> adapters
  monitoring --> audit
  monitoring --> config
  monitoring --> contracts
  monitoring --> domain
  monitoring --> observability
  integration[integration] --> contracts
  integration --> domain
  integration --> firewall
  integration --> monitoring
```

Properties that follow and were checked: `contracts` has **no outgoing edges** — it is the base of
the graph; `domain` depends only on `contracts`; `monitoring` is the hub (6 outgoing); `integration`
sits on top of `firewall` and `monitoring`. No cycle exists **between packages** (self-package imports
excluded — a module importing a sibling inside its own package is not an edge in this graph).

## 6. Data ingestion and processing flow

**VERIFIED entry points** in `scripts/`: `export_m1_history.py` (broker export), `collect.py`,
`build_research_dataset.py` (rebuild the research DB), `validate_m1.py`,
`validate_research_dataset.py`, `data_health.py`, `quarantine.py`, `bench_upsert.py`,
`analyze_server_time.py`, `collect_broker_spec.py`.

Flow, as implemented:

```
MT5 terminal (read-only)
  → adapters/mt5_readonly.py + mt5_market.py
  → application/market_data_service.py
  → storage/market_store.py → storage/db.py → SQLite
  → domain/market/{quality,session,time_sync,broker_clock,server_time_rules}
```

Quality gates live in `domain/market/quality.py` (gaps, duplicates, OHLC contract). **No silent
repair exists in the pipeline**: the dataset rebuild preserved source stamps verbatim and recorded
`revised=0`, `gaps=0` (§7 of the A3 report).

## 7. Timestamp and timezone handling — the UNVERIFIED boundary

Modules: `domain/market/broker_clock.py`, `server_time_rules.py`, `time_sync.py`.

**VERIFIED:**
- The research DB stores `time_utc` as the broker's server stamp with `+00:00` appended. The importer
  records this literally: *"source DATE/TIME preserved as UTC without broker offset"*.
- The dataset metadata sets `timezone.state = UNVERIFIED` and forbids converting on that evidence.
- The server-time analysis rejects the EU-DST model at **79.54 %** agreement.
- A single live probe measured **+7,200 s** on 2026-12-04 — in December, which does **not** match the
  EU winter rule (UTC+1).

**Consequence, architectural:** the time axis is an unverified input. Any component whose validity
depends on the session boundary is therefore downstream of B-02, and no conversion is applied. The
filename `…_utc_corrected` is a label, not proof.

## 8. Strategy and signal architecture

- Strategy logic: `domain/strategy/ema_cross.py` (`evaluate`).
- Signal contract: `contracts/signals.py` (`Signal`, `Direction`).
- Orchestration: `application/signal_service.py`; replay: `scripts/replay_signals.py`.

**VERIFIED:** signals are keyed by `bar_time_utc` and consumed by the backtest only on the *next*
bar's open — the engine looks up `signal_by_time[bar.time_utc]` and fills at `bars[index + 1]`.

**PLANNED, not implemented:** the Pine strategy `DIY Custom Strategy Builder [ZP] - v1`. No `.pine`
file exists anywhere in the tree, history or object store (B-03). Nothing in `domain/strategy/`
implements Range Filter, RQK, `CondIni` or signal expiry — those names must not be read into this tree.

## 9. Backtesting architecture

`domain/backtest.py` (686 LOC) plus `domain/backtest_stops.py`; reproducibility in
`reporting/reproduction.py`.

Contract, all **VERIFIED** by executed tests:
- OHLC bars are **BID**; buys pay `BID + spread + slippage`, sells receive `BID − slippage`.
- A short is closed by buying, so its stop/target are evaluated on the **ASK** series
  (`ask = BID + spread_of_that_bar`); a long's are evaluated on BID.
- Gap-through fills at the bar open, not at the level.
- When one bar contains both stop and target, the **stop wins** (conservative).
- Exit index, exit timestamp and `bars_held` come from the exit bar.
- Costs modelled: per-bar spread, `slippage_points`, `commission_per_round_trip`.
- **No swap term exists** in `BacktestSpec`.
- Deterministic: `Decimal` only; `float` refused.

## 10. Risk architecture and fail-closed boundaries

Two layers, deliberately separated:

1. **Sizing** — `domain/risk/sizing.py`: `position_size(equity, stop_points, spec)`; `Decimal` only,
   equity supplied by the caller, rounds **down** to `lot_step`, clamps to `max_lot`, raises
   `RiskError` on every inconsistent input. It never returns a best-effort number.
2. **Boundary revalidation** — `firewall/risk.py`: `revalidate_proposed_size(...)` recomputes the
   maximum independently and denies with a reason code (`PROPOSED_SIZE_EXCEEDS_RECOMPUTED_MAXIMUM`,
   `PROPOSED_SIZE_OFF_STEP`, `PROPOSED_RISK_EXCEEDS_BUDGET`, …). The decision object carries exactly
   `{within_risk_limit, reason_code, recomputed_max_lots}` — it is arithmetic evidence, **not** an
   authorization.

**VERIFIED:** a mutation sweep killed 9 of 10 guards; the tenth (budget backstop) is unreachable
through the public API and was exercised by forcing an oversized recomputation.

**Absent by design, not by oversight:** capital, risk %, daily/weekly loss limits, exposure
aggregation — owner policy (B-06). Their absence is why the gate stays `IN_PROGRESS`.

## 11. MT5 integration and the read-only boundary

**VERIFIED:** no module contains `import MetaTrader5`. Both adapter modules reach it dynamically:

```
adapters/mt5_readonly.py:  mt5 = importlib.import_module("MetaTrader5")   (line 59, and line 34)
adapters/mt5_market.py:    self._mt5 = importlib.import_module("MetaTrader5")   (line 77)
```

The dynamic import is what makes the AST boundary test in `tests/security/test_boundaries.py`
meaningful — and it is also why a plain `grep "import MetaTrader5"` finds nothing and must not be read
as "MT5 is not used".

**Account access — precise, because a summary would mislead:** `account_identity()` in
`adapters/mt5_readonly.py` does call `mt5.account_info()`, and returns exactly four fields:
`trade_mode`, `server`, `company`, `currency`. Its docstring states *"Minimum identity fields only.
Never read leverage or financial fields."* So the correct claim is **"no financial fields", not "no
account call"** — an earlier draft of this document said the latter and was wrong.

Account financial fields (`balance`, `equity`, `margin*`, `profit`) are outside the authorized scope;
the broker-spec collection note states that none was read.

## 12. Configuration and policy management

- Runtime configuration: `configs/config.toml`, parsed by `config/settings.py` (429 LOC).
- Policy contract: `contracts/firewall.py` (310 LOC); policy logic: `firewall/policy.py`.
- Approval records: `approvals/A-*.json`, hash-chained and append-only (see §15).

**VERIFIED:** cost parameters are configuration, not constants — `BacktestSpec` takes
`point_size`, `slippage_points`, `commission_per_round_trip`. The value `0.03` seen in tests is a test
fixture, **not** a broker commission.

## 13. Evidence, experiment and artefact management

- **Experiment ledger** — `domain/experiment_ledger.py`: each record carries `experiment_id`,
  `dataset_sha256`, `source_row_count`, `source_time_range`, `code_commit`, `strategy_version`,
  `config`, `config_sha256`; records chain via `previous_sha256` and are verified by recomputing a
  canonical hash.
- **Evidence hashing** — `audit/evidence.py` (`sha256_text`).
- **Reproducible runs** — `reporting/reproduction.py`: 16-field manifest, canonical JSON
  (`sort_keys`, no whitespace, `allow_nan=False`), artefact hash bound to `input_sha256`; a fixed
  authority label and `broker_validation = UNVERIFIED` are structural, not comments.
- **Artefact inventory** — `RELEASE_MANIFEST_20261210.json` (222 artefacts, verified 0 missing /
  0 mismatched at generation time).

## 14. Logging and audit trail

`observability/logging_setup.py` provides structured logging; `audit/` carries the evidence hashing
used by the ledger and by `scripts/record_approval.py`. The project's own audit trail is the mirrored
`docs/agent-log/` ↔ `ایجنت/agent-log/` pair: **73 files each, byte-identical, verified per session**.

## 15. Security and authorization boundaries

| Control | State |
|---|---|
| No order API in `src/` | VERIFIED (source scan + tests) |
| MT5 reachable only via `adapters/` dynamic import | VERIFIED |
| Approval record schema + read-only validator | VERIFIED — `approvals/APPROVAL_RECORD.schema.json`, `scripts/validate_approvals.py`, 12 tests |
| Chain integrity of existing approvals | VERIFIED — 6/6 structurally valid, chain intact |
| Cryptographic identity of the approver | **UNVERIFIED** — the six records carry **none** of the 12 authorization fields (no signature, no repository/branch/commit binding, no expiry, no revocation status) |
| Independent inspection | **NOT ESTABLISHED** — the R2 attempt returned content PASS on 9/9 criteria but `INDEPENDENCE_NOT_ESTABLISHED` (same account, same workstation) |
| Trading authorization | **NONE** |

## 16. CI and release workflow

Three GitHub Actions workflows exist at the repository root: `ci.yml`, `guardian-ci.yml`,
`gov-drift.yml` (governance drift sentinel).

**Verified state at the time of writing:** `origin/main` = `c667cdb` with **18/18 check runs failing**
on the drift sentinel — a governance-document mismatch, not a code failure; the failure *text* needs
an authenticated token and is unreadable here (B-04). A green run on any other branch is **not**
validation of this candidate.

Release: `RELEASE_MANIFEST_20261210.json` + `.sha256`, with the split described in §13. No push,
merge, PR closure or branch-protection change has been made.

## 17. Known limitations and unresolved dependencies

| # | Limitation | Blocker |
|---|---|---|
| L1 | Time axis uncertified: server stamps relabelled `+00:00`; EU-DST model rejected at 79.54 % | B-02 |
| L2 | Commission `UNKNOWN` (API returned null, not zero); sessions list empty | B-02 |
| L3 | No swap term in the engine at all | B-02 / T-008 |
| L4 | Pine v5 source absent everywhere; no parity, no conversion | B-03 |
| L5 | Risk policy values absent (capital, risk %, loss limits) | B-06 |
| L6 | Approval records authenticate nothing beyond body integrity | B-05 |
| L7 | No genuinely independent inspection | B-01 |
| L8 | `main` red on the drift sentinel; failure text unreadable | B-04 |
| L9 | **The checked-out worktree is not this tree** — it predates `firewall/`, `backtest.py`, `reporting/`. Reading `src/` from the worktree describes a different system | — |
| L10 | The architecture audit dated 2026-11-26 (`docs/audit/2026-11-26T122358Z/evidence/guardian-architecture.md`, `1880f32b…7b7c`) covers commit `a121855` and 25 modules; it is a historical baseline, not a description of this candidate | — |

**Not claimed anywhere in this document:** strategy profitability, broker-time correctness, Pine
parity, scientific validity, independent acceptance, operational readiness, or trading authorization.
