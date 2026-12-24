# 2026-12-10 — DEMO readiness checklist (no order path)

- ROLE: Developer · ACTOR: AutoClaw (checklist-author; no order path, no broker connection)
- SCOPE: Author one English, operator-facing DEMO readiness checklist for the Guardian tree
  and save it in the repository. In scope: reading the Guardian source/config/tests, running
  offline checks, writing the checklist, this log, and the status note. Out of scope and not
  touched: any MT5 attach, `scripts/preflight.py`, `scripts/collect.py`,
  `scripts/data_health.py`, `scripts/quarantine.py`, any order/position/account-write path,
  any code change under `src/` or `scripts/`, any commit or push, `legacy/source/`.
- BASE: HEAD `fa642b724cd3b5cc0d83e59b608dae646fde81b5` · branch
  `fix/w1-timezone-validation` · worktree `13 M / 184 ??` · scoped snapshot taken **after** the
  work (Guardian tree, excluding `.venv`, `data`, `__pycache__`, `.pytest_cache`; the two log
  copies live outside that tree) `274 files` →
  `09597d9ca4b0274402a0464394750940e32e21a31d3e065b730ec90844d89ec4`. No pre-work baseline
  snapshot was taken; this is the post-work state and the number to compare against. It is
  scoped, not a full-tree manifest: the 155 MB CSV at the workspace root is excluded on purpose.
- CHANGED:
  - `ایجنت/xauusd-guardian/reports/DEMO_READINESS_CHECKLIST_20261210.md` —
    `2cddd3fc57fd7081a533381219e0348d6475b16dd4da70356e9a404aeb4dbf14` (26,352 bytes)
  - `docs/agent-log/2026-12-10-demo-readiness-checklist.md` — this file
  - `ایجنت/agent-log/2026-12-10-demo-readiness-checklist.md` — byte-identical mirror
  - `vault/STATUS.md` — `f0f2daa399b46c39df70f61d8a1fddcac3e133098a46d2da51134778b0416b71`
    (3,086 bytes); stage unchanged, `Updated` moved to 2026-12-10
- TESTS (offline only; `PYTHONDONTWRITEBYTECODE=1`, `-p no:cacheprovider`, no terminal, no network):
  - `git rev-parse HEAD` → exit 0, `fa642b724cd3b5cc0d83e59b608dae646fde81b5`
  - `& .venv\Scripts\python.exe -m pytest tests\security\test_boundaries.py -q -p no:cacheprovider`
    → exit 0, `5 passed`
  - `& .venv\Scripts\python.exe -m pytest tests\unit\test_risk_sizing.py -q -p no:cacheprovider`
    → exit 0, `29 passed`
  - `& .venv\Scripts\python.exe -m pytest tests\unit\test_storage.py tests\unit\test_migration_reversal.py tests\unit\test_sqlite_pragmas.py -q -p no:cacheprovider`
    → exit 0, `54 passed`
  - sizing arithmetic probe (K-1 in the checklist), `PYTHONPATH=src`:
    `RiskSpec(0.0025, 1, 0.01, 0.01, 5)` · `position_size(10000, 100)` → exit 0, prints `0.25`
  - same probe with `max_lot=0.10` → exit 0, prints `0.10` (cap applied)
  - same probe with `equity=10`, `stop=10000` → `RiskError: computed size is below one lot
    step (0.01); raw=0.0000025, risk_amount=0.0250, risk_per_lot=10000`
  - static search for order/position APIs over `src/` and `scripts/` (`order_send`,
    `order_check`, `order_calc_*`, `positions_get`, `positions_total`, `history_deals`) →
    one match, a docstring at `src/guardian/adapters/mt5_market.py:7`; zero calls
  - static search for `max_spread_points`, `min_effective_risk_ratio`, `require_stop_loss`
    → declarations/bounds only in `src/guardian/config/settings.py` (376-413) and in
    `tests/unit/test_config.py`; no consumer in `src/` or `scripts/`
  - `Test-Path 'C:\Program Files\Aron Markets MT5\terminal64.exe'` → `True`
  - `.venv` interpreter version → `3.11.8`; `MetaTrader5` present as
    `metatrader5-5.0.6231.dist-info`
- VERDICT: `BLOCK` — DEMO readiness is not established. Every live check (connection, symbol
  map, server-time probe, spread) is `BLOCKED` in the deliverable: it needs an attach to the
  broker terminal, which the offline-only boundary of this workspace forbids from an agent
  turn. Nothing was executed against MT5 and no order path was opened.
- EVIDENCE: `ایجنت/xauusd-guardian/reports/DEMO_READINESS_CHECKLIST_20261210.md` —
  `2cddd3fc57fd7081a533381219e0348d6475b16dd4da70356e9a404aeb4dbf14`
- FINDINGS raised while authoring (reported, not patched — each would change behaviour and
  needs a recorded decision):
  1. `[risk].max_spread_points = 30`, `[risk].require_stop_loss = true`,
     `[risk].min_effective_risk_ratio = 0.5` are validated at
     `src/guardian/config/settings.py:376-413` and read nowhere else. The config advertises
     three safety gates that do not exist; a spread of 400 points would print and block
     nothing.
  2. `preflight`'s spread samples are three back-to-back reads
     (`src/guardian/application/symbol_service.py:105-110`) — a snapshot of one instant, not a
     monitor.
  3. `scripts/data_health.py` queries the literal symbol `"XAUUSD."` instead of
     `[symbol_expectations].required_symbol_name`, so an alias change would make `last_bars`
     read `null` while the script still exits 0.
  4. `MarketStore.record_run_start` writes `status='RUNNING'`
     (`src/guardian/storage/market_store.py:79-86`) and no code path ever transitions an
     abandoned run out of it: a crash leaves a ledger row only a human can close.
  5. The clock gate compares the measured offset against the European-DST model
     (`src/guardian/domain/market/broker_clock.py:17-18,64-65`), i.e. against the hypothesis
     the broker evidence rejects at 79.54 % (`G4` BLOCKED). Today's winter tolerance happens
     to agree with a `+7,200 s` reading; a DST boundary would either false-block or
     false-pass.
  6. `[risk].risk_percent = 0.25` (a percent, bound `(0, 5]`) has no conversion to
     `RiskSpec.risk_fraction` (a fraction, bound `(0, 1)`): wiring the config straight in
     produces a 25 % per-trade risk instead of 0.25 %.
- REMAINING: owner decisions and evidence this task cannot produce —
  approval `A-05` (absent) before `mode = "DEMO"` may be enabled; `A-04` (absent) before any
  real equity value may be read; dated broker documents for offset, DST transition dates,
  session schedule, commission and effective dates (`B-02`, `G4`); one recorded unit for the
  risk fraction plus an approved per-trade/window/daily cap; a spread threshold gate with a
  test; an operator-run, evidence-filed execution of the five live checks; and an independent
  inspector (`G9`), which this log does not supply — the same workstation authored and ran
  everything here, so nothing in it may be read as independent acceptance.
