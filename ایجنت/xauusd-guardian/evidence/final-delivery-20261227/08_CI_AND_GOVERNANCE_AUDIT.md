# 08 — CI and Governance Audit

- Implementation commit described: `3058c17fcab7adfb993c960a6db608d70ee86772`
- PR: https://github.com/nafeZ1361/ketabkhane-ai-xauusd/pull/46 (draft; no merge/self-approval)
- Verdict: `BLOCKED`

## Workflow review

`.github/workflows/ci.yml` triggers on main pushes, pull requests, and manual dispatch; its test matrix is Ubuntu Python 3.10/3.12 (not Windows). `.github/workflows/gov-drift.yml` checks documentation drift on relevant paths and on a daily schedule. Both invoke the read-only `scripts/check_integrity.py` gate. Neither workflow commits, pushes, merges, or rewrites history.

The CI evidence JSON now records `skipped` and returns `PASS` only for a non-empty run with passed tests and zero failures, errors, or skips. The local four-case parser regression is in `verification/ci_evidence_regression.log`.

## Observed runs

| Implementation SHA | Run | Workflow | Observed result |
|---|---:|---|---|
| `f47db536d45384c937cc3085e8f6117a10a25bdf` | 52137089484 | CI — Test & Evidence Gate | Completed `FAILURE`; Python 3.10/3.12 test, quality, and encoding steps passed; integrity step failed. |
| `f47db536d45384c937cc3085e8f6117a10a25bdf` | 52137089511 | Governance — Drift Sentinel | Completed `FAILURE`; document comparison and encoding passed; integrity step failed. |
| `3058c17fcab7adfb993c960a6db608d70ee86772` | 52137652844 | CI — Test & Evidence Gate | Completed `FAILURE`; both Ubuntu Python jobs passed test, quality, and encoding steps; integrity step failed. Evidence emission/upload steps also ran. |
| `3058c17fcab7adfb993c960a6db608d70ee86772` | 52137652860 | Governance — Drift Sentinel | Completed `FAILURE`; document comparison and encoding passed; integrity step failed. |

PR #44 was inspected read-only. Its checks belong to a different head and are not evidence for this branch. Exact run/job/step metadata is preserved in `verification/ci_results.json`.

Full `gh run view --log` and artifact download attempts failed with sandbox network `EOF` errors. No log excerpts or CI test counts were inferred; the table uses only successfully retrieved job-step conclusions. Local command logs remain the source for the exact 155-test/86.55% result.

## Integrity blocker

`python scripts/check_integrity.py` exits 1 and reports:

- `validation/gates.sha256`: recorded `26413711fe144ca3d93a7a1fe58153d8d99a331b5135c253b009ca05ca59a264`; actual `config/gates.yaml` `4d268cf57f24f3cf615407ca226a5637c563fe98d978889a2a58849f06e28761`.
- `validation/prereg/gap_sensitivity.sha256`: recorded `0bfb71eb2c7d1f40831f07189f6c48f4523ff54d2cbf3c429353a41525f00f77`; actual preregistration Markdown `68b25651bf5786dd904c069f94e397ff60eb506049147d7dc5b45a5e543543bd`.
- `docs/evidence/a4_ledger.jsonl`: PASS, 30 records.

These are pre-existing mismatches. They require an explicit owner DEC and controlled re-pin; no threshold, preregistration content, historical ledger, or pin was changed to obtain green CI. `hash_gates.py` requires `--write` plus an exact existing DEC heading and defaults to read-only mismatch checking.

## Required next action

Owner decision on canonical gates/preregistration pins, then rerun both workflows on the exact final evidence SHA and record run IDs/conclusions outside the self-hashed package. Until then `CI_STATUS=BLOCKED`, not PASS. The final evidence commit has not yet been created at the time of this report.
