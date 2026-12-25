# ketabkhane-ai-xauusd

Auditable XAUUSD research, backtesting, and validation system.

## Layout
- `src/xauusd_research/` - MVP-1 core: schema/TSV loader, timezone conversion, validation, strategies, backtest, streaming engine, report, CLI
- `tests/` - unit and end-to-end tests, plus the synthetic fixture
- `scripts/` - fixture generator, quality gate, dataset audit, parity check, full run
- `docs/` - governing documents and evidence
- `legacy/source/` - archived original library (quarantined, never imported)
- `data/` - local market data (gitignored; never commit CSV/TSV)
- `artifacts/` - generated outputs (gitignored)

## Quick start (no installation, stdlib only)

```powershell
python run_mvp.py run --csv tests/fixtures/synthetic_500.csv --out artifacts\test
```

Outputs: `trades.csv` (UTC timestamps), `summary.json`, `manifest.json` (SHA-256).
Results carry `NO_TRADING_COSTS` (price units) unless `--broker-profile` is given;
see "Broker costs" below.

## Requirements and installation

- Python `>=3.11,<3.12` (official contract; local target `C:\Python311\python.exe`). The library is stdlib-only: no runtime dependencies. Running the tests additionally needs `pytest` (pinned `pytest==8.3.4` in CI).
- Optional install (enables the `xauusd-research` console command and `python -m xauusd_research.cli`):

```powershell
pip install .
xauusd-research run --csv tests/fixtures/synthetic_500.csv --out artifacts\test
```

- ML-012 experiment runner (research only, strict JSON config, writes result/model/manifest with SHA-256):

```powershell
python -m xauusd_research.ml_engine.runner --csv tests/fixtures/synthetic_500.csv --out artifacts\ml012
```

## Limitations (read before trusting any number)

- **No execution authority.** This project is research/backtesting only. There is no broker/terminal connection, no order path, and no DEMO/LIVE capability anywhere in the tree. ML output carries `execution_authority: NONE`.
- **Timezone `UNVERIFIED`.** Server-time conversion uses the `eu-dst` policy by default, but broker timezone/DST has no authoritative evidence yet; the corrected real-data database is not in this repo.
- **Reference backtest BLOCKED; statistical acceptance BLOCKED.** The A3 grid result was exploratory (preregistration written after execution), DSR fails its gate, and no new grid may run without a new preregistration (owner decisions O1-O6 in docs/evidence/).
- **No real market data in the repo.** `data/` is gitignored and empty except `.gitkeep`; tests run on the committed synthetic fixture (`tests/fixtures/synthetic_500.csv`, deterministic plumbing only — not evidence about markets). Commands below that reference `data\sample_300k.tsv` require your own local, provenance-tracked export.

### Real MT5 export (TSV, `<DATE>` headers, Kyiv server time)

```powershell
python run_mvp.py run --csv "data\XAUUSD_M1_201610030100_202610092354.csv" --out artifacts\full --mode stream
```

- `--server-tz eu-dst` (default) converts Europe/Kyiv server time to UTC; alternatives: `fixed+2`, `fixed+3`, `utc`.
- `--mode auto` streams files larger than 64 MB; `stream` forces constant-memory processing (peak RSS ~21 MB on a 300k-row sample, independent of file size apart from the trade list).
- Spring-forward gaps and autumn ambiguous hours are rejected instead of silently guessed.

### Local UI (read-only skeleton)

Run from the repository root (or after `pip install .`). Linux/macOS:

```bash
PYTHONPATH=src python -m xauusd_research.ui --port 8765
# GET  http://127.0.0.1:8765/health
# GET  http://127.0.0.1:8765/quality
# GET  http://127.0.0.1:8765/  (run form)
# POST http://127.0.0.1:8765/runs  {"dataset":"<file in data/>","strategy":"ma_5_20"}
```

Windows (PowerShell): `$env:PYTHONPATH='src'; python -m xauusd_research.ui --port 8765`

Contract: `docs/UI_CONTRACT.md`. Localhost only. The only write endpoint is `POST /runs`, which writes run artifacts under `artifacts/ui_runs/`.

### Quality gate

```powershell
python scripts\quality.py
```

Runs the full test suite and measures line coverage of `src/xauusd_research` (threshold 80%).

### Documents
- `docs/PROJECT_CHARTER.pdf` / `.md` - mother charter (authoritative PDF)
- `docs/CURRENT_STATE.md` - phase, gate status, next allowed action
- `docs/OPEN_ISSUES.md` - open issues with IDs and closure conditions
- `docs/DECISION_LOG.md` - decisions, including pre-registered acceptance criteria
- docs/ROADMAP.md - next phase plan (UI, DSL, optimizer)
- docs/evidence/ - audit, coverage, end-to-end, parity and full-run evidence

### Broker costs (optional)

```powershell
python run_mvp.py run --csv tests/fixtures/synthetic_500.csv --out artifacts\cost_demo ^
  --broker-profile config\broker_profile.json
```

(Larger local exports such as `data\sample_300k.tsv` are not in this repo; add `--mode stream` for big files.)

- Copy `config/broker_profile.example.json` to `config/broker_profile.json` and fill every
  value from the MT5 symbol specification and your account commission schedule.
- Missing or null fields are rejected (`UnknownSpecError`): the pipeline never invents costs.
- Labels: `NO_TRADING_COSTS` (price units), `PROVISIONAL_COST_SCENARIO` (unverified profile),
  `VERIFIED_COSTS` (documented profile with `verified: true`).
- `summary.json` reports `pnl_unit` so price-unit and account-currency results are never mixed.

## Development workflow

- **Tests and gates:** `PYTHONPATH=src python -m pytest`, `PYTHONPATH=src python scripts/quality.py`
  (coverage over the whole package, gate 80%), `python scripts/check_parity.py --csv tests/fixtures/synthetic_500.csv`
  (optionally `--trend-window N --profile config/scenario_s1.json`).
- **Error ledger:** `docs/errors.jsonl` is a hash-chained record of defects. Every FIXED entry must point
  at an existing regression test; OPEN entries need a reason. Validate with `python scripts/check_error_ledger.py`;
  add with `--append '<json>'`. Never edit it by hand.
- **Optional pre-commit guard:** `git config core.hooksPath scripts/git-hooks` (run once per clone).
- **Claude Code agents and skills (project-specific):** `.claude/agents/` (read-only auditors and a test
  engineer) and `.claude/skills/` (doc-state-sync, backtest-parity, evidence-hygiene, error-regression,
  validating-xauusd-strategies). Rules they follow are in `AGENTS.md`.
- **Smoke test on the fixture:** `python quick_run.py` runs end to end and prints 0 trades on the 500-candle fixture (verified). It is a smoke test, not a performance result.

## Hard rules
Never commit CSV/TSV market data, secrets, or files larger than 5 MB (the synthetic
fixture under `tests/fixtures/` is the only committed data file).
`legacy/source/` is a read-only archive: never execute or import it.