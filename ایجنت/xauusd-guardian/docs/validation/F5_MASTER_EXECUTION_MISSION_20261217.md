# MASTER EXECUTION MISSION
## XAUUSD Guardian — F5 Final Remediation, CI Closure, Independent Verification & Evidence Delivery

**Repository:** `nafeZ1361/ketabkhane-ai-xauusd`  
**Primary project:** `ایجنت/xauusd-guardian/`  
**F5 branch:** `fix/guardian-f5-clear-state-failclosed-20261217`  
**F5 PR:** [#40](https://github.com/nafeZ1361/ketabkhane-ai-xauusd/pull/40)  
**Inspector PR:** [#41](https://github.com/nafeZ1361/ketabkhane-ai-xauusd/pull/41)  
**Reported candidate (MUST RECHECK):** `93d9046c825cda1367c4f503c14f6af4bc400acd`  
**Base branch:** `fix/guardian-f01-f06-remediation-20261215`  
**Reported base commit:** `c43d2c74cb630fdbc9c96112959f0fcde7d629b5`

> This file is the controlling execution brief for the F5 continuation. Reconcile live GitHub state before acting. Values above are starting references, not assumed current facts.

---

## 1. Mission objective and authority

Continue the existing F5 remediation from the exact current remote and local state. Do not restart completed work, repeat green tests without a reason, or produce a planning-only report.

You are authorized to inspect, modify, test, commit, and push changes to the dedicated F5 feature branch and to update PR #40. Continue inspector work on its dedicated feature branch/PR #41 where safe. You are not authorized to merge either PR, modify `main`, change branch protection or repository permissions, or expand into F7 before F5 is resolved.

Deliver either:
- `F5_ACCEPTED_FOR_OWNER_REVIEW`, only if every mandatory acceptance gate is supported by exact, independently verifiable evidence; or
- `F5_BLOCKED`, with the precise unresolved blocker and the next concrete remediation action.

## 2. Non-negotiable safety rules

These rules override all other instructions:

- No REAL, LIVE, or DEMO order execution; no automatic trading.
- No `order_send`, `order_check`, MT5 terminal connection, broker login, or broker interaction.
- No account Balance, Equity, margin, profit, deposit, withdrawal, or history reads.
- No creation or modification of execution approvals.
- No fabricated evidence, approval, signature, independent review, or PASS result.
- Do not weaken safety gates to make tests pass.
- No reset, clean, stash, overwrite, force-push, history rewrite, destructive Git operation, or deletion of historical evidence.
- No dependency installation without explicit owner approval.
- No merge into `main`; no branch protection or repository permission changes.
- Preserve all failures and limitations in the evidence.

If the Kill Switch cannot establish durable ACTIVE state, activation must fail, raise the appropriate safety exception, latch the in-memory instance ACTIVE, and require the caller to stop. Never report activation success when durable protection was not established. Do not claim universal power-loss durability when all storage paths fail.

## 3. First task: reconcile actual GitHub state

Before editing, inspect GitHub directly and record the results. Do not assume the reported candidate SHA is still current.

Inspect:
- Relevant repository branches and their exact HEAD commits.
- PR #40 and PR #41 metadata, base/head refs, commits, changed files, review state, comments, and checks.
- Current Kill Switch source, tests, production consumers, workflows, and remediation documentation at the actual remote refs.
- Existing evidence packages and their provenance.

Record for each relevant branch/PR:
- Branch name, HEAD commit SHA, tree SHA, base branch and base SHA.
- Exact changed-file list and diff.
- Current CI run IDs, tested commit SHAs, job names, conclusions, and actionable failure messages.
- Successful jobs and the exact SHA they tested.
- Any locally modified/untracked work that is visible in the execution environment.

Never reuse a CI result as proof for a later commit. If local changes exist, preserve them; do not reset, clean, stash, overwrite, or silently omit them. Distinguish remote state from local workspace state in every report.

## 4. F5 implementation review

Review the complete implementation:
`ایجنت/xauusd-guardian/src/guardian/firewall/kill_switch.py`

Also inspect all Kill Switch tests and every production consumer/call site. Trace state semantics end-to-end, including initialization, reads, activation, recovery, persistence, exception handling, and caller stop behavior.

### 4.1 Fail-closed state

Verify that:
- Missing, malformed, unreadable, or inconsistent state never silently means CLEAR.
- A corrupt or unreadable ACTIVE marker fails closed.
- A CLEAR marker is accepted only when it exactly matches the canonical CLEAR record and generation.
- An older marker never overrides a newer ACTIVE generation.
- Restart never automatically clears an ACTIVE Kill Switch.
- No production consumer bypasses the Kill Switch or treats an exception as permission to continue.

### 4.2 Activation durability

Inspect and test activation from valid CLEAR, missing canonical state, stale/missing marker, marker creation/open failure, partial writes, flush/fsync failures, canonical atomic replacement failure, directory fsync failure where supported, process termination at critical transitions, and concurrent activation/recovery.

If marker creation fails, test the documented canonical ACTIVE fallback. If both persistence mechanisms fail:
- Raise the correct safety exception.
- Keep the in-memory instance latched ACTIVE.
- Require the caller to stop.
- Never report activation success.

Document filesystem and platform limits. Do not promise durability beyond what the implementation and platform actually guarantee.

### 4.3 Recovery

Recovery must be explicit, authorized by the existing application contract, and generation-aware. Verify:
- Only explicit authorized recovery can clear ACTIVE.
- Stale generations are rejected.
- Canonical CLEAR persistence failure leaves effective state ACTIVE.
- Failure to commit/verify the matching CLEAR marker is not successful recovery.
- Restart after incomplete recovery remains fail-closed.
- A matching durable CLEAR marker is required before accepting CLEAR.
- Initialization never performs implicit recovery.

### 4.4 Concurrency and locking

Review POSIX `flock` and Windows `msvcrt.locking`. Use genuinely independent processes, not threads alone.

Test concurrent activate/activate, activate/recover, recover/recover, stale-generation races, interruption while holding the lock, lock release after exceptions, and reopening the store in a separate process. Review lock-file creation, permissions, cleanup, and Windows behavior.

### 4.5 Filesystem security

Review symlink attacks, path replacement races, temporary-file naming, file permissions/ACL assumptions, partial writes, atomic replacement semantics, directory durability, network filesystem limitations, and Windows-specific behavior. Document unsupported assumptions and residual risks.

## 5. Adversarial test requirements

Add or correct deterministic tests for every uncovered failure mode. At minimum cover:

1. Activation from valid CLEAR when canonical replacement fails.
2. Missing-marker creation failure.
3. Direct ACTIVE fallback success.
4. Both storage mechanisms failing.
5. Corrupt and truncated markers.
6. Marker/canonical mismatch.
7. Stale marker and newer canonical ACTIVE generation.
8. Recovery canonical persistence failure.
9. Recovery marker commit failure.
10. Process crash during activation.
11. Process crash during recovery.
12. Restart after incomplete recovery.
13. Four or more independent processes racing.
14. Lock release following exceptions.
15. Windows path and newline behavior.
16. POSIX directory fsync behavior where supported.
17. Temporary-file cleanup.
18. No implicit CLEAR on initialization.

For each test, prove that the injected fault targets the intended operation. Avoid intercepting unrelated file operations. Do not weaken assertions to make tests green. Report tests that cannot run as `NOT_RUN` or `BLOCKED`, with reasons.

## 6. Exact Python and CI validation

The required project interpreter baseline is **CPython 3.11.8 on Windows**. The project constraint is `>=3.11,<3.12`.

On the final pushed candidate SHA, run or obtain:
1. Focused Kill Switch unit tests.
2. Kill Switch integration tests.
3. Repeated race tests.
4. Full Guardian test suite.
5. Full repository suite where the configured environment supports it.
6. `compileall`.
7. `git diff --check`.
8. Existing project quality checks.
9. Dependency consistency checks.

Record exact commands, exit codes, test counts, skipped tests, failures, runtime, interpreter version, OS/runner image, and candidate SHA.

Do not present Python 3.10, 3.12, or 3.13 as proof of Python 3.11.8 compatibility. Do not call focused tests a full-suite PASS. Do not claim current-head PASS using an earlier commit's CI.

The Windows workflow must install and prove exactly Python 3.11.8 and run against the newly pushed candidate SHA. Record the CI run URL and job-level results. If the required runner or interpreter cannot be obtained, report the gate as BLOCKED rather than substituting another environment.

## 7. Independent inspection: PR #41

Inspect the current PR #41 implementation. Known concerns include candidate source executing in the same runner context as the inspection harness, candidate ability to modify workspace/evidence, and absence of cryptographic provenance. Do not describe the current inspector as independent until these risks are resolved and evidenced.

### 7.1 Trusted execution source

The trusted inspection harness, acceptance policy, evidence manifest rules, signer identity, and verification rules must come from a protected, owner-controlled default-branch revision. Candidate-controlled files must not control trusted inspection logic. Do not execute candidate-provided workflow logic as trusted inspection logic.

### 7.2 Isolation

Run candidate code in a genuinely restricted environment. Prefer a separate non-administrator OS identity, read-only candidate source, separate trusted harness and evidence directories, explicit filesystem access restrictions, no repository secrets, no write access to trusted harness files, and no ability for candidate code to alter the final evidence package after inspection.

If full isolation is not achievable, state the limitation and keep the acceptance gate BLOCKED. Do not merge PR #41 merely to make its workflow dispatchable. If owner approval or default-branch integration is required, document that dependency and stop at the approval boundary.

### 7.3 Cryptographic attestation

A JSON report, SHA-256 manifest, workflow output, or artifact upload alone is not cryptographic proof.

Implement GitHub artifact attestation only when the trusted workflow and signer identity are established. Verify repository identity, signer workflow and protected ref, workflow event, exact candidate commit and Guardian tree, evidence package digest, predicate type, signature, trusted certificate identity, verified transparency timestamps, evidence inventory, and resistance to replay, candidate substitution, and artifact alteration.

Use the official GitHub attestation verification interface (for example, the supported `gh attestation verify` command and its documented options). Pin actions only to SHAs verified from authoritative upstream sources. Never use an unverified action SHA or unverified signing implementation. Do not trust candidate-provided JSON claims as cryptographic proof.

If secure signing and verification cannot be completed, mark attestation `NOT_VERIFIED` and keep F5 BLOCKED.

## 8. Mandatory GitHub publication and ChatGPT access contract

**This section is mandatory. A result that exists only in Arena's local workspace is not delivered.**

All source changes, tests, documentation, reports, and evidence needed for ChatGPT to independently continue the work must be committed and pushed to GitHub. Do not ask the owner to download files and upload them into ChatGPT when the repository can hold them.

### 8.1 Canonical evidence directory

Publish the final evidence package under this exact repository path:

`ایجنت/xauusd-guardian/evidence/f5-final-verification-20261217/`

Required files:
1. `candidate-identity.json`
2. `implementation-review.md`
3. `adversarial-test-report.md`
4. `focused-test-log.txt`
5. `full-suite-test-log.txt`
6. `python-version-proof.txt`
7. `ci-results.json`
8. `independent-inspection-report.json`
9. `attestation-verification.json`
10. `SHA256SUMS.txt`
11. `FINAL_F5_ACCEPTANCE_RECOMMENDATION.md`

Also publish, where applicable:
- `WORKTREE_STATUS.txt`
- `LOCAL_DIFF.patch`
- `UNTRACKED_FILES_MANIFEST.txt`
- `FINAL_BLOCKERS.md`
- Any additional crash, race, or platform-specific logs needed to reproduce a claim.

Every evidence file must identify the exact candidate commit SHA and, where relevant, tree SHA, test command, environment, timestamp, and exit code. Missing evidence must be explicitly labelled `NOT_RUN`, `BLOCKED`, or `NOT_VERIFIED`. Never manufacture placeholder PASS evidence.

### 8.2 Commit and push requirements

- Commit the actual implementation and regression tests, not merely a report describing them.
- Publish the evidence package to the authorized F5 feature branch `fix/guardian-f5-clear-state-failclosed-20261217`, unless a concrete GitHub/path/size/permission constraint requires a separate clearly named evidence branch.
- If a separate evidence branch is necessary, create it from the exact candidate SHA, publish the evidence there, and document the relationship between evidence branch and candidate commit. Do not silently substitute branches.
- Do not put large raw datasets, credentials, secrets, account information, or unrelated temporary artifacts in Git.
- Before committing/pushing, inspect all tracked diffs and all untracked files. Document every included file and its purpose. Do not silently delete or omit local work.
- After push, read the remote branch HEAD again and verify the exact commit, tree, and remote file contents through GitHub.
- Confirm PR #40 points to the intended candidate branch and update its description with accurate current evidence.
- Keep PR #41 on its dedicated branch and update it only with accurate inspector findings.
- If a push fails, report the exact error and do not claim publication succeeded.

### 8.3 Direct links required in the final report

Provide actual clickable GitHub URLs for:
- Repository and candidate branch.
- PR #40 and PR #41.
- Every required evidence file.
- Exact CI run(s).
- Final commit and changed-file list.

Use links generated from actual GitHub paths/refs after successful publication. Never invent a URL or link to a local Arena path.

### 8.4 ChatGPT handoff

The final report must state the exact branch, final commit SHA, tree SHA, evidence directory, and direct file URLs so ChatGPT can fetch the files through the GitHub repository connector and independently inspect them without Arena-local access.

The evidence package is a handoff for independent review, not a substitute for that review. ChatGPT must be able to retrieve the committed source, tests, and evidence by their repository paths. Keep filenames stable and avoid moving them after publication. If any file is updated, regenerate the manifest and publish the new commit SHA.

## 9. Internal project backup and mirrored logs

The repository's internal `ایجنت/` directory is the intended project backup. Do not create a separate desktop backup.

Preserve mirrored logs:
- `docs/agent-log/`
- `ایجنت/agent-log/`

If a log is added or modified, apply the corresponding change to both locations. Verify byte-for-byte equality and SHA-256 equality. Do not silently overwrite historical logs. Record the exact paths, hashes, and verification result.

## 10. Documentation

Update the F5 remediation documentation with the root cause, original failing scenario, final implementation, state-transition and recovery protocols, concurrency behavior, filesystem limitations, Windows-specific behavior, test coverage, exact CI evidence, independent inspection status, attestation verification status, and remaining limitations.

Do not modify historical acceptance records to imply the new candidate was already accepted. Do not mark Phase 5 accepted until every mandatory requirement is actually satisfied.

## 11. Acceptance gates

F5 may be recommended for owner review only when every item below is evidenced against the exact frozen candidate:

- [ ] Actual remote candidate identity and tree frozen.
- [ ] No unresolved critical implementation defect.
- [ ] Required focused tests pass.
- [ ] Full Guardian suite passes.
- [ ] Required Windows CPython 3.11.8 evidence exists.
- [ ] Concurrency and crash tests pass.
- [ ] Filesystem limitations documented.
- [ ] Trusted independent inspector is genuinely isolated.
- [ ] Inspector evaluates the exact frozen candidate.
- [ ] Evidence package is protected from candidate modification after inspection.
- [ ] Cryptographic attestation verifies against trusted identity.
- [ ] Evidence hashes and inventory match.
- [ ] Internal backup and mirrored-log requirements are satisfied.
- [ ] No unauthorized scope changes.
- [ ] Source, tests, and evidence are committed and remotely readable through GitHub.

If any mandatory item is missing:

`F5_ACCEPTANCE = BLOCKED`

Do not convert missing evidence into PASS. A green CI alone is not F5 acceptance.

## 12. Git delivery rules

Work only on:
`fix/guardian-f5-clear-state-failclosed-20261217`

For inspector infrastructure, use its dedicated branch and PR #41 unless a separate branch is technically necessary.

Before every commit/push:
- Inspect the complete diff and changed-file scope.
- Check for secrets and sensitive data.
- Confirm internal backup and mirrored-log consistency.
- Confirm no unrelated changes.
- Confirm no modification to `main`.
- Confirm no destructive Git operation is being used.

After every push:
- Re-read the remote branch HEAD.
- Verify commit and tree SHA.
- Verify remote file contents.
- Check CI against that exact SHA.
- Update PR descriptions with accurate evidence.

Do not merge. Do not close PRs merely to make the repository look clean.

## 13. Stop conditions

Stop and report a concrete blocker if:
- Trusted isolation cannot be established.
- Attestation identity cannot be verified.
- A mandatory test cannot run.
- Windows CPython 3.11.8 evidence cannot be obtained.
- A storage failure can leave a reader observing CLEAR.
- A concurrency race can clear ACTIVE unexpectedly.
- Candidate code can modify trusted evidence.
- Workflow permissions or trust boundaries are ambiguous.
- GitHub publication cannot be completed or remote contents cannot be verified.

Do not bypass a blocker. Do not start F7 until F5 is accepted with evidence or formally blocked with a precise root cause and remediation plan.

## 14. Final response format

Return an evidence-rich report:

### A. Repository state
- Branch, final HEAD, tree SHA, base.
- PR links and status.
- Changed files and commit list.

### B. Implementation
- Defects found.
- Fixes applied.
- Remaining limitations.

### C. Testing
- Exact OS and Python version.
- Focused and full-suite results.
- CI results by exact commit and run URL.
- Race/crash test results and exit codes.

### D. Independent inspection
- Trusted source revision.
- Isolation architecture and limitations.
- Signer identity and protected workflow ref.
- Attestation verification and evidence digest.

### E. GitHub evidence delivery
- Exact evidence directory.
- Direct URLs for every evidence file.
- Remote commit and tree SHA.
- Confirmation that ChatGPT can retrieve the files from GitHub.

### F. Acceptance
Choose exactly one:
- `F5_ACCEPTED_FOR_OWNER_REVIEW`
- `F5_BLOCKED`

Explain the exact evidence supporting the decision.

### G. Next action
State the single most important remaining action.

---

## FINAL DIRECTIVE

Execute the engineering work, not another plan. Do not stop after documentation. Do not report success merely because files were committed. Do not repeat already-green tests without a specific reason.

Complete F5 with exact, independently verifiable evidence, or identify the precise remaining blocker. All relevant deliverables must be published to the GitHub repository using the canonical evidence path above, with direct links in the final report so ChatGPT can independently inspect them.

**No merge. No MT5. No broker access. No account reads. No DEMO execution. No LIVE trading. No F7 before F5 closure.**
