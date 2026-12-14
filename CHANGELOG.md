# Changelog

Research project (`xauusd-research`, stdlib-only). Format loosely follows Keep a Changelog.
Dates are the project's working dates.

## 2026-12-14 — Advisory-review remediation (DEC-2026-034..038)

### Changed
- `scripts/quality.py`: coverage gate now measures the **whole package** — `src/xauusd_research/**/*.py`
  plus `validation/*.py` (2335 statements) — and traces worker threads (`threading.settrace`).
  Reported coverage changes from 95.78% (758 stmts) to **93.96% (2194/2335)**.
- `validation/verdict.py` reads thresholds from `config/gates.yaml` (`verdict:` block) instead of
  hardcoded defaults; new `config_hash` pin `0f7d6e81…` in `validation/gates.sha256`.
- `validation/ledger.py` rows now carry provenance: `seed`, `data_sha256`, `gates_sha256`, `commit`.
- `src/xauusd_research/backtest.py` + `report.py`: metrics serialised with `allow_nan=False`;
  infinite profit factor becomes `null` + `profit_factor_infinite: true`.
- `meta_labeling.get_triple_barriers`: conservative default `assume_intrabar="sl_first"`,
  parameterised `point_size`, explicit opt-in `pt_first`.
- CI: `ci.yml` adds `check_repo_hygiene`, `hash_gates.py --check`, `check_parity` on the fixture,
  pytest 9.2.0 via hash-pinned `requirements-ci.txt`; nested suite moves from the nested
  `requirements.lock` (379 tests) and runs on Windows **and** Linux; new optional `research-ci` job.
- `pytest.ini` removed; `pyproject.toml` is the single pytest config source.
- `quick_run.py`: honest exit codes (0 only with trades, 1 on zero trades), `ma_5_20` fixture demo,
  shebang added. `scripts/run_full.py|sweep.py|sweep3.py` take `--csv` (no hardcoded Windows paths);
  `run_full.py` reports peak RSS on Linux too.
- `scripts/check_doc_drift.py`: every anchored test-count claim (root and nested) must match
  pytest; covers `vault/` and `.github/skills/`; verifies the gates pin.
- `research/` directory added (relocated `research_edge.py` + 2 pandas/sklearn tests from the
  Guardian tree) with hash-pinned `research/requirements.lock`.

### Added
- `scripts/run_validation.py` — walk-forward + PSR + bootstrap + PBO + gates + ledger runner.
- `scripts/gap_sensitivity.py` — implementation of locked pre-registration DEC-2026-027 (fail-closed).
- `LICENSE` (MIT), `CHANGELOG.md`, `requirements-ci.txt`, `research/README.md`, `research/requirements.lock`.
- Tests: `test_quality_tool.py`, `test_ui_security.py`, `test_verdict_gates.py`,
  `test_run_validation.py`, `test_gap_sensitivity.py`, `test_quick_run.py`, `TestBarrierConvention`,
  `LedgerProvenanceTests` → root suite **185 passed** (was 150).

### Removed
- Dead `strategy_generator.count_families()`.
- `collect_ignore` hack in the nested Guardian `tests/conftest.py` (files relocated to `research/`).

## Earlier
See `docs/agent-log/` (dated work logs) and `docs/DECISION_LOG.md` (DEC-2026-001..033).
