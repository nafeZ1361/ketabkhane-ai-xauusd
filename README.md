# ketabkhane-ai-xauusd

[![CI — Test & Evidence Gate](https://github.com/nafeZ1361/ketabkhane-ai-xauusd/actions/workflows/ci.yml/badge.svg)](https://github.com/nafeZ1361/ketabkhane-ai-xauusd/actions/workflows/ci.yml)
[![Governance — Drift Sentinel](https://github.com/nafeZ1361/ketabkhane-ai-xauusd/actions/workflows/gov-drift.yml/badge.svg)](https://github.com/nafeZ1361/ketabkhane-ai-xauusd/actions/workflows/gov-drift.yml)
[![guardian-ci](https://github.com/nafeZ1361/ketabkhane-ai-xauusd/actions/workflows/guardian-ci.yml/badge.svg)](https://github.com/nafeZ1361/ketabkhane-ai-xauusd/actions/workflows/guardian-ci.yml)

Auditable XAUUSD research, backtesting, and validation system.

## Layout
- `src/xauusd_research/` - MVP-1 core: schema/TSV loader, timezone conversion, validation, strategies, backtest, streaming engine, report, CLI
- `tests/` - unit and end-to-end tests, plus the synthetic fixture
- `scripts/` - fixture generator, quality gate, dataset audit, parity check, full run
- `docs/` - governing documents and evidence (incl. `docs/agent-log/` - dated agent work logs)
- `ایجنت/xauusd-guardian/` - nested Guardian project (DEMO-only market-data/signal system) with its own `AGENTS.md`, tests, and `guardian-ci` workflow; see its `README.md`
- `legacy/source/` - archived original library (quarantined, never imported)
- `data/` - local market data (gitignored; never commit CSV/TSV)
- `artifacts/` - generated outputs (gitignored)

## Quick start (no installation, stdlib only)

```powershell
python run_mvp.py run --csv tests/fixtures/synthetic_500.csv --out artifacts\test
```

Outputs: `trades.csv` (UTC timestamps), `summary.json`, `manifest.json` (SHA-256).
Every result carries `NO_TRADING_COSTS` until a documented broker cost model exists.

### Real MT5 export (TSV, `<DATE>` headers, Kyiv server time)

```powershell
python run_mvp.py run --csv "data\XAUUSD_M1_201610030100_202610092354.csv" --out artifacts\full --mode stream
```

- `--server-tz eu-dst` (default) converts Europe/Kyiv server time to UTC; alternatives: `fixed+2`, `fixed+3`, `utc`.
- `--mode auto` streams files larger than 64 MB; `stream` forces constant-memory processing (peak RSS ~21 MB on a 300k-row sample, independent of file size apart from the trade list).
- Spring-forward gaps and autumn ambiguous hours are rejected instead of silently guessed.

### Local UI (read-only skeleton)

```powershell
python -m xauusd_research.ui --port 8765
# GET http://127.0.0.1:8765/health
# GET http://127.0.0.1:8765/quality
# GET http://127.0.0.1:8765/  (run form)
# POST http://127.0.0.1:8765/runs  {"dataset":"<file in data/>","strategy":"ma_5_20"}
```

Contract: `docs/UI_CONTRACT.md`. Localhost only, no write endpoints.

### Quality gate

```powershell
python scripts\quality.py
```

Runs the full test suite and measures line coverage of `src/xauusd_research` (threshold 80%).

### Doc-drift check (local + CI, read-only)

```powershell
python scripts\check_doc_drift.py
```

Same check as the read-only `gov-drift.yml` workflow (docs-paths + daily schedule;
never commits or pushes). On drift it fails and requires a reconciliation PR
(AGENTS.md rules 2-4, 6); `legacy/source/` is excluded from the scan. Optional
pre-push hook: `git config core.hooksPath .githooks` (run it yourself once first).

### Documents
- `docs/PROJECT_CHARTER.pdf` / `.md` - mother charter (authoritative PDF)
- `docs/CURRENT_STATE.md` - phase, gate status, next allowed action
- `docs/OPEN_ISSUES.md` - open issues with IDs and closure conditions
- `docs/DECISION_LOG.md` - decisions, including pre-registered acceptance criteria
- docs/ROADMAP.md - next phase plan (UI, DSL, optimizer)
- docs/evidence/ - audit, coverage, end-to-end, parity and full-run evidence

### Broker costs (optional)

```powershell
python run_mvp.py run --csv data\sample_300k.tsv --out artifacts\cost_demo ^
  --mode stream --broker-profile config\broker_profile.json
```

- Copy `config/broker_profile.example.json` to `config/broker_profile.json` and fill every
  value from the MT5 symbol specification and your account commission schedule.
- Missing or null fields are rejected (`UnknownSpecError`): the pipeline never invents costs.
- Labels: `NO_TRADING_COSTS` (price units), `PROVISIONAL_COST_SCENARIO` (unverified profile),
  `VERIFIED_COSTS` (documented profile with `verified: true`).
- `summary.json` reports `pnl_unit` so price-unit and account-currency results are never mixed.

## Hard rules
Never commit CSV/TSV market data, secrets, or files larger than 5 MB (the synthetic
fixture under `tests/fixtures/` is the only committed data file).
`legacy/source/` is a read-only archive: never execute or import it.