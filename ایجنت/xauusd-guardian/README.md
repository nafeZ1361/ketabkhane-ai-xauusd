# XAUUSD Guardian

DEMO-only, offline-first XAUUSD research and execution system. Python 3.11, standard library first.

**LIVE TRADING IS UNSUPPORTED AND PROHIBITED.**

## Status

As of 2026-12-03: Phases 0–11 are accepted/closed as recorded in `PROJECT_STATE.md`. Phase 12 technical CI and independent Inspector checks passed on candidate `a4ad1cd`; Trusted Inspector Attestation also passed (run `47185810544`). **Phase 12 owner authorization remains BLOCKED**: formal authenticated A-04 is absent and the hybrid numerical risk policy is not approved. No account financial read, DEMO order execution or trading action is authorized. LIVE and CONTEST remain forbidden.

The product goal and full capability target are recorded in `GUARDIAN_INTELLIGENCE_TARGET.md`. This includes strict DEMO/REAL account separation, dynamic account capital, capital and daily/cumulative risk controls, market/broker intelligence, historical similarity, governed ML, learning memory, independent safety, and measurable validation. These are target requirements, not claims that every capability is implemented.

**Any AI agent starting work here: read `AGENTS.md`, `HANDOFF/00_READ_ME_FIRST.md`, `PROJECT_STATE.md`, `DECISIONS_LOG.md`, and `GUARDIAN_INTELLIGENCE_TARGET.md`.** `PROJECT_STATE.md` and the append-only `DECISIONS_LOG.md` are the status authorities; older handoff snapshots are historical context only.

## Layout

```text
xauusd-guardian/
├── AGENTS.md  PROJECT_STATE.md  DECISIONS_LOG.md  README.md  CHANGELOG.md
├── pyproject.toml  requirements.lock
├── configs/config.toml
├── approvals/            signed-off approval records (hash-chained)
├── src/guardian/
│   ├── contracts/        versioned data contracts (no I/O)
│   ├── domain/           pure logic: symbol resolution
│   ├── config/           TOML settings loader (strict, fail-closed)
│   ├── observability/    logging + redaction
│   ├── storage/          sqlite + migrations runner
│   ├── audit/            hashing + run manifests
│   └── adapters/         MT5 read-only adapter (only place importing MetaTrader5)
├── migrations/
├── scripts/preflight.py
├── tests/{unit,security}
├── data/ logs/ reports/ evidence/
```

## Install (project-local only)

```powershell
cd xauusd-guardian
C:\Python311\python.exe -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.lock
```

No global installs, no PATH changes. The AutoClaw bundled Python 3.13 is never used here.

## Run

```powershell
.\.venv\Scripts\python.exe -m pytest          # test suite
.\.venv\Scripts\python.exe scripts\preflight.py   # read-only environment gate
```

`preflight.py` is read-only: it attaches to the already-running terminal and never sends orders.

## Known blocker

On this broker the strict spec resolver (`xauusd_strict_v1`) returns `AMBIGUOUS` because four symbols tie at score 6. The evidence-based amendment `spot_metal_usd_v2` resolves `XAUUSD.` uniquely but is **PENDING_APPROVAL** (D-003) and is therefore not the default.


## Broker clock and commission diagnostics (D-059/D-060)

MT5 Python API bar/tick epochs are UTC. Never apply the broker's UTC+2/UTC+3
display offset to stored timestamps. The offset is a separate wall-clock view
for broker-session/day grouping.

- MQL5 read-only clock probe: `tools/mt5/GuardianServerClockProbe.mq5`
- Analyse the resulting Common Files CSV:
  `python scripts/analyze_mql5_clock_probe.py GuardianClockProbe.csv --out evidence/clock_probe_analysis.json`
- Recheck UTC timestamp semantics on an M1 export:
  `python scripts/analyze_server_time.py data/raw/aronmarkets_xauusd_m1_20171001_20261204.tsv --out evidence/data/server_time_analysis.json`
- Compare commission assumptions from a CSV containing one row per opening/closing deal
  (`time_utc_epoch,volume_lots`); broker-day grouping is derived automatically:
  `python scripts/run_commission_scenarios.py --input data/demo_deals.csv --input-kind deals --out reports/commission_scenarios.json`
  A pre-grouped daily CSV (`broker_day,two_sided_volume_lots`) is also supported with `--input-kind daily`.

The published Standard commission schedule is a provisional scenario for DEMO
applicability, not verified historical commission. The scenario input must
contain opening plus closing volume grouped by the broker's 23:59-to-23:59 day.
The M1 price dataset alone cannot establish commissions.

To bridge an offline backtest report to the scenario calculator, first run the
reference backtest with `--commission-per-round-trip 0`, then provide an
explicit zero-based `trade_index,volume_lots` CSV and run
`scripts/export_backtest_commission_deals.py`. Feed its output to
`scripts/run_commission_scenarios.py --input-kind deals`. The bridge never
infers lot size and does not modify backtest P/L; its limitations and exact
commands are documented in `reports/BACKTEST_COMMISSION_PIPELINE_20261204.md`.
