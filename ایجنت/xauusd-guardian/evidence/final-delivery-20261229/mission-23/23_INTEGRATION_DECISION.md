# Mission 23 — Integration Decision

## Decision

**Use integration/pr44-pr46-delivery-20261227 @ 7c4e7b8c4010072a2d60d58ad66630ba859fcde2 as the root-research integration base. Do not treat it as the complete Guardian release.**

The current evidence does not justify selecting one of the source branches as a complete release snapshot. The safe integration strategy is a controlled, file-scoped composition with independent verification.

## Required composition

### A. Preserve the root research integration
Keep the integration branch's current root research files as the initial baseline. Do not replace them wholesale with PR #45 or PR #43.

### B. Port ML-012 as a focused change
Candidate source: PR #45 @ 5d8060b974eb0d74e31f9fe7c3a9dc8fe59bd3df.

Required files to review and port:
- src/xauusd_research/ml_engine/runner.py
- tests/test_ml012_runner.py
- any explicitly required imports/configuration identified by dependency inspection.

Before porting, compare the PR #45 file against the integration branch's current modules and tests. Do not copy validation/splits/verdict/ledger or other root files from PR #45 over later integration changes without a per-file rationale.

### C. Restore Guardian as a separate nested application
Candidate source: PR #43 @ d338d4bf3f71836d804a2c263ce7aea1dd687c06.

Preserve the application boundary:
- ایجنت/xauusd-guardian/src/
- ایجنت/xauusd-guardian/tests/
- ایجنت/xauusd-guardian/scripts/
- ایجنت/xauusd-guardian/pyproject.toml and committed lock files
- Guardian-specific configuration, migrations and authoritative project documents.

Do not import legacy/source or historical evidence as executable code. Do not replace the root research system's dependencies or project metadata with Guardian's nested metadata.

### D. CI must test both applications
The integrated workspace needs separate jobs:
1. Root research tests, integrity and quality checks.
2. Guardian tests on Windows with Python 3.11.x, using only the committed lock.
3. Compile checks for both project roots.
4. A cross-project boundary check proving Guardian cannot invoke broker execution or bypass research governance.
5. A final integration check on the exact candidate SHA.

## Blocking acceptance criteria

The composition is not release-ready until all of these are met:
- Guardian source, tests, scripts and configuration are present in the same commit tree.
- ML-012 runner and its tests are present in the same commit tree.
- Root research changes from the integration baseline are preserved.
- No unresolved path or import collision exists between the two project roots.
- Both test suites pass on the same exact commit SHA.
- Windows/Python 3.11 CI passes for Guardian.
- Root research CI passes on the same exact commit SHA.
- Integrity pin mismatches are resolved only through the project's required owner decision/DEC process. No automatic re-pin.
- Historical evidence is preserved and all claims are tied to the exact candidate SHA.
- Timezone and reference-backtest blockers remain explicit until separately evidenced.

## Explicit non-actions

This mission did not:
- merge PR #43, #45 or #46;
- change main;
- copy or modify application source;
- change pins, thresholds, preregistration or statistical gates;
- install dependencies;
- connect to MT5, read an account or place orders;
- authorize DEMO or LIVE execution.

## Current status

MISSION_23_SOURCE_MAPPING = COMPLETE  
CANONICAL_RELEASE_SNAPSHOT = NOT_ESTABLISHED  
SOURCE_INTEGRATION = NOT_PERFORMED  
TESTS_ON_COMBINED_SNAPSHOT = NOT_RUN  
RELEASE_READY = NO  
EXECUTION_AUTHORIZATION = NONE
