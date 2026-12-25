# 2026-11-30 — Phase 6 CI inspection at 561a55d (PASS)

- ROLE: Developer/Coordinator · ACTOR: AutoClaw session (`desktop-2nlf7cp\icfixer.ir`); GitHub operations
  authenticated as `nafeZ1361`
- SCOPE: Allowed — inspect Actions runs, read logs and artifacts, verify the tested revision.
  Forbidden and honoured — source/workflow/approval/secret edits, merge, Draft-state change,
  MT5/broker/account/order access, LIVE/DEMO execution, destructive Git.
- BASE: branch `work/guardian-phase6-backtest-20261130` = `561a55d0d4d776c4f5d87b29696c5987cfc1aed0`
  (= `refs/pull/19/head`); PR #19 OPEN, Draft, unmerged
- CHANGED: none in the repository. Local evidence only under
  `docs/audit/2026-11-30-phase6-ci/`.
- RUNS: two runs already existed for this exact SHA, both success —
  `46477035952` (push, inspected, job `142053859367`) and `46477053562` (pull_request).
  No `workflow_dispatch` issued: the instruction makes dispatch conditional on no run existing.
- TESTS (run `46477035952`, all nine steps success):
  - `pip check` → `No broken requirements found.`
  - focused `tests/unit/test_backtest.py` → exit **0**, **15** tests, 0 failures / 0 errors / 0 skipped
  - full Guardian suite → exit **0**, **564** tests, 0 failures / 0 errors / 0 skipped
  - `compileall -q src scripts tests` → exit **0**
  - `Verify exact tested revision` → `Phase 6 CI tested exact commit 561a55d0d4d776c4f5d87b29696c5987cfc1aed0`
  - checkout → `HEAD is now at 561a55d Fix Phase 6 CI GitHub expression escaping`
- ARTIFACT: `guardian-phase6-ci-evidence`, id `15405927192`, 10,695 bytes, not expired; contains
  `phase6-exits.txt` (`focused_exit=0`, `full_exit=0`, `compileall_exit=0`, `tested_commit=561a55d…`),
  the two JUnit files and the two progress logs.
- VERDICT: **PASS** on the exact expected SHA. The prior head `01da670` failed because of a literal
  backslash in `ref: \${{ github.sha }}`; at `561a55d` the line is `ref: ${{ github.sha }}` (no `5c` byte
  before `$`), blob `1948a4c6db2dd02fb238a955a0db165c6b281815`.
- EVIDENCE: `docs/audit/2026-11-30-phase6-ci/PHASE6_CI_PASS_561A55D.md`;
  `evidence/run-46477035952/` (log, run JSON, artifacts JSON, exits, JUnit, logs, workflow bytes)
- REMAINING: PR #19 stays Draft and unmerged; no source file, approval or secret was touched. A
  `workflow_dispatch` run may be issued later if that specific event path needs its own evidence — the
  current PASS rests on the push and pull_request runs of the same commit.
