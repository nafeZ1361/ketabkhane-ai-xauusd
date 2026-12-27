# Verification results — PR #44

Audited code SHA: b52126ab81247a24fbb0ac7c26a0ca36d716bdf4 (branch arena/32cb9841-ketabkhane-ai-xauusd, fast-forward from 072a475).
Working tree at run time: clean at b52126a (verified with `git status --short`, empty after commit).
Environment: Python 3.11 venv at /tmp/venv (pytest 8.3.4), PYTHONPATH=src, outside the repository.

## 1. Local runs on b52126a

| Check | Command | Exit | Result |
|---|---|---|---|
| Full suite | `python -m pytest -p no:cacheprovider -q` | 0 | 165 passed |
| Collection count | `python -m pytest --co -q` | 0 | 165 |
| Quality gate | `python scripts/quality.py` | 0 | total coverage 84.79% (threshold 80%); tests 165, failures 0, errors 0; QUALITY_GATE: PASS |
| Hash pins | `python scripts/check_hash_pins.py` | 0 | PASS against registered known state; 3 BLOCKED; 2 pins do NOT match canonical (F-01, F-02) |
| Hash pins, negative (1 byte appended to config/gates.yaml) | same, on git-archive copy | 1 | FAIL: canonical changed since registration |
| Hash pins, negative (sidecar set to zeros) | same, on git-archive copy | 1 | FAIL: pin changed since registration |
| Error ledger | `python scripts/check_error_ledger.py` | 0 | PASS (17 records, 10 fixed, 7 open) |
| Hash gates, default | `python scripts/hash_gates.py` | 0 | config_hash 4d268cf5… canonical config/gates.yaml; nothing written |
| Hash gates, write without decision | `python scripts/hash_gates.py --write` | 1 | REFUSED |
| Compile | `python -m compileall -q src scripts tests` | 0 | — |
| Encoding | `python scripts/check_encoding.py` | 0 | — |
| Repo hygiene | `python scripts/check_repo_hygiene.py` | 0 | — |
| Legacy transfer | `python scripts/verify_transfer.py` | 0 | — |
| Batch/stream parity | `python scripts/check_parity.py --csv tests/fixtures/synthetic_500.csv` | 0 | — |
| Provenance | `python scripts/hash_provenance.py --json` | 0 | HASH_PROVENANCE.json written |

Note on the quality run: scripts/quality.py rewrites tracked docs/evidence/coverage.md. It was restored with `git checkout --` after each run, so the audited tree is clean.

## 2. Hosted CI on b52126a

| Run | Workflow | Job | Result |
|---|---|---|---|
| 51825042341 | CI — Test & Evidence Gate | test (3.12) | success (includes Hash pins, Error ledger steps) |
| 51825042341 | CI — Test & Evidence Gate | test (3.10) | success |
| 51825042341 | CI — Test & Evidence Gate | drift-check | success |
| 51825042331 | Governance — Drift Sentinel | drift-check | success (includes hash-pin and ledger steps) |

Earlier CI on 072a475 (runs 51821953038, 51821953027) and aedc2e7 (51821037505, 51821037502): success. Not relevant to b52126a.

## 3. What these checks prove, and what they do not

- They prove the registered known state is internally consistent and that CI and the local tool detect a changed canonical file, a changed pin and a missing file.
- They do NOT prove the two registered pins are correct. Both are recorded as wrong (F-01, F-02). The green status is a known-state check, not endorsement.
- They do NOT re-run the A3 grid: its data file is absent (F-07).
- The 14 unit tests in tests/test_hash_pins.py are run by pytest in CI. The negative case was also demonstrated with the CLI above.
- A mutation check was done on a copy: removing the canonical-change comparison in scripts/check_hash_pins.py made two dependent tests fail (test_canonical_edit_is_detected, test_crlf_rewrite_of_prereg_is_detected). The copy was deleted afterwards.
