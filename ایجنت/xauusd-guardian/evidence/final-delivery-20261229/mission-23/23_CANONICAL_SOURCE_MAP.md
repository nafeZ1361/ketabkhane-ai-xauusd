# Mission 23 — Canonical Source Map

Date: 2026-12-29  
Repository: nafeZ1361/ketabkhane-ai-xauusd  
Evidence branch: integration/mission23-canonical-source-map-20261229  
Evidence branch base: integration/pr44-pr46-delivery-20261227 @ 7c4e7b8c4010072a2d60d58ad66630ba859fcde2  
Main baseline: c667cdb5ed3ad2707a6205bb2c672c93f409c00e

## Executive finding

No single current branch contains the complete, mutually compatible deliverable. The repository has two distinct software areas that must remain explicit and separately testable:

1. Root research system: src/xauusd_research/, tests/, validation/, config/, scripts/.
2. Guardian application: ایجنت/xauusd-guardian/ with its own src/, tests/, scripts/, configuration, lock files and project authority documents.

The evidence branch created for Mission 23 is an evidence workspace only. It is an evidence branch, not a release candidate. No application source was copied or changed in this mission.

## Verified source snapshots

| Area | Branch / PR | Head SHA | Observed content | Integration status |
|---|---|---|---|---|
| Guardian application | codex/guardian-ledger-integrity-20261211 / PR #43 | d338d4bf3f71836d804a2c263ce7aea1dd687c06 | Guardian project under ایجنت/xauusd-guardian/, including src/guardian package, unit/security tests, scripts, pyproject and lock files | Not present in integration branch tree |
| Research integrity + ML-012 runner | arena/10bc6d84-ketabkhane-ai-xauusd / PR #45 | 5d8060b974eb0d74e31f9fe7c3a9dc8fe59bd3df | Root research system and src/xauusd_research/ml_engine/runner.py; PR #45 is open and mergeable_state=dirty | Runner absent from integration branch |
| Research delivery candidate | arena/5ff2f2d8-ketabkhane-ai-xauusd / PR #46 | 093f7a0bbd59c6c0b1437c2bdc9e2b830b0e737b | Root research integrity, evidence, validation and regression changes; PR #46 is draft/open and blocked | Most root research changes are represented in integration branch |
| Existing integration snapshot | integration/pr44-pr46-delivery-20261227 | 7c4e7b8c4010072a2d60d58ad66630ba859fcde2 | Root research integration, including ledger/split/test changes | Best current root-research integration base, not a complete application snapshot |
| Evidence-only branch | integration/mission23-canonical-source-map-20261229 | created from 7c4e7b8c4010072a2d60d58ad66630ba859fcde2 | Mission 23 source map and integration decision only | Not a release candidate |

## Directly observed path facts

At Guardian PR #43 head d338d4b:
- Guardian application files exist under ایجنت/xauusd-guardian/.
- The package directory is ایجنت/xauusd-guardian/src/guardian/.
- Unit tests exist under ایجنت/xauusd-guardian/tests/unit/.
- A security test exists under ایجنت/xauusd-guardian/tests/security/.
- Guardian scripts and its own pyproject/requirements lock files exist.

At integration head 7c4e7b8:
- Root src/xauusd_research/ml_engine/ contains __init__.py, feedback_loop.py and regime_tree.py.
- src/xauusd_research/ml_engine/runner.py is absent.
- The Guardian nested project source path is absent.
- Root tests include research/ledger/integrity regression suites.

At PR #45 head 5d8060b:
- src/xauusd_research/ml_engine/runner.py exists.
- tests/test_ml012_runner.py exists.
- PR #45 is open, unmerged, and reports mergeable_state=dirty.

## Non-equivalence warning

The source branches are not interchangeable:
- PR #43 is the Guardian application source snapshot.
- PR #45 carries the ML-012 runner and research changes.
- PR #46/integration carries a later set of research-integrity and regression changes.
- A wholesale branch replacement or an unreviewed cherry-pick would risk losing changes or mixing incompatible project states.

The root research and nested Guardian applications should not be flattened into one Python package. Preserve their separate project roots, dependency locks, test suites and authority documents. Integration must occur at repository/workspace level with explicit CI coverage for both.

## Governance

No decision in this document authorizes changes to pins, preregistration, scientific thresholds, acceptance gates, data, broker timezone assumptions or execution authority.
