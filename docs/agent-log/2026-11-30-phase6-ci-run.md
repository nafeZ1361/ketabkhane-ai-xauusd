# 2026-11-30 — Phase 6 Backtest CI dispatch and inspection

- ROLE: Developer/Coordinator · ACTOR: AutoClaw session (`desktop-2nlf7cp\icfixer.ir`); GitHub operations
  authenticated as `nafeZ1361`
- SCOPE: Allowed — trigger `Guardian Phase 6 Backtest CI`, observe the run, read logs and artifacts,
  verify the revision. Forbidden and honoured — any source/workflow/approval/secret modification, any
  merge, any draft-state change, MT5/broker/account/order access, LIVE/DEMO execution, destructive Git.
- BASE: branch `work/guardian-phase6-backtest-20261130` = `01da670dd72cbb07a2ddcaec73be64c464ae0318`
  (= `refs/pull/19/head`); PR #19 OPEN, Draft, unmerged
- CHANGED: none in the repository. Local evidence only under `docs/audit/2026-11-30-phase6-ci/`.
- RUNS:
  - dispatched run `46475268092` (job `142047621131`) → **failure** at `Checkout exact revision`
  - pre-existing `46474045653` (push) and `46474054406` (pull_request) → same failure at the same step
- ERROR: `A branch or tag with the name '\01da670dd72cbb07a2ddcaec73be64c464ae0318' could not be found`
- ROOT CAUSE: `.github/workflows/guardian-phase6-ci.yml` line 38 contains `ref: \${{ github.sha }}`.
  Bytes at the expression: `72 65 66 3a 20 5c 24` — the backslash is literal, so the substituted value is
  `\<sha>`, which is neither branch nor tag nor SHA. Same escaping on line 23 (concurrency group,
  cosmetic). Workflow blob at head: `a97a3e553d0c26b73895a22f04fa3fdc43a678b4`, 3,561 bytes.
- TESTS: none executed. Steps 3–8 skipped: no `pip check`, no focused `tests/unit/test_backtest.py`, no full
  suite, no `compileall`, no revision verification. Artifact count 0.
- VERDICT: **FAIL** — workflow defect, not a code or test failure. No tested commit exists for this run.
- EVIDENCE: `docs/audit/2026-11-30-phase6-ci/PHASE6_CI_RUN.md`;
  `evidence/run-46475268092.log`, `evidence/run-46475268092.json`,
  `evidence/artifacts-46475268092.json`, `evidence/guardian-phase6-ci.yml`
- REMAINING: the workflow must be corrected (`ref: ${{ github.sha }}` without the backslash) and re-run;
  only then can the focused/full/compileall/pip-check results be verified. PR #19 remains Draft and
  unmerged; no source file, approval or secret was touched.
