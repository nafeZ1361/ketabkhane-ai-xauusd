# XAUUSD Guardian
# Python 3.11 Full Test, Defect Remediation & Evidence Mission

## 1. Mission Objective

Perform a rigorous engineering validation and controlled remediation of the XAUUSD Guardian project.

The mission has five objectives:

1. Preserve this complete mission as a permanent Markdown file inside the repository.
2. Verify the exact remediation branch and establish a reproducible Python 3.11 test environment.
3. Run the complete existing Guardian test suite and document the baseline.
4. Investigate and safely remediate known defects F01-F06, adding regression tests.
5. Produce a complete evidence package with test logs, SHA-256 hashes, exact commit identifiers, and a final acceptance verdict.

This is a software engineering and validation mission only.

It does NOT authorize DEMO trading, REAL trading, MetaTrader 5 access, account access, or order execution.

## 2. Repository and Branch

Repository:

`https://github.com/nafeZ1361/ketabkhane-ai-xauusd`

Guardian project directory:

`ایجنت/xauusd-guardian/`

Target branch:

`fix/guardian-f01-f06-remediation-20261215`

Base branch:

`work/guardian-indicator-port-phase11-accepted-20261210`

All Guardian work must remain inside the target branch and project directory.

Do not switch to another branch and report its results as target-branch results.

If the target branch does not exist, stop and report the discrepancy. Do not create a replacement branch without owner approval.

## 3. Mandatory Mission Archive

Before running tests or changing source code, save this complete mission prompt as:

`ایجنت/xauusd-guardian/docs/validation/AUTOCLAW_PYTHON311_TEST_MISSION.md`

Requirements:

1. Preserve the complete mission, including all sections, defect definitions, safety rules, and acceptance criteria.
2. Do not shorten or replace this document with a summary.
3. If the destination file already exists, inspect it first. Do not overwrite it without preserving its contents and reporting the difference.
4. Create the required parent directories only if they do not already exist and doing so is safe.
5. Record the file's SHA-256.
6. Include the exact target branch and base branch in the document.
7. Keep this file as a permanent audit record.
8. The final validation report must link to this mission file.
9. Commit the mission file to the target branch only if repository state is safe and the commit does not overwrite unrelated user work.
10. If a safe commit cannot be made, preserve the file locally and report why it was not committed.

## 4. Strict Safety and Repository Rules

These rules are mandatory.

1. Never modify `main`.
2. Never modify the base branch.
3. Never merge any branch or pull request.
4. Never force-push.
5. Never reset, clean, stash, rebase, or overwrite existing user work.
6. Never delete unrelated files.
7. Never install dependencies globally.
8. Use an isolated virtual environment.
9. Never connect to MetaTrader 5.
10. Never access trading accounts or credentials.
11. Never place, modify, or close orders.
12. Never execute DEMO or REAL trades.
13. Never fabricate test results, approvals, independent reviews, or PASS statuses.
14. Never weaken tests, delete failing tests, skip failures, or alter acceptance criteria to obtain PASS.
15. Preserve existing project evidence and historical logs.
16. Every source-code modification must have a documented root cause and a regression test.
17. Do not perform unrelated refactoring.
18. Do not repeat tests unnecessarily. Record each execution and its purpose.
19. Do not claim scientific validation, profitability, or trading authorization based on software tests.
20. If an operation could overwrite user work, stop and request owner approval.

If the working tree contains unrelated modifications, inspect and report them before proceeding. Do not overwrite them.

## 5. Phase A: Repository Identity and Environment

Before testing, record:

- Repository URL.
- Current branch.
- Full HEAD commit SHA.
- Base branch commit SHA.
- Working tree status.
- Modified tracked files.
- Untracked files relevant to Guardian.
- Operating system and version.
- Python executable path.
- Exact Python version.
- pip version.
- Guardian project directory.
- Existence and integrity of `requirements.lock`.
- Availability of pytest.
- Current commit history relevant to the remediation branch.

The Guardian project requires:

`Python >=3.11,<3.12`

Only Python 3.11.x is valid for formal acceptance.

Python 3.10, 3.12, 3.13, or another version must not be presented as Python 3.11 acceptance evidence.

Create an isolated virtual environment using Python 3.11.

Install dependencies strictly from the project's pinned dependency lock file:

`requirements.lock`

Do not substitute unpinned dependencies.

Run:

`python --version`

`python -m pip --version`

`python -m pip check`

Verify the interpreter is Python 3.11.x before proceeding.

If Python 3.11 is unavailable, stop and report:

`BLOCKED_PYTHON_311_UNAVAILABLE`

Do not use another Python version as a substitute.

## 6. Phase B: Baseline Test Execution

Before changing source code, execute the existing Guardian test suite.

Working directory:

`ایجنت/xauusd-guardian/`

Initial diagnostic command:

`python -m pytest -q -x --durations=20`

Then run the complete suite without stopping at the first failure:

`python -m pytest -q --durations=20`

Also run:

`python -m compileall -q src scripts tests`

Capture complete stdout and stderr for every command.

Record:

- Total collected tests.
- Passed tests.
- Failed tests.
- Errors.
- Skipped tests.
- Duration.
- Collection errors.
- First failure and full traceback.
- All remaining failures.
- Dependency and environment problems.

Do not conceal skipped tests or collection errors.

Do not change source code before the baseline has been recorded.

## 7. Phase C: Inspect Existing Remediation

Inspect the actual repository paths before assuming files exist.

Expected files include:

- `src/guardian/observability/logging_setup.py`
- The actual source file defining `RiskSpec`
- `src/guardian/application/signal_service.py`
- `migrations/0004_signal_lifecycle.sql`
- `tests/unit/test_logging_redaction.py`
- `tests/unit/test_risk_sizing.py`
- `tests/unit/test_signal_service.py`
- `tests/unit/test_signal_migration.py`

Also inspect:

- Relevant database migration infrastructure.
- Signal persistence and lifecycle logic.
- Candle validation and persistence logic.
- Candle content hashing.
- Strategy specification and execution logic.
- Existing regression tests.
- Existing project acceptance documentation.

Verify the current code rather than trusting previous reports.

## 8. F01: Stale Signal Lifecycle

Previously identified defect:

When a signal is recomputed and omitted from the new successful result, the previous active signal may remain active.

Verify that:

1. A previously ACTIVE signal omitted by a successful recomputation becomes RETRACTED.
2. Historical signal records remain immutable and preserved.
3. A signal that reappears can be reactivated according to the defined lifecycle rules.
4. Failed recomputation does not partially retract signals.
5. Transaction rollback restores the previous state.
6. Existing databases migrate safely.
7. Migration is idempotent.
8. Existing signal history is preserved.
9. Duplicate signal history is not created.
10. Signal lifecycle state remains consistent after repeated recomputations.

Test:

- Empty recomputation results.
- Partial recomputation results.
- Repeated recomputations.
- Reappearing signals.
- Boundary timestamps.
- Failed recomputation.
- Transaction rollback.
- Migration of a database containing legacy signals.
- Repeated migration execution.

Inspect the migration:

`migrations/0004_signal_lifecycle.sql`

Verify that the migration test expectations match the actual migration sequence.

If the migration sequence is 1, 2, 3, 4, verify that:

- All four versions are recorded.
- The `signal_states` table exists.
- Existing signals are seeded correctly.
- The latest migration filename is correct.
- A second migration execution is idempotent.

Do not assume these properties are already implemented.

## 9. F02: Duplicate Candle Handling

Previously identified defect:

Duplicate candle validation may mark a batch as DEGRADED while the original invalid batch is still persisted.

Verify that:

1. Duplicate timestamps are detected before persistence.
2. An invalid batch cannot be persisted merely because validation returned DEGRADED.
3. SQLite uniqueness violations are handled safely.
4. Database state remains consistent after failed persistence.
5. Transaction rollback works correctly.
6. The service does not silently store invalid candle batches.

Add or verify regression tests for:

- Duplicate timestamps within one batch.
- Duplicate candles across separate batches.
- Repeated batch submission.
- Mixed valid and invalid candles.
- SQLite uniqueness violations.
- Transaction rollback.
- Empty batches.
- Correct persistence of valid batches.

Do not weaken the existing validation policy.

## 10. F03: Risk Sizing and Lot-Step Integrity

Previously identified defect:

`max_lot` may not be a valid multiple of `lot_step`.

Verify that:

1. `max_lot` is a valid multiple of `lot_step`.
2. Invalid configuration such as:

`max_lot = Decimal("0.15")`

`lot_step = Decimal("0.10")`

is rejected.

3. Valid configurations remain accepted.
4. Decimal arithmetic is used safely.
5. Existing sizing behavior is not unintentionally changed.
6. Lot minimum, maximum, and step constraints remain consistent.
7. Invalid configurations fail closed.

Add regression tests for valid and invalid configurations.

Do not introduce floating-point rounding that could violate broker lot constraints.

## 11. F04: Secret and Account-Identifier Redaction

Previously identified defect:

Sensitive information may leak into logs, particularly multi-word passwords and bare account identifiers.

Inspect:

`src/guardian/observability/logging_setup.py`

Test at minimum:

- Single-word passwords.
- Multi-word passwords.
- Quoted credentials.
- Bearer tokens.
- Authorization headers.
- Investor passwords.
- Account identifiers.
- Login identifiers.
- Acct identifiers.
- Bare eight-digit account identifiers.
- Nested dictionaries.
- Structured logging.
- Different capitalization.
- Different spacing.
- Password values containing spaces.
- Sensitive values embedded in diagnostic messages.
- Serialized exception data.

Requirements:

1. Sensitive values must not appear in logs.
2. Redaction must work recursively for nested structures.
3. Redaction must not corrupt unrelated diagnostic information.
4. Redaction must not expose credentials through exceptions or serialized output.
5. Test fixtures must not contain real credentials.
6. Redaction behavior must be deterministic.

Add regression tests for every reproduced leak.

Do not claim complete redaction based on only one or two synthetic examples.

## 12. F05: Candle Content Hash Completeness

Previously identified defect:

`content_sha256` may ignore meaningful candle fields.

Verify that the content hash changes whenever any meaningful field changes, including:

- `spread_points`
- `real_volume`
- OHLC
- Tick volume
- Timestamp
- Symbol
- Timeframe

Test each field independently.

Requirements:

1. Identical candle content must produce an identical hash.
2. Changing any meaningful field must change the hash.
3. A data revision must not silently be treated as identical.
4. Hash serialization must be deterministic.
5. Decimal and numeric normalization must be consistent.
6. Missing or invalid fields must be handled explicitly.

Add focused regression tests for every missing field discovered.

## 13. F06: StrategySpec Execution Integrity

Previously identified defect:

The strategy engine may accept StrategySpec parameters while still executing fixed EMA 20/50 logic.

Verify that:

1. The engine actually honors the supplied StrategySpec.
2. Different fast and slow periods produce the corresponding execution behavior.
3. A supplied strategy configuration is not silently ignored.
4. Unsupported configuration fields are explicitly rejected.
5. The engine does not claim to execute a configuration it does not support.
6. Existing default behavior remains valid where intended.

Use materially different parameters in tests.

For example, compare:

- Fast EMA 20 / Slow EMA 50.
- Fast EMA 10 / Slow EMA 30.
- Fast EMA 5 / Slow EMA 100.

Verify that the engine uses the supplied parameters rather than silently reverting to fixed values.

Add regression tests for the actual execution path, not just configuration parsing.

## 14. Phase D: Controlled Defect Remediation

For every reproduced defect:

1. Identify the exact source file and code location.
2. Record a reproducible failing case.
3. Explain the root cause.
4. Add a focused regression test.
5. Implement the smallest safe correction.
6. Run the relevant focused tests.
7. Run related integration tests.
8. Run the complete Guardian suite after the approved fixes.
9. Record the exact commit SHA containing the fix.
10. Record the test evidence.

Do not bundle unrelated refactoring into this remediation.

Do not remove existing tests.

Do not weaken assertions.

Do not mark a defect fixed merely because a test was skipped, deleted, or rewritten to avoid the failure.

If a defect requires an architectural or owner-level decision, leave it BLOCKED and explain the exact decision required.

Important change-control rule:

Testing and diagnosis may proceed independently.

Do not push, merge, or overwrite unrelated repository work.

If a proposed source change would conflict with existing work or requires an owner-level decision, stop and report it rather than improvising.

## 15. Phase E: Final Python 3.11 Acceptance

After all approved fixes, run the final checks under Python 3.11.

Run:

`python -m pip check`

`python -m pytest -q --durations=20`

`python -m compileall -q src scripts tests`

Run existing mandatory project quality, encoding, migration, and validation scripts documented by the project.

Do not invent new acceptance criteria.

If coverage is an established mandatory gate, execute it and report the exact percentage and threshold.

Run the suite in a reproducible isolated environment.

Record the exact tested HEAD SHA.

A test result from a different commit must never be presented as acceptance evidence for the current HEAD.

## 16. Phase F: Evidence Package

Create the final validation report:

`ایجنت/xauusd-guardian/docs/validation/PYTHON311_FULL_TEST_REPORT.md`

Create raw test logs under:

`ایجنت/xauusd-guardian/docs/validation/logs/`

Preserve raw logs without editing their substantive output.

The report must include:

- Repository URL.
- Target branch.
- Full tested HEAD SHA.
- Base branch SHA.
- Test date and timezone.
- Operating system.
- Python executable path.
- Exact Python version.
- pip version.
- Dependency installation result.
- `pip check` result.
- Baseline test results.
- Final test results.
- Compile result.
- Coverage result, if applicable.
- All failures and their root causes.
- Files changed.
- Regression tests added.
- F01 status.
- F02 status.
- F03 status.
- F04 status.
- F05 status.
- F06 status.
- Remaining blockers.
- Exact commands executed.
- Relevant commit SHAs.
- Direct links to mission file, report, logs, commits, and workflow runs.
- Clear distinction between NOT RUN, BLOCKED, FAIL, and PASS.

Calculate SHA-256 for:

1. Mission Markdown file.
2. Final validation report.
3. Every raw test log.

Include the hashes in the report.

Do not fabricate log files or hash values.

## 17. Repository Backup and Evidence Integrity

The internal `ایجنت/` directory is the intended project backup structure.

Do not create a separate desktop backup requirement.

Preserve the existing project structure.

Where corresponding mirrored agent logs exist, verify:

`docs/agent-log/`

and

`ایجنت/agent-log/`

The mirrored files must be byte-for-byte identical where applicable.

Verify with SHA-256.

Do not silently modify or delete historical logs.

Report any mismatch precisely.

## 18. Git and Delivery Rules

Work only on:

`fix/guardian-f01-f06-remediation-20261215`

Do not modify `main`.

Do not modify the base branch.

Do not merge.

Do not force-push.

Do not reset, clean, stash, or overwrite existing work.

Do not create a replacement branch if the target branch is missing.

Commit only necessary source fixes, regression tests, mission documentation, and validation evidence.

Before any push, verify:

- Correct branch.
- Correct remote.
- Correct HEAD.
- No unrelated modifications.
- No destructive change.
- No accidental changes to `main` or the base branch.

If a safe push is not possible, leave the work intact and report the exact reason.

If a draft PR already exists, do not change its base branch or merge it.

Do not claim a PR was created unless GitHub confirms its creation and provides its URL.

## 19. Final Report Format

Return a concise but evidence-rich report.

### A. Execution Identity

- Repository:
- Branch:
- Full HEAD SHA:
- Base SHA:
- Python version:
- Python executable:
- OS:
- Working tree status:

### B. Mission Archive

- Mission file path:
- Mission file created:
- Mission file committed:
- Mission file SHA-256:

### C. Test Results

- Baseline full pytest:
- Final full pytest:
- Total collected:
- Passed:
- Failed:
- Errors:
- Skipped:
- Compile:
- pip check:
- Coverage:
- Test duration:

### D. Defect Status

| Defect | Reproduced | Fixed | Regression Test | Final Status |
|---|---|---|---|---|
| F01 | | | | |
| F02 | | | | |
| F03 | | | | |
| F04 | | | | |
| F05 | | | | |
| F06 | | | | |

### E. Changed Files and Commits

List every changed file with its purpose and exact commit SHA.

### F. Evidence

Provide direct GitHub links to:

- Mission Markdown.
- Final validation report.
- Raw logs.
- Regression tests.
- Relevant commits.
- CI workflow runs, if available.

Include SHA-256 values.

### G. Remaining Blockers

For every blocker, state:

1. Exact problem.
2. Evidence.
3. Impact.
4. Required next action.
5. Whether owner approval is required.

### H. Final Verdict

Choose exactly one:

- `PASS_PYTHON311_FULL_SUITE`
- `FAIL_TESTS`
- `BLOCKED_PYTHON_311_UNAVAILABLE`
- `BLOCKED_DEPENDENCIES`
- `BLOCKED_ENVIRONMENT`
- `BLOCKED_REPOSITORY_STATE`
- `NOT_RUN`

A PASS is permitted only when:

1. The complete Guardian test suite actually ran.
2. The interpreter was Python 3.11.x.
3. The tested branch and exact HEAD SHA are recorded.
4. All mandatory tests passed.
5. Compile and mandatory quality gates passed.
6. No tests were weakened or concealed.
7. The evidence package is complete and verifiable.

A partial test run is not a full PASS.

A synthetic probe is not a substitute for the full test suite.

A successful compile is not a substitute for pytest.

A successful CI run on a different commit is not acceptance evidence for the current HEAD.

## 20. Final Safety Boundary

This mission validates software engineering only.

It does not establish:

- Scientific validity.
- Trading profitability.
- Broker compatibility.
- Historical data correctness.
- Independent review.
- DEMO authorization.
- REAL trading authorization.
- Permission for automatic trading.

DEMO and REAL execution must remain disabled.

No MT5 connection, account access, or order execution is permitted.

The owner retains all trading authorization decisions.

**Complete one concrete deliverable at a time. Preserve evidence. Do not fabricate PASS. Do not merge. Do not trade.**