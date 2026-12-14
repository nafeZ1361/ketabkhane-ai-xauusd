# research/ — pandas/numpy/scikit-learn research harness (NOT part of the library)

`research/` holds the research-only, dependency-heavy harness that was previously
buried inside the nested Guardian project (where AGENTS rule 7 bans pandas /
numpy / scipy / matplotlib without written approval, and where it had to be
excluded from collection via `collect_ignore` — D-019).

It was relocated here by **DEC-2026-038** (research project) so that:

- the library (`src/xauusd_research/`) stays **stdlib-only** (`pyproject` dependencies = `[]`);
- the Guardian tree contains only Guardian code and its own pinned environment;
- the research harness has its own hash-pinned environment (`requirements.lock`).

## Contents

| Path | Role |
|---|---|
| `scripts/research_edge.py` | Single-holdout edge test on MT5 M1 TSV (70/30 chronological split; features at bar t use only bars ≤ t; net forward return after spread cost). `--csv <MT5 M1 TSV> [--bars 600000] [--horizon 15]` |
| `tests/test_stageB_leakage.py` | D1 (purge) and D2 (timestamp-horizon) negative tests |
| `tests/test_research_features.py` | No-look-ahead property test for the feature builder |
| `requirements.lock` | Hash-pinned research environment: numpy 2.4.6, scipy 1.17.1, scikit-learn 1.9.1, pandas 3.1.2 (+ transitive) and pytest 9.2.0. Verified with `pip install --require-hashes --no-deps` on Python 3.11 / linux x86_64. |

## Run

```bash
python3.11 -m venv .venv-research
.venv-research/bin/pip install --require-hashes --no-deps -r research/requirements.lock
cd research && ../.venv-research/bin/python -m pytest tests -q          # 6 passed
../.venv-research/bin/python scripts/research_edge.py --csv <M1.tsv>    # needs real data
```

## Boundaries

- **Not** imported by `src/xauusd_research/`, `validation/`, the root test suite or CI's
  required jobs. The optional `research-ci` job in `guardian-ci.yml` runs these 6 tests
  on Linux (`workflow_dispatch` / changes under `research/**` only) — it is informational,
  not a merge gate.
- No market data is committed; the harness needs the real MT5 export (`data/`, gitignored).
- Dependency changes require a new DEC and a re-pinned `requirements.lock`
  (charter section 17: licence, last release, numerical cross-check, exit plan).
