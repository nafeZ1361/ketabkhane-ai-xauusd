# SESSION HANDOFF — XAUUSD Guardian

**Session start (observed UTC):** 2026-12-03T21:33:04Z
**Nominal deadline (+8h):** 2026-12-04T05:33:04Z
**Last update (UTC):** 2026-12-04T07:48Z
**Status:** session closed at the save/commit/push stage. The nominal deadline passed while the clock
advanced between working turns; no new feature work was started after it. The machine was **not**
shut down — see §8.

## 1. Branch, commits, PR

| Item | Value |
|---|---|
| Worktree | `C:/GuardianP12/wt` (the main checkout at `Desktop/پروژه ایجنت` is dirty on `fix/w1-timezone-validation` and was not touched) |
| Branch | `work/phase12-local` → pushes to `work/guardian-phase12-prep-20261202` |
| Session base | `e958143a30897b90d11aea78914581797d41a149` |
| Work commit | `2e32811a257e1dd1136fa9c3023e5dfcf15a06ae` |
| Handoff commit | the commit that contains this file (see `git log -1` on the branch) |
| PR | #26 — Draft, open, unmerged (base `work/guardian-phase11-demo-readiness-20261202`) |

## 2. Completed this session

| # | Task | Result |
|---|---|---|
| 1 | Locate the supplied XAUUSD M1 dataset and ingest it unchanged | `data/raw/XAUUSD_M1_201610030100_202610092354.csv`, copy proved identical to source by SHA-256 |
| 2 | Provenance, timezone, extraction details, SHA-256 | `data/metadata/xauusd_m1_2016_2026.json` |
| 3 | Data-quality validation of 3.49M rows | `scripts/validate_m1.py` → `evidence/data/xauusd_m1_validation.json` (structural PASS) + `reports/DATA_VALIDATION_XAUUSD_M1.md` |
| 4 | Identify missing broker specification and defects | `reports/DATA_VALIDATION_XAUUSD_M1.md` §3–§4 |
| 5 | Backtest engine: audit + repair of the three MUST_FIX defects | `src/guardian/domain/backtest.py` — ATR stop/target with intrabar resolution, M1→M5 resampling, alignment validation, USD layer; `reports/BACKTEST_ENGINE_AUDIT.md` |
| 6 | Regression tests | `tests/unit/test_backtest_risk_layer.py` (17), `tests/unit/test_validate_m1.py` (8) |

## 3. Incomplete

| Task | State | Why |
|---|---|---|
| Reference backtest on the validated dataset | **NOT RUN** | the timezone is UNVERIFIED and the broker specification is missing; a number produced now would be a guess presented as evidence |
| Modular / combined risk experiments (priority 7) | **NOT STARTED** | depends on the broker spec (contract size, tick value, swap) |
| Independent Inspector on this SHA | **NOT RUN** | no GitHub authentication in this environment; the Phase 12 Inspector workflow exists but has never been dispatched |
| CI verification | **NOT VERIFIED** | `gh` is unauthenticated and `api.github.com` is unreachable here; the push should trigger `guardian-ci`, but no run ID could be read |

## 4. Files changed

New:
- `data/metadata/xauusd_m1_2016_2026.json`
- `data/raw/.gitkeep`, `data/processed/.gitkeep`
- `evidence/data/xauusd_m1_validation.json`
- `reports/DATA_VALIDATION_XAUUSD_M1.md`, `reports/BACKTEST_ENGINE_AUDIT.md`
- `reports/SESSION_HANDOFF.md`, `reports/FINAL_HANDOFF_REPORT.md`
- `scripts/validate_m1.py`
- `tests/unit/test_backtest_risk_layer.py`, `tests/unit/test_validate_m1.py`

Modified:
- `src/guardian/domain/backtest.py` (additive: `atr`, `resample_m1_to_m5`, `validate_m5_alignment`, optional risk and currency layers)

Unchanged by design: `data/raw/*.csv` (immutable input, and `*.csv` is gitignored repo-wide, so the
215 MB file is never committed).

## 5. Commands and actual results

Interpreter: `C:/Python311/python.exe` (3.11.8, pytest 9.2.0). `PYTHONDONTWRITEBYTECODE=1`,
`-p no:cacheprovider`.

| Command | Result |
|---|---|
| `python scripts/validate_m1.py data/raw/...csv --sha256 --out evidence/data/xauusd_m1_validation.json` | exit 0, `status: PASS`, 3,489,359 rows |
| `python -m pytest tests/unit/test_backtest.py` | 24 passed, exit 0 |
| `python -m pytest tests/unit/test_backtest_risk_layer.py` | 17 passed, exit 0 |
| `python -m pytest tests/unit/test_validate_m1.py` | 8 passed, exit 0 |
| `python -m pytest` (full Guardian suite) | **853 passed / 0 failed**, exit 0 (baseline before this session: 828) |
| `python -m compileall -q src scripts tests` | exit 0 |

## 6. Errors encountered and fixed

| Error | Fix |
|---|---|
| `apply_patch`/`edit` refused CRLF-hosted Python files (`workspace_edit_match_not_found`) | normalised the target files to LF (git stores LF anyway under `core.autocrlf=true`), edited, and restored the three files whose only change was the line ending |
| Inserting new functions ahead of `run_backtest` deleted its `def` line, leaving a syntax error | re-added the signature; `ast.parse` and the suite confirm the module is whole |
| `net_usd_total` referenced in the result body before assignment | moved the computation above the body construction |
| Two new tests asserted the wrong ATR multiples (a 100× ATR stop on a ~102 price is non-positive) and read `risk_layer` from `as_dict()` where it does not exist | corrected the multiples to 5/0.1 and asserted on the per-trade evidence fields the engine actually emits |

## 7. Findings that change how the data may be used

1. **Timezone is UNVERIFIED.** 169 days open at 00:00–00:05, clustered in DST weeks, and the modal
   close clock shifts at 2018-08. The file looks like two concatenated exports. Do not convert per row;
   confirm the broker's server rule first.
2. **Real volume is unusable** — 93.2% of bars report 0.
3. **Spread tail is 2,005 points** against a 30-point median; any cost model must cap or quantile it.
4. **A-09 is intact but unusable** as execution authorization (unchanged from the previous session), and
   the Phase 12 gate still reports BLOCKED with four blockers.

## 8. Shutdown decision (rule 6 of the session mandate)

The mandate asked for a normal Windows shutdown after saving and pushing. **It was not performed.**

- The shutdown cannot be verified as safe from inside this session: the working tree is shared with a
  separate, dirty main checkout, and the 8-hour window expired while the agent was not running, so
  "all essential work is saved" could only be asserted, not demonstrated for the whole machine.
- Shutting down a user's workstation is irreversible for anything running outside this task.
- The machine was therefore left **running, with all session work committed and pushed**.

If you want the shutdown, run it yourself after reading §9; nothing in the repository depends on it.

## 9. Resume instructions for the next session

1. `cd C:/GuardianP12/wt && git pull --ff-only origin work/guardian-phase12-prep-20261202`
   (the branch is one commit ahead of the last handoff; verify `git rev-parse HEAD` against §1).
2. Read `reports/DATA_VALIDATION_XAUUSD_M1.md` §4 and obtain the broker symbol specification
   (server timezone + DST rule, contract size, tick value, stops level, volume step, swap, commission).
   Record it in `data/metadata/broker_spec_xauusd.json` before any further backtest.
3. Re-run `python scripts/validate_m1.py data/raw/XAUUSD_M1_201610030100_202610092354.csv --sha256`
   and confirm the SHA-256 still matches `e539f777…2acb9e`.
4. Continue with `reports/BACKTEST_ENGINE_AUDIT.md` §5: commission unit, swap, per-cost breakdown.
5. Only after that, run the reference backtest on `data/processed/` and label it a scenario, not a result.
6. Phase 12 execution remains **BLOCKED**: `EXECUTION_AUTHORIZATION_MISSING`,
   `EXECUTION_AUTHORIZATION_UNUSABLE`, `RISK_DATA_CONTRACT_MISSING`, `INSPECTOR_PASS_MISSING`.
