# DEMO READINESS - NO ORDER PATH

Read-only readiness checklist for a DEMO session of XAUUSD Guardian on `AronMarkets-Demo`,
symbol `XAUUSD.`. Nothing in this document was executed: every "Expected" line is an
acceptance criterion, not a result, and no item below may be reported as passed until an
authorised operator runs it and files the evidence.

Scope of this document: attach, identify, measure, compute. It contains no order path, no
position path and no account-settings path, and it is not an approval to enable DEMO
execution.

## 0. How to read this document

| Mark | Meaning |
|---|---|
| `CHECKABLE` | The command or observation exists in this tree, needs no broker connection, and can be run offline today by an operator. |
| `BLOCKED` | Cannot be checked today. The reason is stated on the item; the item is not a pass, not a fail, and not "probably fine". |

Command convention. Working directory for every command is the Guardian project root
(the directory that contains `scripts/`, `src/`, `configs/`, `data/`). Interpreter is the
project virtual environment, never a system interpreter:

```powershell
cd <guardian-root>
$py = ".\.venv\Scripts\python.exe"
```

Order discipline. Items run in the order printed. A `BLOCKED` prerequisite stops the
sequence: later items may still be inspected offline, but no promotion to DEMO follows.

What a fully green sheet would **not** mean (read this before quoting any result):

- It would not authorise DEMO execution. Approval `A-05` (DEMO order checks / execution) is
  absent from `approvals/`; `approvals/README.md` records it as `NOT REQUESTED`, and the
  config loader refuses `mode = "DEMO"` until it exists.
- It would not certify the broker's timezone rule. Gate `G4` is `BLOCKED`: the European-DST
  model is rejected at 79.54 % on the stored history, and only a single instantaneous
  measurement of the offset exists for this server.
- It would not be an independent inspection. Gate `G9` is
  `BLOCKED` / `INDEPENDENCE_NOT_ESTABLISHED`.

## 1. Prerequisites

| ID | Requirement | Command or observation | Expected result | Status |
|---|---|---|---|---|
| P-1 | Python 3.11.8 virtual environment | `& $py -c "import sys; sys.stdout.write('.'.join(map(str, sys.version_info[:3])))"` | `3.11.8` | `CHECKABLE` — `.venv/pyvenv.cfg` declares `version = 3.11.8`, `home = C:\Python311` |
| P-2 | Interpreter is the project venv, not a system Python | `& $py -c "import sys; print(sys.prefix)"` | the path ends in `.venv` | `CHECKABLE` |
| P-3 | `MetaTrader5` package present at the pinned version | `& $py -m pip show MetaTrader5` | `Version: 5.0.6231` (`requirements.lock` pins `MetaTrader5==5.0.6231`) | `CHECKABLE` |
| P-4 | Dependency set is consistent, no network needed | `& $py -m pip check` | `No broken requirements found.` | `CHECKABLE` |
| P-5 | Terminal binary exists at the approved path | `Test-Path 'C:\Program Files\Aron Markets MT5\terminal64.exe'` | `True` | `CHECKABLE` — the same string is the constant `APPROVED_TERMINAL_PATH` (`src/guardian/config/settings.py:20`) and `[execution].terminal_path` in `configs/config.toml`, so the path-match guard cannot trip on a path difference |
| P-6 | Read-only terminal posture | Observation on the imported MT5 surface, not on trust: the adapter's whole vocabulary is `initialize`, `last_error`, `terminal_info`, `symbols_get`, `symbol_info`, `symbol_info_tick`, `copy_rates_from_pos`, `copy_ticks_from`, `shutdown` (`src/guardian/adapters/mt5_readonly.py`, `src/guardian/adapters/mt5_market.py`). No `order_send`, `order_check`, `order_calc_*`, no positions API. | Zero order/position/account-write calls anywhere under `src/` or `scripts/` | `CHECKABLE` — enforced statically by `tests/security/test_boundaries.py` (see N-1) |
| P-7 | Terminal running and logged into the approved DEMO account (`AronMarkets-Demo`, `Aron Markets Ltd`, `USD`, `trade_mode = DEMO`) | Attach and read identity — see R-1 | identity lines from R-1 | `BLOCKED` — requires an attach to the broker terminal; this workspace is offline-only for every agent turn (`AI_WORK_PROTOCOL.md` §7), and no operator authorisation for a live attach exists for this run |
| P-8 | DEMO execution mode enabled | Observation: `[execution].mode` in `configs/config.toml` | `"DEMO"` | `BLOCKED` — the file carries `mode = "DRY_RUN"`, and the loader rejects `DEMO` while `approvals/A-05.json` is absent (it is absent). Enabling it is an owner decision, not a checklist step |
| P-9 | Offline reinstall proof (`WHEELHOUSE.sha256`) | `Test-Path wheelhouse` | `True` | `BLOCKED` — no `wheelhouse/` directory exists in this tree, though `WHEELHOUSE.sha256` and `scripts/build_wheelhouse.py` do; the manifest currently describes a folder that is not present |
| P-10 | Instrument is `XAUUSD.` — gold vs USD, one alias, no substitution | observation: `[symbol_expectations].aliases = ["XAUUSD."]`, `required_symbol_name = "XAUUSD."`, `required_profit_currency = "USD"`; policy `xauusd_identity_v3` | exactly one symbol matches the alias list; when it is absent, the resolver returns `NOT_FOUND` instead of substituting a similar gold name | `CHECKABLE` (static half) — the live corroboration is R-2 and is `BLOCKED` |

## 2. Read-only checks

These five checks are the live gate. Four of them need the running terminal; the fifth is a
database report whose *pass* criterion still depends on a collection run. All five are
`BLOCKED` today — each item states its command and its exact expected output so that an
authorised operator can run it without re-deriving anything.

### R-1 Connection

```powershell
& $py scripts\preflight.py
```

Expected: exit code `0`, and every line below present and matching. The script prints one
`STATUS  check = value` line per check plus an evidence path and a verdict line.

```
PASS    python = 3.11.8            (<abs path to .venv\Scripts\python.exe>)
PASS    config = schema=1 mode=DRY_RUN   (policy=xauusd_identity_v3)
PASS    terminal_exe = C:\Program Files\Aron Markets MT5\terminal64.exe   (<bytes> bytes)
PASS    metatrader5 = 5.0.6231
PASS    terminal_attach = <install dir reported by the terminal>   (build=<n>)
PASS    account_identity = {"company": "Aron Markets Ltd", "currency": "USD", "leverage": "...", "server": "AronMarkets-Demo", "trade_mode": "DEMO"}
PASS    account_mode = DEMO   (AronMarkets-Demo)
PASS    symbol_resolution = VERIFIED   (exact identity 'XAUUSD.' corroborated by live broker metadata | top=...)
PASS    spread_points = [<n>, <n>, <n>]
evidence: <…>\evidence\preflight-<YYYYMMDD>T<HHMMSS>Z.json
verdict: PASS
```

Failure modes are values, not tracebacks: exit `1` on interpreter/config/terminal/package
failure, exit `2` when the account identity is not the approved DEMO identity (in which case
`symbol_resolution` and `spread_points` print `NOT CHECKED`, never `PASS`). The identity
report is scrubbed of account numbers (`scrub_mapping`, `scripts/preflight.py`), and reads
identity fields only — never `balance`, `equity`, `margin*`, `profit`.

Status: `BLOCKED` — attach required (P-7).

### R-2 Symbol map

Same command as R-1; the map is the `symbol_resolution` line plus the `observed` block in the
evidence JSON. The expected map for `XAUUSD.` is fixed by `[symbol_expectations]` in
`configs/config.toml` and applied by `src/guardian/domain/symbols.py:157-184`:

| Field | Expected |
|---|---|
| `name` | `XAUUSD.` exactly (alias list has one entry; case-insensitive compare) |
| `path` | contains the configured token (`[symbol_expectations].required_path_token`, currently `Spot Metals`) |
| `currency_profit` | `USD` |
| `contract_size` | `100` |
| `tick_size` | `0.01` |
| `digits` | `2` |
| `trade_mode` | `4` (full trading) |
| resolution status | `VERIFIED`, policy `xauusd_identity_v3` |

Any single mismatch yields status `METADATA_MISMATCH` with the field list — and `preflight`
maps that to `BLOCKED`, exit `2`. The exact-identity policy never substitutes a lookalike
(`XAUEUR.`, `GOLDX`): a mismatch is a stop, not a warning.

Status: `BLOCKED` — the live half needs the attach; the static half (alias list and expected
values above) is readable in `configs/config.toml` today.

### R-3 Server-time probe

```powershell
& $py scripts\collect.py --bars M1 --count 5
```

Expected, in the printed JSON: `"status": "OK"` (or `"DEGRADED"` with a reason that names the
clock), exit code `0`, and one row in `time_sync` per run. The probe is
`estimate_server_offset`: ten attempts, at least three fresh ticks required, median rounded to
whole minutes, MAD reported as seconds (`src/guardian/adapters/mt5_market.py:139-165`). The
measured offset must agree with the modelled broker clock within 90 s
(`src/guardian/domain/market/broker_clock.py:64-65`), where the model is `+7,200 s` winter and
`+10,800 s` summer (`:17-18`).

Read the outcome as follows:

| Printed result | Meaning | Continue? |
|---|---|---|
| `"status": "OK"`, fresh `time_sync` row `status=HIGH`, `mad_ms` ≤ 2000 | offset measured and consistent with the model | yes |
| `"status": "DEGRADED"`, reason `clock_unverified:no_fresh_ticks` | no fresh ticks (quiet market or daily halt); bars are timestamped by the model, not by evidence | no — re-run inside an active session |
| reason `server offset <n>s does not match the modelled broker clock (<m>s)` | measured offset contradicts the model | no — this is the DST gap, not a glitch |
| reason `server clock unstable (MAD <n>s > 2s)` | samples disagree | no |
| exit `2` with `window ends in the future` / `window ... exceeds max_tick_window_h=6` / `quota_exceeded` | window or quota refusal | no |

Status: `BLOCKED` twice over.
1. *Execution*: needs the attach (P-7).
2. *Acceptance*: even a matching probe certifies one instant only. The broker's timezone rule
   and DST calendar are not evidenced — `G4` is `BLOCKED`, the European-DST hypothesis is
   `REJECTED` at 79.54 % agreement on the stored history, the session schedule collected for
   this server is empty, and no dated transition list exists. The code's own comment records
   the same limit: the measured offset is evidence, never a conversion input
   (`src/guardian/application/market_data_service.py:82-107`).

Consequence to state plainly: a green R-3 today proves the offset *now*; it does not license
timestamps for the historical window this project needs.

### R-4 Data freshness

```powershell
& $py scripts\data_health.py
```

Expected: exit `0` and a JSON object with `db`, `health`, `last_bars` (one entry per
timeframe in the `Timeframe` enum: `M1`, `M5`, `M15`, `H1`, `H4`) and the five most recent
`recent_runs` rows (`run_id`, `kind`, `timeframe`, `status`, `inserted`, `revised`, `gaps`,
`started_utc`). This script needs no terminal, but it opens the database read-write and
runs the migration ledger check first; on a database that is already current, no migration is
applied.

Freshness is asserted by the collection path, not by this report: a bar feed is `DEGRADED`
with reason `STALE_FEED` when the market is open and the last bar is older than
`stale_after_bars = 2` bars (`src/guardian/domain/market/quality.py:175-198`). Note the two
traps:

- the staleness test is skipped outside market hours, so a weekend or holiday snapshot never
  reads stale;
- `scripts/data_health.py` queries the literal symbol `"XAUUSD."` rather than
  `[symbol_expectations].required_symbol_name`, so a later alias change would make
  `last_bars` read `null` while the script still exits `0`.

Status: `BLOCKED` as a live criterion: no collection may be started, and the only database in
this tree was last written `2026-11-21` (file mtime), so it cannot demonstrate a feed that is
fresh today. The command itself is `CHECKABLE` and is the right first stop when diagnosing a
stale feed.

### R-5 Spread monitor

Observation, from the run in R-1: the `spread_points` line, plus `spread_float`/`spread`
values in the symbol spec.

Expected: every sampled value below `[risk].max_spread_points = 30` in `configs/config.toml`.

Status: `BLOCKED`, and this is the most important item on the sheet, because it is blocked
three ways:

1. *Execution*: needs the attach (P-7).
2. *No gate exists*: `max_spread_points` is parsed at `src/guardian/config/settings.py:384-386`
   and is read nowhere else in `src/` or `scripts/` (verified by searching the whole tree).
   A spread of 400 points would be printed and would block nothing. The configured limit is
   documentation, not a control. `[risk].require_stop_loss` and
   `[risk].min_effective_risk_ratio` are in the same state: parsed, never enforced.
3. *Not a monitor*: `preflight` asks for three samples and the resolver takes them back to
   back with no interval (`src/guardian/application/symbol_service.py:105-110`), so the
   output is a three-sample snapshot of one instant, not a monitor over a session.

The only evidenced spread history is contradictory and unresolved: current DEMO reading 19
points, dataset p50 9 points, no dated spread policy. Until a threshold gate exists, treat R-5
as an observation to record with the run, never as a control.

## 3. Risk calculation with simulated inputs

No account field may be read: approval `A-04` (account financial read) is absent, and the
adapter is forbidden from touching `balance`/`equity`/`margin*`/`profit`
(`tests/security/test_boundaries.py::test_adapters_never_touch_sensitive_account_fields`).
Therefore every input below is simulated and must be labelled as such in the evidence file.

| ID | Item | Value / command | Expected | Status |
|---|---|---|---|---|
| K-1 | Sizing arithmetic on simulated inputs | `$env:PYTHONPATH="src"; & $py -c "from decimal import Decimal as D; from guardian.domain.risk import RiskSpec, position_size as p; s=RiskSpec(D('0.0025'), D('1'), D('0.01'), D('0.01'), D('5')); print(p(D('10000'), D('100'), s))"` | `0.25` — equity 10,000 × 0.25 % = 25.00 currency units of risk; 100 points × 1.00 per point per lot = 100.00 risk per lot; 25.00 / 100.00 = 0.25 lots, a whole number of 0.01 steps | `CHECKABLE` — pure function, no terminal, no account (`src/guardian/domain/risk/sizing.py:71-107`) |
| K-2 | Same inputs, capped by `max_lot` | same call with `RiskSpec(..., D('0.10'))` as `max_lot` | `0.10` — the cap is applied, the budget is not exceeded, no exception | `CHECKABLE` |
| K-3 | Value of one point per lot | derivation, not a lookup: `contract_size 100` × `point 0.01` = `1.00` per point per lot, from the current DEMO symbol spec | `1.00` | `CHECKABLE` for the current DEMO server only — these are `VERIFIED_NOW` values with the standing caveat "historical server configuration may differ"; the terminal also exposes `trade_tick_value` but nothing in the tree compares it to this derivation |
| K-4 | Bridging `[risk].risk_percent` to `RiskSpec.risk_fraction` | observation: `risk_percent = 0.25` means *percent* (`src/guardian/config/settings.py:378-380` accepts `(0, 5]`), while `risk_fraction` must be a *fraction* strictly inside `(0, 1)` (`src/guardian/domain/risk/sizing.py:58`) | an explicit conversion (÷100) with a test, or one unit named in both places | `BLOCKED` — no conversion exists anywhere in `src/` or `scripts/`. Feeding the config value straight in yields a 25 % per-trade risk instead of 0.25 %: a 100× oversizing that sizing accepts and only `max_lot` caps. No approved risk value exists in any case (per-trade cap, window and daily ceilings are all unset) |
| K-5 | Stop distance for a real sizing call | observation: `stop_points` must be a positive `Decimal` from a stop policy | a recorded stop rule with an owner-approved value | `BLOCKED` — no approved stop policy exists; 100 points above is a simulated number chosen for arithmetic, not a strategy parameter |
| K-6 | Equity input for a real sizing call | observation: `equity` must come from an authorised source | a lawfully sourced equity snapshot | `BLOCKED` — `A-04` absent, so the simulated 10,000 is the only admissible input, and every result derived from it is a scenario |

## 4. Fail-closed cases

Every row below must refuse, and the refusal must be the exact exception type named. Rows 1-10
are offline and `CHECKABLE` (row 10 is a cap, not a refusal — it must **not** raise):

```powershell
& $py -m pytest tests\unit\test_risk_sizing.py -q
```

Expected: exit `0`, no failures. The file covers the arithmetic, the cap, and the refusals in
rows 1-10; row 11 is not covered by any test (see K-4).

| # | Input | Expected refusal |
|---|---|---|
| 1 | `equity` passed as `float` or `int` instead of `Decimal` | `RiskError: equity must be Decimal, got float` |
| 2 | `equity` = `NaN` or `Infinity` | `RiskError: equity must be finite` |
| 3 | `equity` ≤ 0 | `RiskError: equity must be positive` |
| 4 | `stop_points` ≤ 0 | `RiskError: stop_points must be positive` |
| 5 | `risk_fraction` = 0 or ≥ 1 | `RiskError: risk_fraction must be strictly between 0 and 1` (raised when the spec is built) |
| 6 | `min_lot` not a multiple of `lot_step` | `RiskError: min_lot must be a multiple of lot_step` |
| 7 | `max_lot` < `min_lot` | `RiskError: max_lot must be greater than or equal to min_lot` |
| 8 | size below one lot step (e.g. equity 10, stop 10,000 points) | `RiskError: computed size is below one lot step (0.01)` |
| 9 | size below `min_lot` after rounding | `RiskError: computed size <n> is below min_lot <m>` |
| 10 | size above `max_lot` | **not** an error: returns `max_lot` exactly (capped, never rounded up) |
| 11 | a percentage handed in where a fraction is required | must be refused by construction — today it is accepted and silently multiplied by 100 (K-4). `BLOCKED` |

Two failure-mode caveats that belong on the sheet because they weaken the guarantee:

- *Decimal context*: `position_size` divides and rounds inside whatever global decimal context
  is active and nothing pins it. At `prec=3` the same inputs returned 12 lots where the true
  floor is 11.9, so the round-down guarantee is conditional on context precision. Status:
  `PARTIAL` — known, not fixed, no test traps the context.
- *Spread and stop-loss limits*: `max_spread_points` and `require_stop_loss` are parsed and
  never enforced (R-5). A sizing call does not know the spread, so cost-inclusive refusal is
  `BLOCKED`, not implemented.

## 5. Startup, shutdown, recovery

| ID | Item | Command or observation | Expected | Status |
|---|---|---|---|---|
| S-1 | Start from the project venv | `& $py -c "import sys; print(sys.version_info[:2])"` | `(3, 11)` | `CHECKABLE` |
| S-2 | Migration ledger is idempotent and tamper-evident | `& $py -m pytest tests\unit\test_storage.py tests\unit\test_migration_reversal.py tests\unit\test_sqlite_pragmas.py -q` | exit `0`, no failures; `apply_migrations` returns `[]` on a current database, and raises `MigrationError` if a migration file changed after it was applied (`src/guardian/storage/db.py`) | `CHECKABLE` |
| S-3 | Attach binds the approved terminal only | `require_terminal_path_match = true`; `attach()` compares the reported install directory with `APPROVED_TERMINAL_PATH` and raises `TerminalGuardError` on mismatch (`src/guardian/adapters/mt5_readonly.py:56-79`) | a mismatch refuses before any read | `BLOCKED` — attach required (P-7) |
| S-4 | Shutdown releases the terminal | observation: `detach()` calls `mt5.shutdown()` in a `finally` (`mt5_readonly.py:84-90`; called from `symbol_service.resolve` `finally` and from both collection paths) | after any run, no Python process holds an MT5 IPC session; the terminal itself stays open | `BLOCKED` — attach required |
| S-5 | Database handle closed on exit | observation: `scripts/signals.py` closes the connection in `finally`; the other CLIs rely on process exit, which leaves the WAL for SQLite's own replay | no lock left on `data/guardian.sqlite3`; no reliance on a graceful close for durability | `CHECKABLE` (by inspection) |
| S-6 | WAL state after a clean exit | `Get-ChildItem data\guardian.sqlite3*` | main file present; `-wal`/`-shm` may persist after a clean exit because the database runs in WAL mode (`src/guardian/storage/db.py`, `PRAGMA journal_mode = WAL`) — their presence is not a fault, their disappearance is not a proof | `CHECKABLE` |
| S-7 | Detect a run abandoned by a crash | `& $py -c "import sqlite3; c=sqlite3.connect('file:data/guardian.sqlite3?mode=ro', uri=True); print(c.execute(\"SELECT run_id, kind, timeframe, status, started_utc FROM feed_runs WHERE status='RUNNING' ORDER BY started_utc DESC\").fetchall())"` | `[]` — no dangling run | `CHECKABLE` (strictly read-only connection) |
| S-8 | Reconcile a dangling `RUNNING` row | observation: `record_run_start` writes `RUNNING` (`src/guardian/storage/market_store.py:79-86`) and no code path in the tree transitions an abandoned run out of it | a documented manual reconciliation that writes `finish_run(..., status=...)` with a reason | `BLOCKED` — no automatic sweep, no script, and a manual write to the ledger needs a recorded decision; until then a crash leaves a row that only a human can close, and its counts must not be read as complete |
| S-9 | Recovery of a quarantined run | `& $py scripts\quarantine.py status` | the list of currently quarantined runs; `apply`/`restore` keep every row and the previous status in `audit_events`, and never delete | `CHECKABLE` |
| S-10 | Recovery of an interrupted schema apply | observation: `apply_migrations` refuses to adopt objects that already exist and tells the operator to resolve the database manually (`src/guardian/storage/db.py`, adoption guard) | a manual, recorded resolution; never a silent re-apply | `BLOCKED` for automation — by design the tool refuses rather than repairs, so recovery here is a human procedure with its own evidence |
| S-11 | Re-collection is idempotent | observation: bars are upserted and the run reports `inserted`/`revised`/`gaps` (`scripts/collect.py` payload) | a re-run over the same window reports `revised` > 0 with `inserted` = 0, not duplicated rows | `BLOCKED` — needs the terminal; the nearest offline equivalent is the fixture database, not the DEMO server |

## 6. What is explicitly NOT done

| ID | Not done | How that is checkable | Status |
|---|---|---|---|
| N-1 | No order submission | static AST check over `src/` and `scripts/`: `& $py -m pytest tests\security\test_boundaries.py -q` → expected 5 passed. The check bans `order_send`, `order_check`, `order_calc_margin`, `order_calc_profit` as calls *and* as attribute references (`tests/security/test_boundaries.py:14,27`) | `CHECKABLE` |
| N-2 | No position changes | observation: no `positions_get`, `positions_total`, position modify or close call exists anywhere under `src/` or `scripts/`; the only match for an order/position API name in the adapters is a docstring line stating that it never imports them (`src/guardian/adapters/mt5_market.py:7`) | `CHECKABLE` |
| N-3 | No account settings change | observation: `account_info()` is read for five identity fields only (trade_mode, server, company, currency, leverage) and nothing else is requested from the account (`src/guardian/adapters/mt5_readonly.py:135-150`); no account-write API is used, and `balance`/`equity`/`margin*`/`profit`/`credit` may not appear in the adapter at all (enforced by `test_adapters_never_touch_sensitive_account_fields`) | `CHECKABLE` |
| N-4 | No live mode | observation: `configs/config.toml` has no live flag; `test_no_live_trading_flags_in_config` bans `live_mode`, `allow_live`, `live_trading = true`, `force_live` | `CHECKABLE` |
| N-5 | No DEMO execution | observation: `mode = "DRY_RUN"` and `approvals/A-05.json` absent; execution stays disabled regardless of this checklist | `CHECKABLE` |
| N-6 | No tick storage on an unverified clock | observation: a tick run with an unverified clock returns `BLOCKED` with the clock reason instead of writing rows (`src/guardian/application/market_data_service.py:241-243`) | `CHECKABLE` (by inspection) |
| N-7 | No claim of independent inspection | observation: gate `G9` = `BLOCKED`; `Gates ACCEPTED: 0 / 10` in `ACCEPTANCE_GATES.md` | `CHECKABLE` |

## 7. What must change before any BLOCKED item can flip

| Blocked item(s) | What would move it |
|---|---|
| P-7, R-1, R-2, R-3, R-5 | an authorised operator at the terminal, inside an active session, with the offline-only boundary lifted for that run by the owner |
| P-8, N-5 | owner decision plus `approvals/A-05.json`; until then `mode` stays `DRY_RUN` |
| P-9 | build and commit-freeze the wheelhouse, or retire `WHEELHOUSE.sha256` |
| R-3, acceptance half | dated broker documents for the server offset, DST transition dates and the session schedule (`G4`, B-02) |
| R-4 | a permitted collection run, or a recorded acceptance that the stored feed ends `2026-11-21` |
| R-5 | a spread threshold gate in code, with a test that fails when the spread exceeds `max_spread_points`, and an interval-sampled monitor |
| K-4, K-5, K-6 | one recorded unit for risk (`percent` or `fraction`) with a tested conversion, an approved per-trade cap, and an `A-04` authorisation for any real equity value |
| S-8, S-10 | a documented manual recovery procedure with its evidence, and (for S-8) a decision authorising the ledger write |

## 8. Provenance of the expectations above

- `configs/config.toml` — mode, approved terminal path, identity expectations, symbol
  expectations, risk limits, market-data thresholds.
- `src/guardian/config/settings.py` — which keys are validated, and with which bounds.
- `src/guardian/adapters/mt5_readonly.py`, `src/guardian/adapters/mt5_market.py` — the
  read-only MT5 surface and the offset estimator.
- `src/guardian/domain/symbols.py` — exact-identity resolution and the corroboration fields.
- `src/guardian/domain/market/broker_clock.py`, `session.py`, `quality.py` — clock model,
  session calendar, staleness.
- `src/guardian/domain/risk/sizing.py` — sizing contract and every refusal.
- `scripts/preflight.py`, `scripts/collect.py`, `scripts/data_health.py`,
  `scripts/quarantine.py` — the four commands cited.
- `tests/security/test_boundaries.py`, `tests/unit/test_risk_sizing.py` — the offline gates.
- `ACCEPTANCE_GATES.md`, `approvals/README.md`, `reports/B02_BROKER_EVIDENCE_MATRIX_20261210.md`
  — gate states and broker-evidence gaps quoted in the block reasons.
