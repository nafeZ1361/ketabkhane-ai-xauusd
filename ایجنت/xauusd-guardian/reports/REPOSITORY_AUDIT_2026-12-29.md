# Repository Audit — 2026-12-29

## Verdict

**PARTIAL / RELEASE BLOCKED.** The selected Guardian delivery snapshot is structurally present and its recorded Guardian CI run passed, but the repository is not in a state that supports an honest final-delivery or trading-readiness claim. The audit found stale/conflicting handoff documentation, an intentionally fail-closed Phase 12 Inspector gate, unresolved authorization/data prerequisites, parallel unmerged PR work, and incomplete product capabilities. No source-code change or merge is justified by this remote-only inspection.

## Frozen audit target

- Repository: `nafeZ1361/ketabkhane-ai-xauusd`
- Project: `ایجنت/xauusd-guardian/`
- Inspected branch: `delivery/guardian-audit-20261229`
- Exact HEAD: `19a19fde3615b3be49de20bfcbc09e05b2787ecb`
- Protected `main`: `c667cdb5ed3ad2707a6205bb2c672c93f409c00e`
- The Guardian directory on `main` currently exposes only `PHASE6_PLAN.md`; the full implementation is present on the inspected delivery branch. Therefore `main` is not a valid assumption for the current full Guardian source snapshot.
- This report is based on GitHub repository contents, branch/PR metadata, workflow summaries and project documents. No local checkout or local Python 3.11.8 execution was available in this audit session.

## Evidence-backed findings

### F-01 — Stale nested handoff gives the wrong project phase

**Severity: HIGH · Confirmed**

`HANDOFF/00_READ_ME_FIRST.md` still says Phase 3 is in progress, Phase 4+ is not authorized, and the next step is S7. The same branch's `PROJECT_STATE.md` records Phases 0–11 accepted and Phase 12 technical-pass / owner-authorization-blocked; `README.md` also describes Phase 11 accepted and Phase 12 blocked.

Impact: a new agent following the mandatory handoff can stop at an obsolete phase or perform duplicate work. This is a project-control defect, not merely wording.

### F-02 — Phase 12 Inspector status is easy to overstate

**Severity: CRITICAL · Confirmed fail-closed behavior; documentation ambiguity**

At this exact HEAD, `scripts/phase12_gate.py::inspector_pass()` unconditionally returns `False`. The gate adds `INSPECTOR_PASS_MISSING` when evaluating Phase 12. `PHASE12_TRUSTED_INSPECTOR_ATTESTATION_CONTRACT.md` explicitly says the trusted verifier is design-only/not implemented and that candidate-local JSON or a report field is not trusted provenance.

Meanwhile `README.md` says a Trusted Inspector Attestation passed on run `47185810544`. A successful workflow/attestation run is not equivalent to the repository-local gate consuming and verifying a signed bundle. These statements must remain distinct. Do not change the gate to PASS by reading a candidate-controlled boolean, JSON file, environment flag or report field.

### F-03 — Project status is stale relative to the inspected branch

**Severity: HIGH · Confirmed**

`PROJECT_STATE.md` says it was last updated 2026-12-12, although the inspected branch HEAD is a later delivery snapshot and current PR activity includes 2026-12-29 changes. The state file itself also says current-head Trusted Attestation was not rerun. No current-head Phase 12 acceptance is established by the audit.

### F-04 — Root-level project handoff is a different, stale project context

**Severity: HIGH · Confirmed scope collision**

Repository-root `docs/AI_HANDOFF.md`, `AI_MEMORY/01_STATE.md`, `docs/CURRENT_STATE.md`, and `docs/OPEN_ISSUES.md` describe the older Strategy Quant/A2.5 research project and its October 2026 state. They are not reliable status authorities for the nested Guardian project. Repository-root `AGENTS.md` says not to modify outside the nested project without a specific task; these parent files were not changed.

### F-05 — PR work is fragmented and not delivery-integrated

**Severity: HIGH · Confirmed GitHub metadata**

The repository has numerous open, unmerged PRs. Relevant current items include:

- PR #40 — F5 fail-closed remediation; Draft; head `b7672d9f...`; base `fix/guardian-f01-f06-remediation-20261215`. Five current checks were green (Python 3.10, Python 3.12, readiness fixtures, and the reported test workflows). No review threads were returned. No independent trusted Inspector result for this exact F5 head was established in this audit.
- PR #43 — blocked merge state; 897 changed files and 69 commits.
- PR #44 — blocked pending owner decisions; its body records unresolved canonical-gates/hash-pin and statistical-acceptance decisions.
- PR #45 — dirty merge state; depends on PR #44's branch.
- PR #46 — Draft and blocked merge state.

These PRs must be reconciled by ancestry and exact file overlap before any integration. Do not merge or cherry-pick based on titles, branch names, green checks, or approximate SHA references.

### F-06 — CI evidence is narrower than a release acceptance

**Severity: HIGH · Confirmed**

For the inspected delivery HEAD `19a19fde...`, Guardian CI run `50021269743` completed successfully; its job's Tests and Compile steps succeeded. The available job summary did not expose a numeric pytest total, so this report does not claim a test count. This is useful CI evidence, but it is not an independent Inspector verdict, local Python 3.11.8 verification, Phase 12 authorization, market-data validation, or execution permission.

For PR #40 head `b7672d9f...`, the latest observed checks were all successful, including readiness fixtures. They do not substitute for the missing independent F5 trusted inspection and exact-snapshot acceptance.

### F-07 — Product capability gaps remain

**Severity: HIGH · Confirmed by the current gap audit**

The current `GUARDIAN_INTELLIGENCE_GAP_AUDIT.md` records, among other items:

- historical candle similarity retrieval: missing;
- capital allocation: partial, with durable production ledger and owner-approved policy incomplete;
- broker session/calendar validation: actual Aron XAUUSD CFD schedule, holidays and DST still require broker-specific evidence;
- account/capital data contract: synthetic-only; real account financial reads remain prohibited;
- numeric risk policy: not approved;
- historical data: no validated dataset supporting market-based risk ranking;
- decision evidence/learning memory: partial.

These are product-completion gaps, not defects that can be closed by documentation or by passing unit tests.

### F-08 — ML v2 is not a Guardian component

**Severity: HIGH · Confirmed by the recorded 2026-12-12 review**

`docs/ml-v2/REVIEW_2026-12-12.md` records ML v2 as a separate, unmerged research prototype (PR #5), not integrated with Guardian `SignalService`. It documents high-risk issues: unpurged DNN validation, holdout overlap with the reserved evaluation window, unauthenticated joblib deserialization, and a synthetic-data hash that may identify only a path. It also records incorrect baseline construction, silent DNN fallback, empty-input inference failure, inconsistent ensemble confidence, and non-idempotent feedback adaptation.

Do not integrate or load these artifacts operationally. The review is historical and must be refreshed against the current ML branch before any new acceptance claim.

### F-09 — Second Brain remains owner-gated

**Severity: MEDIUM · Confirmed by the recorded review**

The 2026-12-12 review says PR #6 is open Draft/unmerged, schema v0.1 is design-only/not locked, and Layer 1 is not started. No schema lock or implementation permission is inferred from this audit.

### F-10 — Symbol identity documentation conflicts

**Severity: HIGH · Confirmed documentation conflict; runtime outcome not re-tested**

The current Guardian README says the strict resolver returns AMBIGUOUS for four tied symbols and the `spot_metal_usd_v2` amendment is pending approval. `PROJECT_STATE.md` later says B2 was resolved by `xauusd_identity_v3` returning VERIFIED for `XAUUSD.`. The exact current resolver configuration and evidence must be inspected and reconciled; neither statement is promoted to current truth by this report.

## Corrections made in this audit

- Updated `HANDOFF/00_READ_ME_FIRST.md` to stop directing agents to the obsolete Phase 3/S7 work and to make the current Phase 12 blockers and source-of-truth hierarchy explicit.
- Updated `README.md` status wording to distinguish workflow attestation from the repository-local Inspector gate, and to state the audit's exact limits.
- Added this report at `reports/REPOSITORY_AUDIT_2026-12-29.md`.

No runtime source, tests, dependencies, approvals, migrations, thresholds, evidence files, market data, or execution controls were changed. No PR was merged or closed. `main` was not changed.

## Required closure order

1. Reconcile source ancestry and select one canonical delivery branch; map every open PR to integrated / superseded / blocked with exact SHAs and no destructive history operations.
2. Run current-head full Guardian CI and the independent F5 Inspector against the exact PR #40 head; close F5-002 only if the independent result is PASS.
3. Reconcile symbol resolver documentation against current code/config and exact broker evidence; preserve pending owner approval if not proven.
4. Implement a genuine trusted-run attestation verifier outside candidate-controlled inputs, with adversarial negative tests; until then keep `INSPECTOR_PASS_MISSING`.
5. Close A-04, numeric risk policy, and any separate execution grants only through explicit authenticated owner decisions. Until then no account financial reads or execution.
6. Resolve historical dataset/timezone provenance and validate broker session/economics; reference backtest remains blocked if timezone/data proof is incomplete.
7. Complete the missing similarity, capital-ledger, governed ML and learning-memory capabilities with separate tests and independent review.
8. Refresh `PROJECT_STATE.md` only after exact-snapshot evidence exists; do not convert historical PASS into current-head PASS.

## Final disposition

`ENGINEERING_SNAPSHOT_CI_PASS / DELIVERY_NOT_ACCEPTED / PHASE12_BLOCKED`

No DEMO or LIVE execution, MT5 connection, account financial read, order construction/submission, merge to `main`, force-push, dependency installation, evidence mutation, approval mutation, or threshold change was performed.
