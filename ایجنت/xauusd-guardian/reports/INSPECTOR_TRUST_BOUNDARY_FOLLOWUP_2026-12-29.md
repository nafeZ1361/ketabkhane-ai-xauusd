# PR #41 Trusted Inspector — trust-boundary follow-up

- Date: 2026-12-29
- Repository: `nafeZ1361/ketabkhane-ai-xauusd`
- PR: [#41](https://github.com/nafeZ1361/ketabkhane-ai-xauusd/pull/41)
- PR head: `34c87fc49bd56063f47c22e4af555cade6a848fd`
- PR base: `main` at `c667cdb5ed3ad2707a6205bb2c672c93f409c00e`
- Guardian delivery branch: `delivery/guardian-audit-20261229`
- Disposition: **BLOCKED / NOT AN INDEPENDENT INSPECTOR PASS**

## Verified observations

1. PR #41 is an open draft based on `main`, not on the full Guardian delivery branch.
2. The two observed PR checks are the repository-root A2.5 test matrix, not the custom F5 Inspector workflow:
   - Python 3.12: 118 passed, 2 failed.
   - Python 3.10: 118 passed, 2 failed.
   - Both failures are `tests/test_a4_pipeline.py` and both fail because `data/sample_300k.tsv` is absent from the clean checkout. This is a root A2.5 fixture/data issue, not evidence that the F5 Inspector passed or failed.
3. The custom workflow `.github/workflows/guardian-f5-trusted-inspector.yml` is `workflow_dispatch` only. No run/artifact for the exact Guardian delivery SHA was found.
4. The workflow checks out a trusted directory and a candidate directory separately, but that is only filesystem layout separation. It does not create an OS security boundary.
5. `.github/guardian-inspector/f5_trusted_inspector.py` loads candidate `kill_switch.py` with `importlib.util.spec_from_file_location(...).exec_module(...)` in the same Python process as the trusted inspector. Candidate code therefore executes with the inspector process's interpreter, user token, environment, imported modules, and filesystem permissions. It can tamper with shared process globals/modules or write to any path allowed to the runner identity, including trusted code/evidence locations.
6. No restricted token, separate unprivileged user, read-only ACL boundary, disposable VM/container, or equivalent candidate execution isolation is established in the inspected workflow.

## Required remediation before an Inspector PASS

- Keep the trusted controller and evidence writer outside the candidate-controlled checkout.
- Never import or execute candidate modules in the trusted controller process.
- Run candidate behavior probes in a separate child process under a distinct restricted identity or disposable isolated environment.
- Make the candidate source and trusted harness read-only to the child; grant write access only to a dedicated scratch/state directory.
- Keep secrets and repository write credentials out of the candidate environment; block network access for the candidate process.
- Apply process time, memory and child-process limits; terminate the process tree on timeout or protocol failure.
- Have the trusted parent independently validate the child identity, target commit/tree, output schema, state files, hashes and expected deny behavior. The parent alone writes the final attestation artifact.
- Add adversarial tests for monkeypatching `os`, `pathlib`, `sys`, `importlib` and builtins; path traversal/symlink writes; forged output; source mutation; process timeout/crash; and kill-switch marker/state tampering.
- Run the workflow against the exact immutable Guardian delivery commit and retain the artifact. No PASS may be inferred from ordinary pytest checks.

## Scope and approval boundary

The inspected PR41 files are at repository root:
- `.github/guardian-inspector/f5_trusted_inspector.py`
- `.github/workflows/guardian-f5-trusted-inspector.yml`

Guardian's nested `AGENTS.md` limits implementation edits to `ایجنت/xauusd-guardian/` unless a specific owner-approved task explicitly requires changes outside it. No root-level `.github` files were changed, PR #41 was not merged, and no Inspector run was fabricated.

**Next authorization required:** explicit owner approval to modify only the two PR41 root-level files above (and any narrowly necessary workflow test), while preserving `main` and keeping the Inspector fail-closed until an isolated exact-SHA run passes.

## Safety qualification

This report does not grant Phase 12, F5, DEMO or LIVE acceptance. `EXECUTION_AUTHORITY = NONE`. No MT5 connection, account read, order operation, DEMO or LIVE execution was performed.
