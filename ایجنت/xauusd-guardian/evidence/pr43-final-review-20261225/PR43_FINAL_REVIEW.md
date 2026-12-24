# PR #43 — Full-Diff Review and R43-02 Finalization

**Review date:** 2026-12-25  
**Reviewed code SHA:** 5cce12770bfc7e04e170e83ff79214e04f9c1e5f  
**Repository:** nafeZ1361/ketabkhane-ai-xauusd  
**PR:** #43 — codex/guardian-ledger-integrity-20261211 → main

## Executive verdict

**Engineering remediation on the reviewed code SHA: PASS. PR acceptance / merge readiness: BLOCKED. Independent acceptance: INDEPENDENCE_NOT_ESTABLISHED.**

R43-02 is remediated with an additive audit-payload migration and exact-SHA tests. R43-01 remains open because D-021 requires an explicit owner decision. The broader PR is not merge-ready: it mixes Guardian and root research scopes, contains local Windows profile-path disclosures, and has not received a valid independent inspection or required human approval.

## PR snapshot

- PR #43: OPEN, not merged, mergeable_state=BLOCKED.
- Base main SHA: c667cdb5ed3ad2707a6205bb2c672c93f409c00e.
- Source branch: codex/guardian-ledger-integrity-20261211.
- Reviewed code SHA: 5cce12770bfc7e04e170e83ff79214e04f9c1e5f.
- Diff at review: 888 files, 865 added / 23 modified, +129,341 / -74, 54 commits.
- Review threads: 10 resolved, 1 open (R43-01).
- Approving reviews: 0. No merge or main-branch change.

## Exact-SHA CI

| Layer | Result | Environment / evidence |
|---|---|---|
| Guardian CI | PASS | Windows runner, Python 3.11.9; 402 tests and compileall; run 51670937417 |
| Root CI, Python 3.10 | PASS | Python 3.10.22; 133 passed; 94.95% coverage; run 51670937392 |
| Root CI, Python 3.12 | PASS | Python 3.12.16; 133 passed; 94.95% coverage; run 51670937392 |
| Drift Sentinel | PASS | run 51670937423 |

The Windows runner used Python 3.11.9, not the user's required local Python 3.11.8. The CI result is not a run on the user's Windows machine or MT5 terminal.

## R43-02 — completed

D-064 pre-registered the additive schema before implementation. Migration 0004_bar_revision_payloads.sql creates a companion table keyed to the exact bar_revisions identity, with a composite foreign key. New initial/revised revision identities store spread_points and real_volume as CAPTURED in the same SQLite transaction as their revision rows.

Existing revision rows are marked LEGACY_UNKNOWN with NULL payload fields. The previous schema and digest did not retain these values; backfilling zeros or inferring old values would fabricate history. The reverse script only drops the new companion table and is emitted for human review, never executed automatically. Tests cover legacy migration, idempotency, new/revised payloads, repeated historical digests, foreign-key integrity, and reversal preserving bars and bar_revisions.

The R43-02 thread is resolved. This does not claim that unrecoverable legacy payloads have been reconstructed.

## R43-01 — owner decision still required

The research_edge.py dependency boundary remains governed by D-021 and Guardian AGENTS.md. No pandas/scikit-learn dependency was added and no harness relocation was performed. R43-01 remains OPEN until the owner explicitly approves a scope/dependency decision.

## Full-diff inventory and review coverage

All 9 GitHub file-list pages were retrieved: 888/888 paths inventoried. Distribution includes 390 docs/audit files, 22 docs/evidence files, 81 docs/agent-log files, 81 mirrored ایجنت/agent-log files, and 284 files under ایجنت/xauusd-guardian. The 81 existing mirrored log pairs have matching Git blob SHAs.

All available PR diff hunks were scanned for credential/private-key patterns, MT5 trade API calls, account-field access, network/process primitives, and local path disclosures. Targeted manual review covered the R43 remediation paths, migration/reversal system, MT5 adapter boundary, and selected historical audit verdicts. The 390 historical audit files were not individually semantically re-reviewed; therefore this is a comprehensive inventory and targeted technical review, not a complete independent review of every historical document. The separate Codex review bot completed on exact SHA 5cce127 and reported no major issues; R43-01 remains the only unresolved finding. This bot review does not satisfy AI_WORK_PROTOCOL.md §9 independent-inspector attestation.

Selected historical audit reports contain BLOCKED or INDEPENDENCE_NOT_ESTABLISHED outcomes and refer to earlier SHAs. They are not acceptance evidence for the current 5cce127 code snapshot. PROJECT_STATE.md now distinguishes the D-062 branch history from this PR candidate.

## Scope blocker — mixed projects

PR #43 is not a Guardian-only diff. It includes root research files under src/xauusd_research, root scripts/tests/validation, root audit/docs, AI_MEMORY, and vault. Guardian AGENTS.md explicitly states that the root research system is a separate project and that Guardian changes must not alter it. No root research code was changed in this review. The owner must decide whether to split/re-scope this repository-transfer PR before merge. Do not merge this mixed-scope PR as a Guardian-only change.

## Public-disclosure blocker

A scan found local Windows user-profile paths in **52 diff hunks across 25 files**. The actual path is intentionally not repeated here. Existing historical evidence was not rewritten. The owner must decide whether these disclosures are acceptable for a public repository or require a separately authorized redaction/splitting plan.

## Security boundary scan

- No order_send() or order_check() calls were found in production source patches.
- No private-key or credential-pattern matches were found in available diff hunks.
- Two account_info() calls were inspected; the adapter reads identity metadata only. No balance/equity/margin/profit property reads were found in the MT5 adapter.
- MetaTrader5 is dynamically imported only inside adapter modules.
- The scan does not authorize or perform an MT5 connection, account read, or order action.

## Adjacent live-data readiness — PR #42

PR #42 remains OPEN / BLOCKED at head 86d7f021acb01b5de13e04f616a0d23b7eedc7d8 and adds only broker-diagnostics-windows.zip. Its Python 3.10 and 3.12 CI jobs each report 118 passed / 2 failed. Both failures are the A4 tests requiring missing data/sample_300k.tsv. This is a synthetic fixture/CI setup failure, not a market-data result.

No Windows 10 / user Python 3.11.8 diagnostic run or actual MT5 session was performed. Broker server/timezone/DST, symbol availability, latest tick, freshness, and market-data quality remain NOT_VERIFIED. LIVE_DATA_READINESS=BLOCKED.

## Remaining blockers

1. Owner decision for R43-01 under D-021.
2. Owner decision on mixed Guardian/root-research scope for PR #43.
3. Owner review of local Windows profile-path disclosure before public merge.
4. Complete semantic review of the 390 historical audit documents, or explicitly scope them as a separate historical transfer.
5. Eligible independent inspector satisfying AI_WORK_PROTOCOL.md §9: separate identity/context, fresh environment, read-only frozen snapshot, independently reproduced manifest hashes, sealed verdict before reading developer conclusions.
6. Required human approval. Do not self-approve or merge.
7. Actual Windows 10 / Python 3.11.8 read-only diagnostics run with the user's already-open MT5 terminal; timezone/DST must be evidenced independently, never inferred from tick timestamps.

## Safety disposition

- main unchanged; PR #43 not merged.
- No dependency installation or lockfile expansion.
- No MT5 connection, account financial read, order API, DEMO execution, or REAL execution.
- REFERENCE_BACKTEST=BLOCKED.
- EXECUTION_AUTHORITY=NONE; DEMO_EXECUTION_AUTHORITY=NONE; REAL_EXECUTION_AUTHORITY=NONE.
- Project acceptance gates remain 0/10 ACCEPTED; G9 remains BLOCKED.

**Final status:** R43-02 engineering remediation delivered. PR #43 and live-data readiness remain BLOCKED by the items above.


## Current PR snapshot recheck — 2026-12-25 (evidence refresh)

- Latest PR #43 head after evidence-only commit: `c9a532851a813990a3549bb41da1bce070a66dd4`; code-validation SHA: `e478052b01439a7576006a78c1742e497ca9f70c`; base: `c667cdb5ed3ad2707a6205bb2c672c93f409c00e`; branch: `codex/guardian-ledger-integrity-20261211`.
- PR state: OPEN, not merged; 893 changed files and 61 commits at this recheck. This count is the current GitHub PR metadata, not a claim that the historical 888-file semantic review has been repeated for every newly added evidence file.
- Code-validation SHA checks were all green on the pre-documentation head. On the latest evidence-only head, Guardian CI run `51673175517`; root Test & Evidence Gate run `51673175433` (Python 3.10 and 3.12 checks); Governance Drift Sentinel run `51673175408`. Guardian CI run `51675861368` and Drift Sentinel run `51675861339` have completed successfully; root Test & Evidence Gate run `51675861392` completed successfully for Python 3.10 and 3.12.
- Review threads: 10 RESOLVED, 1 OPEN / non-outdated. The sole open thread is R43-01 at `ایجنت/xauusd-guardian/scripts/research_edge.py`, anchored to this head.
- R43-01 remains an owner decision, not a test failure: D-021 excludes the research harness from Guardian Phase 3 acceptance; AGENTS.md forbids adding pandas/numpy without written human approval. No dependency was added and no relocation was made. Research tests remain NOT_RUN/out_of_scope. This report does not silently treat the finding as fixed.
- The current green CI does not remove the remaining merge blockers: mixed Guardian/root-research PR scope, local Windows path disclosures, incomplete semantic review of historical audit documents, independent-inspector requirement, and required human approval.
- Safety remains unchanged: main untouched; PR unmerged; REFERENCE_BACKTEST=BLOCKED; EXECUTION_AUTHORITY=NONE; DEMO_EXECUTION_AUTHORITY=NONE; REAL_EXECUTION_AUTHORITY=NONE.
