# F4 — Independent GitHub Inspector result

**Record id:** `F4-CI-INSPECTION-46058148029`
**Date:** 2026-11-27 (UTC), Asia/Tehran same day
**Repository:** `nafeZ1361/ketabkhane-ai-xauusd`
**Workflow:** `Guardian F4 Independent Inspector`
**Run:** [46058148029](https://github.com/nafeZ1361/ketabkhane-ai-xauusd/actions/runs/46058148029)
**Target commit:** `4e43e360351b5886720825234941cb454d6374ff`
**Harness commit:** `ce48e5994970d133f38633b171ce1b2037445a57`
**Verdict:** **PASS**

---

## 1. Run result

| Item | Value |
|---|---|
| Run conclusion | **success** |
| `Freeze exact F4 source` (job `140705579991`) | success |
| `Independent F4 inspection` (job `140705685452`) | success |
| Frozen source archive SHA-256 | `a165d43985712b360f9a975434d6c492f65a6814fdcd70511545ec74b2aa180c` |
| `run-summary.json` verdict | `PASS` |
| Inspector identity | `GuardianF4Inspector` (created per run, removed in `always()` step) |

The Inspector ran under its own local account, not the runner identity: `identity-probe.log`
records `GuardianF4Inspector` and the workflow asserts `INSPECTOR_SID -ne INSPECTOR_RUNNER_SID`
(`-1003` vs `-500` in the failure runs, same separation on the passing run). The harness was
checked out from `ce48e59` on `work/guardian-f4-inspector-python-acl-20261127`, never from the
inspected branch.

## 2. Checks in the passing run

| Check | Evidence | Result |
|---|---|---|
| Focused F4 | `focused-pytest.log`, exit-code `0` | **12 tests**, exit 0 |
| Full regression | `full-pytest.log`, exit-code `0` | **518 tests**, exit 0 |
| Compile | `compileall.log`, exit-code `0` | exit 0 |
| Black-box probes | `f4-inspector-result.json` | 6 tests, 0 failures, 0 errors |
| Mutation control | same | `PASS`, `mutant_detected = true` |
| Static boundary | same | 0 findings |
| Frozen manifest | same | 266 files, stable before/after |
| Archive stability | same | unchanged before/after |

## 3. Commits published

F4 branch `work/guardian-phase5-f4-worker-20261127`, from `0f6bf6a`:

| Commit | Purpose |
|---|---|
| `c3a796c` | worker launch: kernel HANDLE stdin, anchored module root, launched-or-direct-child pid binding |
| `7a6fa0c` | mutation control imports the mutant instead of cached modules |
| `9353f09` | pin the harness at `402329d` |
| `ce9a1f7` | venv library read grant |
| `1e6f308` | diagnostics for the exact pytest file |
| `b1a512e` | plain `(RX)` file ACE on the venv tree |
| `d7b5bc7` | plain file ACEs on harness, frozen snapshot and work copy |
| `4e43e36` | pin `ce48e59` and record that commit in the run summary |

Harness branch `work/guardian-f4-inspector-python-acl-20261127`:

| Commit | Purpose |
|---|---|
| `402329d` | cherry-pick of `7a6fa0c` (mutation control) |
| `ce48e59` | keep `SystemRoot`/`COMPUTERNAME`/`SystemDrive` when building the child environment |

## 4. Defects the CI runs exposed and fixed

| # | Symptom | Root cause | Fix |
|---|---|---|---|
| 1 | Harness always `BLOCK` | mutant compared against cached pristine modules | `load_modules()` purges `guardian.*` and the stale `sys.path` entry |
| 2 | `PermissionError` on `pytest\__init__.py` | `(OI)(CI)` ACE on a file is inherit-only and grants nothing; file had a protected DACL with only SYSTEM + Administrators | plain `(RX)` pass with `/T` |
| 3 | `PermissionError` on `pyproject.toml` | same inherit-only defect on the frozen snapshot and work copy | plain `(RX)`/`(M)` passes on all three trees |
| 4 | `OSError [WinError 10106]` on `socket.socketpair()` | wrapper cleared the process environment and only then read `$env:SystemRoot`, so the child started without it and Winsock could not initialize | capture `SystemRoot`, `COMPUTERNAME`, `SystemDrive` before clearing |

Every failure above was diagnosed from the uploaded artifacts and the job log, not assumed.

## 5. Governance status

The gate now has an **independent PASS at `4e43e36`**. F4 has **not** been recorded as accepted in
`PROJECT_STATE.md` or `DECISIONS_LOG.md`, deliberately:

- those records live on the branch under inspection, and writing them moves `HEAD` past the
  inspected commit — the PASS would no longer describe the branch tip;
- the project's rule is that a gate is accepted on an exact, inspected snapshot.

Two clean ways forward, both needing an owner decision:

1. Accept a docs-only commit that post-dates the inspected commit, recording F4 = 15/15 and
   Phase 5 = 49/100, and cite `4e43e36` as the inspected source commit; or
2. Make the docs-only commit and run the Inspector again so the acceptance names the new tip.

No F5 work, no merge, no PR #8 change was performed.

## 6. Evidence

`docs/audit/2026-11-27-f4-verification/evidence/ci-run-46058148029/` — digests in
`docs/audit/2026-11-27-f4-verification/EVIDENCE.sha256`.

| File | Content |
|---|---|
| `run-summary.json` | target, archive digest, harness commit, verdict |
| `f4-inspector-result.json` | full harness payload: black-box, mutation, static, manifest |
| `focused-pytest.log`, `full-pytest.log` | progress output (12 / 518 dots) |
| `*.exit-code.txt` | exit codes 0 for focused, full, compile |
| `identity-probe.log` | `GuardianF4Inspector` identity and group listing |
| `restricted-python-launch-diagnostics.txt` | ACLs of the interpreter, venv, work and evidence trees |
