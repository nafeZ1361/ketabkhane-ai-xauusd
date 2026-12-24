# XAUUSD Guardian — Master Remaining Work Execution Plan

**Document date:** 2026-12-24  
**Evidence cutoff:** GitHub state inspected on 2026-12-24; detailed test/evidence snapshots mostly dated 2026-12-13 to 2026-12-18.  
**Repository:** `nafeZ1361/ketabkhane-ai-xauusd`  
**Primary project path:** `ایجنت/xauusd-guardian/`  
**Plan status:** `IN_PROGRESS / EVIDENCE_RECONCILIATION_REQUIRED`

> This is an execution plan, not an acceptance certificate. `PASS` below means only that a specific recorded check passed on its exact SHA. It does not imply independent acceptance, scientific validity, profitability, or permission to execute trades.

## 0. Non-negotiable safety and evidence rules

- `EXECUTION_AUTHORITY = NONE`
- `DEMO_EXECUTION_AUTHORITY = NONE`
- `REAL_EXECUTION_AUTHORITY = NONE`
- `REFERENCE_BACKTEST = BLOCKED`
- No broker or MT5 terminal connection, no account reads, no order construction/submission, and no trading activity.
- No merge, main-branch edits, force-push, history rewrite, destructive Git commands, evidence deletion, or dependency installation without separate explicit authorization.
- Preserve all staged, unstaged, and untracked work. Before any future edit, record `git status --short --branch`, current branch/HEAD, and target-file existence/content.
- Never overwrite an existing deliverable or create a duplicate/numbered variant. Update the canonical file only after checking its history and current content.
- Keep implementation, local tests, CI, independent inspection, acceptance, and execution authorization as separate states.
- Unknown evidence must remain `NOT_VERIFIED` or `UNKNOWN`; do not infer a cause from a failed check when logs are unavailable.
- Keep `docs/agent-log/` and `ایجنت/agent-log/` byte-identical; verify SHA-256 after any authorized log update.

## 1. Repository state registration and reconciliation

**Priority:** P0  
**Status:** `BLOCKED / NOT_VERIFIED` for a complete local-worktree baseline.

### Known evidence
- Current default branch observed: `main`.
- Current `main` HEAD observed: `c667cdb5ed3ad2707a6205bb2c672c93f409c00e`.
- Its tree SHA: `1d5a7df7399b47e27211657ce2c85fc53534d13e`.
- At this SHA, `ایجنت/xauusd-guardian/` contains only `PHASE6_PLAN.md`; the complete Guardian tree is proposed by PR #38, not present in this `main` snapshot.
- PR #38 head: `6cb17dd9e74a1773d724de09accfbca52be2ec19`.
- Local Git staged/unstaged/untracked state cannot be read through the remote GitHub API. Therefore it is **not verified** and must not be assumed clean.

### Required work
- [ ] On the actual working machine, capture branch, HEAD, upstream, `git status --short --branch`, staged diff, unstaged diff, and untracked-file inventory without modifying anything.
- [ ] Record all active worktrees and branches; identify the authoritative Guardian source and backup location.
- [ ] Reconcile `main`, PR #38, PR #40, PR #41, remediation branches, worktrees, and existing project ledgers.
- [ ] Identify duplicate/stale documents and conflicting status claims without deleting or rewriting them.
- [ ] Record the exact baseline in the existing ecosystem baseline location; do not create a second baseline if one already exists.

**Exit gate:** one reviewed source-of-truth inventory with exact branch/commit/tree identifiers and explicit unknowns.

## 2. Kill Switch and PR #40

**Priority:** P0 / safety-critical  
**PR:** [#40](https://github.com/nafeZ1361/ketabkhane-ai-xauusd/pull/40)  
**Observed head:** `19a19fde3615b3be49de20bfcbc09e05b2787ecb`  
**Base:** `c43d2c74cb630fdbc9c96112959f0fcde7d629b5`  
**PR state:** Open, draft, not merged.

### Recorded CI evidence
- Workflow run `50021280180` (`Guardian Phase 11 Readiness Evidence`) on exact head `19a19fde...`: **success**, 2026-12-17.
- Included checks reported successful: `readiness-fixtures`, `test (3.12)`, `test (3.10)`, and two additional `test` jobs.
- This is CI evidence only. It is not Windows/Python 3.11.8 acceptance or trusted independent inspection.
- PR description says Windows Guardian full-suite/readiness checks were running and the Windows result was pending at the time of that description. Current completion evidence for the Windows/Python 3.11.8 gate is `NOT_VERIFIED`.

### Known unresolved safety finding
- F5-002 was reported against PR #40: after recovery to CLEAR and removal of the marker, a fresh `KillSwitchStore.read()` could reach a `FileNotFoundError` branch and read canonical CLEAR directly. The reported consequence was that a fresh store could report inactive/CLEAR.
- The finding was recorded in the PR discussion: [PR #40 finding](https://github.com/nafeZ1361/ketabkhane-ai-xauusd/pull/40#issuecomment-7811067662).
- The latest PR description describes a persistent marker protocol, but the finding's closure has not been independently demonstrated in the evidence available here. Treat it as `OPEN / NOT_VERIFIED`, not fixed.

### Required work
- [ ] Reproduce F5-002 on the exact current head and add a regression test for a fresh store after recovery/marker absence.
- [ ] Verify missing, corrupt, unreadable, stale-generation, mismatched, and partially written state all fail closed.
- [ ] Verify ACTIVE is durably established before activation reports success.
- [ ] Verify recovery ordering and generation matching under storage failures.
- [ ] Run multiprocess/concurrency and crash-recovery tests on supported Windows and POSIX platforms.
- [ ] Inspect filesystem durability limitations; do not claim universal power-loss guarantees.
- [ ] Obtain trusted independent inspection on a frozen exact SHA.

**Exit gate:** all safety regressions reproduced and fixed, exact-head CI green including Windows/Python 3.11.8, independent Inspector PASS, and explicit human acceptance. No DEMO/REAL authority is implied.

## 3. Inspector and PR #41

**Priority:** P0 / trust boundary  
**PR:** [#41](https://github.com/nafeZ1361/ketabkhane-ai-xauusd/pull/41)  
**Head:** `34c87fc49bd56063f47c22e4af555cade6a848fd`  
**Base:** `c667cdb5ed3ad2707a6205bb2c672c93f409c00e`  
**PR state:** Open, draft, not merged; mergeable state reported as blocked.

### Recorded CI evidence
- Workflow run `50008389815` on exact head `34c87fc...`: **failure**.
- `test (3.12)`: failure.
- `test (3.10)`: failure.
- The specific failure causes are **UNKNOWN / NOT_VERIFIED** here because the corresponding job logs were not retrieved.

### Known design limitations from PR description
- Candidate Python source is imported/executed in the same ephemeral runner job as the probe.
- No OS sandbox or separate restricted identity protects the harness/evidence.
- Uploaded JSON is not cryptographically attested.
- The workflow has not been demonstrated against the current F5 candidate.
- Therefore this PR is not yet a fully isolated independent Inspector and cannot establish independent acceptance.

### Required work
- [ ] Retrieve and preserve exact failed job logs; identify causes before proposing fixes.
- [ ] Separate trusted harness and evidence from candidate-controlled files/processes.
- [ ] Establish a real isolation boundary (restricted identity/sandbox or separate trusted execution environment).
- [ ] Ensure candidate code cannot modify the probe, workflow, trusted output, or attestation material.
- [ ] Add verifiable provenance/signature or another independently verifiable evidence channel.
- [ ] Run against the exact PR #40 candidate SHA and bind results to candidate commit/tree hashes.
- [ ] Add adversarial tests proving candidate tampering cannot forge PASS.

**Exit gate:** Inspector's trust boundary is independently demonstrated, exact-head CI passes, and evidence provenance is verifiable.

## 4. PR #38 review findings

**Priority:** P0/P1  
**PR:** [#38](https://github.com/nafeZ1361/ketabkhane-ai-xauusd/pull/38)  
**Head:** `6cb17dd9e74a1773d724de09accfbca52be2ec19`  
**Base:** `c667cdb5ed3ad2707a6205bb2c672c93f409c00e`  
**PR state:** Open, not merged.

### Review state
- Last detailed review reconciliation recorded **9 active, non-outdated, unresolved review threads**.
- The current fetched review response exposes unresolved P2 findings including:
  - persisted signals not reconciled when revised bars remove a crossover;
  - duplicate bars can cause SQLite integrity failure and leave a feed run in `RUNNING`;
  - fingerprints/revisions omit persisted fields such as `spread_points` and `real_volume`;
  - workflow path filter omits `guardian-ci.yml`;
  - StrategySpec identity can disagree with hard-coded evaluator parameters;
  - rejected ticks can be silently dropped while the run is recorded `OK`;
  - non-finite symbol metadata may pass verification;
  - capped lot size may violate configured lot-step rules.
- The ninth active thread is recorded in the prior review-resolution matrix. Reconcile its exact current text/status from GitHub before closure.
- Prior audit recorded all 9 as `BLOCKED_WITH_REASON` because the active checkout lacked the Guardian source. This does not mean the findings were fixed.

### CI and test evidence
- Governance Drift Sentinel run `49143719647` on exact PR #38 head `6cb17dd...`: **success**.
- Commit status API for `6cb17dd...`: `pending`, with zero status entries. This does not establish that all required checks passed.
- PR body reports local results of 150 root tests and 379 nested tests, plus quality/encoding/compile checks. These are PR-author-reported local results, not independently verified CI results.
- PR body also documents a real-data blocker: `sample_300k.tsv` / `XAUUSD_M1_*.csv` absent from the workspace; `ISSUE-2026-0017` remains BLOCKED. Synthetic fixtures may validate plumbing but must not be presented as real-market-data evidence.

### Required work
- [ ] Reconcile all 9 threads against the current diff and exact line locations.
- [ ] Fix or formally reject each finding with technical evidence; do not close threads merely because the source checkout was previously unavailable.
- [ ] Update `PR38_REVIEW_RESOLUTION_MATRIX.md` with disposition, commit SHA, tests, and evidence links for every thread.
- [ ] Re-run root and nested suites on exact candidate SHA and preserve full logs.
- [ ] Resolve the missing real dataset blocker without fabricating or relabeling synthetic data.
- [ ] Verify all required checks, including Windows, and confirm the commit status is no longer pending.

**Exit gate:** all active review threads resolved with evidence and exact-head CI complete.

## 5. CI, Windows, and reproducible test environment

**Priority:** P1  
**Status:** `PARTIALLY_VERIFIED`.

### Evidence and discrepancies
- PR #38 body reports local `150 passed` root tests and `379 passed` nested tests. Exact local logs are not independently available in this evidence snapshot.
- Earlier audit snapshots reported `120 discovered: 118 success + 2 errors` because `data/sample_300k.tsv` was missing. A later report claimed 120 successful without rerunning the same suite. This historical discrepancy must be reconciled, not silently overwritten.
- PR #40 exact-head CI run `50021280180` passed its listed jobs, but does not prove Windows/Python 3.11.8 acceptance.
- PR #41 exact-head CI run `50008389815` failed on Python 3.10 and 3.12; failure causes remain unknown until logs are read.
- A historical Governance Drift Sentinel run `50049423597` was reported failed; cause/log was unavailable in the prior report and remains `NOT_VERIFIED` unless recovered.

### Required work
- [ ] Pin the required supported runtime to Python 3.11.8 (`>=3.11,<3.12`) where project policy requires it.
- [ ] Run root and nested suites on a clean, exact candidate checkout without changing user worktrees.
- [ ] Run Windows-specific tests and verify platform-specific file-locking behavior.
- [ ] Reconcile test counts, test discovery paths, skipped tests, and fixtures.
- [ ] Capture command, environment, commit SHA, exit code, duration, and full logs for every run.
- [ ] Separate local test results from GitHub Actions results and from independent acceptance.

**Exit gate:** exact-SHA CI matrix green, Windows evidence complete, historical count discrepancies resolved.

## 6. Architecture, duplicate logic, and governance controls

**Priority:** P1  
**Status:** `PARTIALLY_IMPLEMENTED / SOURCE_RECONCILIATION_REQUIRED`.

### Known evidence
- Prior ecosystem audit recorded 22 unique requirements/tasks with total weight 76 and 7 critical tasks with weight 35.
- All 22 acceptance statuses were recorded `BLOCKED`; weighted completion was correctly marked `NOT_AUDITED`, not 0%.
- Control documentation/JSON validator and 3 control tests were reported passing in the prior snapshot. These validate the control artifacts, not the complete Guardian implementation.
- Current `main` does not contain the full Guardian source tree at observed SHA `c667cdb...`.

### Required work
- [ ] Reconcile requirements, task ledger, dependency graph, status file, acceptance matrix, and evidence index against actual source branches.
- [ ] Identify duplicate modules, duplicated rules, stale adapters, and conflicting contracts.
- [ ] Verify single sources of truth for configuration, risk rules, StrategySpec, market data, and event/approval ledgers.
- [ ] Review migrations and reversible migration coverage.
- [ ] Verify append-only evidence and hash-chain invariants.
- [ ] Verify secret/log redaction and least-privilege workflow permissions.
- [ ] Preserve the canonical locations and update existing files rather than creating parallel status documents.

**Exit gate:** architecture map, dependency graph, ledger, and evidence index agree with the accepted source tree.

## 7. Market data, broker specifications, and timezone/DST

**Priority:** P1 / research blocker  
**Status:** `BLOCKED`.

### Known evidence
- `timezone.state = UNVERIFIED`.
- Prior analysis rejected a simple EU-DST model (reported fit around 79.5%); a possible time offset remained unresolved.
- Previously referenced corrected database: `data/research/xauusd_research_utc_corrected.sqlite3`; historical row counts and hashes are not revalidated in this task.
- Real source-data provenance/licensing and broker server timezone/DST are not established by the evidence currently available.
- `REFERENCE_BACKTEST = BLOCKED`.

### Required work
- [ ] Establish source provenance, timestamp semantics, and licensing for every dataset.
- [ ] Determine broker server UTC offset and DST rules from authoritative evidence, not from one tick timestamp or assumed regional rules.
- [ ] Implement/verify broker-offset and broker-vs-Windows-offset calculations as pure, testable services; do not connect to a broker or terminal for this task.
- [ ] Validate historical M1/M5 alignment, missing/duplicate/out-of-order bars, weekend/session boundaries, and conversion around DST transitions.
- [ ] Record XAUUSD contract size, tick size/value, digits, volume constraints, sessions, swap, commission, and spread only from attributable source evidence.
- [ ] Keep unknown broker fields `UNVERIFIED`; do not infer missing values.
- [ ] Re-run reference data checks only after provenance and timezone assumptions are frozen.

**Exit gate:** source and timezone provenance independently verified; costs/specification evidence complete. Only then reconsider reference backtest status.

## 8. ML Education

**Priority:** P2  
**Status:** `BLOCKED / PARTIALLY IMPLEMENTED`.

### Known evidence
- ML-007/009/010/011 were previously reported with focused tests passing; revalidate exact source SHA and evidence before acceptance.
- ML-012 remained incomplete in the last detailed report: runner configuration-key error, string/numeric comparison issue, and missing final JSON/manifest.
- A4's real data fixture `sample_300k.tsv` was reported absent from the repository/workspace. Synthetic data is acceptable for deterministic plumbing tests only, not for claiming real-data validation.
- Do not redo ML-001/002/003/006 without a demonstrated defect or missing acceptance artifact.

### Required work
- [ ] Locate the existing ML worktree/branch and record exact HEAD before changes.
- [ ] Reconcile ML task ledger and avoid repeating accepted work.
- [ ] Fix ML-012 runner configuration and type-comparison defects.
- [ ] Produce the missing final JSON, manifest, and reproducible evidence.
- [ ] Resolve the real-data dependency through an authorized, provenance-preserving path; otherwise retain `BLOCKED`.
- [ ] Verify outputs are consumed by Guardian only through validated, versioned interfaces.

**Exit gate:** ML-012 artifacts and tests complete; real-data claims backed by the real dataset and its hash.

## 9. Brain2

**Priority:** P2  
**Status:** `NOT_VERIFIED / SOURCE_RECONCILIATION_REQUIRED`.

### Required work
- [ ] Locate and inventory existing Brain2 code, branches, and worktrees before designing new modules.
- [ ] Record implementation status for memory, retrieval/similarity, context/regime, MTF/candle context, learning/feedback, and knowledge versioning.
- [ ] Define and test the Guardian–Brain2 contract.
- [ ] Ensure Brain2 cannot change Guardian risk limits, kill switch state, approval state, permissions, or execution authority.
- [ ] Validate provenance, freshness, versioning, and rejection of malformed/stale context.
- [ ] Add integration tests only after source contracts are identified.

**Exit gate:** source-backed component inventory, explicit API/data contracts, and tested safety boundary. Do not rebuild existing completed modules.

## 10. Integration and adversarial testing

**Priority:** P1/P2, after the relevant component gates above  
**Status:** `NOT_RUN / NOT_VERIFIED` for a complete ecosystem-level campaign.

### Required work
- [ ] Test Guardian ingestion → storage → signals → risk contracts → audit/replay boundaries using deterministic fixtures.
- [ ] Test Brain2 outputs through the validated Guardian interface.
- [ ] Test Kill Switch interactions with failures, concurrency, restart, and stale/corrupt state.
- [ ] Add adversarial cases for look-ahead, forming bars, data gaps, duplicates, non-finite values, time shifts, DST boundaries, tampered evidence, and nondeterminism.
- [ ] Use mutation testing for critical guards where practical; record exact mutations and whether tests detect them.
- [ ] Run the complete supported-platform matrix and preserve exact-SHA reports.
- [ ] Keep synthetic fixtures explicitly labeled; never substitute them for real market-data evidence.

**Exit gate:** all critical integration/adversarial tests pass on a frozen candidate; independent review confirms test coverage is meaningful.

## 11. Independent acceptance and delivery

**Priority:** final gate  
**Status:** `BLOCKED`.

### Required work
- [ ] Freeze candidate commit and tree SHA.
- [ ] Complete all P0/P1 gates and record accepted exceptions.
- [ ] Run trusted independent Inspector against that exact frozen snapshot.
- [ ] Verify evidence hashes, provenance, logs, manifests, and mirrored agent logs.
- [ ] Produce final implementation-vs-acceptance matrix and a task-weighted completion calculation from unique, evidence-backed tasks only.
- [ ] Publish installation, configuration, backup/restore, operations, limitations, and recovery documentation.
- [ ] Produce final delivery report and continuation checkpoint in the existing canonical paths.
- [ ] Obtain explicit owner acceptance for any later authority change. Engineering acceptance alone never grants DEMO or REAL execution.

### Final authority state (must remain unchanged)
```text
EXECUTION_AUTHORITY = NONE
DEMO_EXECUTION_AUTHORITY = NONE
REAL_EXECUTION_AUTHORITY = NONE
REFERENCE_BACKTEST = BLOCKED
```

## 12. Evidence register

| Item | Exact reference | Observed result | Interpretation |
|---|---|---|---|
| `main` HEAD | `c667cdb5ed3ad2707a6205bb2c672c93f409c00e` | Current default-branch SHA observed | Guardian source tree absent from this main snapshot except `PHASE6_PLAN.md` |
| PR #38 | `6cb17dd9e74a1773d724de09accfbca52be2ec19` | Open; 9 active review threads recorded in prior reconciliation | Review closure and full required CI `NOT_VERIFIED` |
| PR #38 Governance Drift | Run `49143719647` | Success | One workflow passed; not full acceptance |
| PR #38 commit status | SHA `6cb17dd...` | `pending`, 0 status entries | Required checks not established as complete |
| PR #40 | `19a19fde3615b3be49de20bfcbc09e05b2787ecb` | Open draft | Not merged; independent acceptance absent |
| PR #40 readiness CI | Run `50021280180` | Success on exact SHA `19a19fde...` | CI pass only; Windows/Python 3.11.8 and independent acceptance not proven |
| PR #40 F5-002 | [Issue comment](https://github.com/nafeZ1361/ketabkhane-ai-xauusd/pull/40#issuecomment-7811067662) | Reported regression | Closure `NOT_VERIFIED` |
| PR #41 | `34c87fc49bd56063f47c22e4af555cade6a848fd` | Open draft; blocked | Not independently trusted |
| PR #41 CI | Run `50008389815` | Failure on Python 3.10 and 3.12 | Failure causes unknown until logs retrieved |
| Root/nested test claims on PR #38 | PR description | 150 root / 379 nested locally reported | Author-reported local evidence, not CI or independent acceptance |
| Historical A4 test issue | `ISSUE-2026-0017` in PR #38 body | Real dataset absent in reported workspace | Real-data validation blocked |
| Broker timezone | `timezone.state` | `UNVERIFIED` | Do not infer offset/DST |
| Ecosystem task ledger | Prior audit snapshot | 22 unique tasks, weight 76; all acceptance states BLOCKED | Weighted completion `NOT_AUDITED` |
| Local worktree status | Not available through remote GitHub read | `NOT_VERIFIED` | Must inspect locally before any future edit |

## 13. Execution sequence and checkpoint discipline

Execute one deliverable at a time in this order:

1. Repository baseline and source-of-truth reconciliation.
2. Kill Switch / PR #40 F5-002 closure.
3. Inspector / PR #41 isolation and provenance.
4. PR #38 review-thread resolution.
5. CI and Windows/Python 3.11.8 reproducibility.
6. Architecture, ledger, and governance reconciliation.
7. Data provenance, broker specification, timezone/DST.
8. ML Education, prioritizing ML-012.
9. Brain2 source inventory and safe integration.
10. Integration/adversarial campaign.
11. Independent acceptance and delivery.

For every future work session:
- Read the current canonical plan and checkpoint first.
- Record exact branch/HEAD and dirty-tree state.
- Select one deliverable and list its prerequisites.
- Do not touch unrelated workstreams.
- Update the existing task ledger, acceptance matrix, evidence index, and checkpoint only after verifying their current contents.
- Record exact output path/name, command, SHA, exit code, logs, and unresolved blockers.
- Stop rather than overwrite or discard any unrecognized user change.

**Current overall conclusion:** `ECOSYSTEM_PARTIALLY_COMPLETE`. Implementation exists across proposed branches and supporting artifacts, but independent acceptance remains blocked. No completion percentage is asserted because the task ledger and acceptance evidence have not been reconciled against one authoritative, frozen source tree.