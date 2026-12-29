# Repository Audit — 2026-12-29

## Verdict

**PARTIAL / RELEASE BLOCKED.** The selected Guardian delivery snapshot is structurally present and its code snapshot has a successful Guardian CI run, but the repository is not in a state that supports an honest final-delivery or trading-readiness claim. The audit found stale handoff documentation, an intentionally fail-closed Phase 12 Inspector gate, unresolved authorization/data prerequisites, fragmented and divergent PR histories, and incomplete product capabilities. No source-code change or merge is justified by this remote-only inspection.

## Frozen audit target

- Repository: `nafeZ1361/ketabkhane-ai-xauusd`
- Project: `ایجنت/xauusd-guardian/`
- Inspected code snapshot: branch `delivery/guardian-audit-20261229`, HEAD `19a19fde3615b3be49de20bfcbc09e05b2787ecb`
- Documentation correction commits: `1a3704809ae0c5cfee35806d0088e64fa2e52b6c`, `400d79b539a4b4cd326a6f078ff216e11275a4e4`
- Mirrored audit-log commit: `0b88c9533cde9bb40ac8a4d33f51d97dc00e944e`
- Current branch head at report update: `0b88c9533cde9bb40ac8a4d33f51d97dc00e944e`
- Protected `main`: `c667cdb5ed3ad2707a6205bb2c672c93f409c00e`
- This is a remote GitHub audit. No local checkout or local Python 3.11.8 run was available.

## Evidence-backed findings

### F-01 — Stale nested handoff gives the wrong project phase

**Severity: HIGH · Confirmed · Documentation corrected**

The previous `HANDOFF/00_READ_ME_FIRST.md` said Phase 3 was in progress, Phase 4+ was not authorized, and the next step was S7. The same branch's `PROJECT_STATE.md` records Phases 0–11 accepted and Phase 12 technical-pass / owner-authorization-blocked.

The handoff has been rewritten to reflect the current historical acceptance boundaries and live blockers.

### F-02 — Phase 12 Inspector status is easy to overstate

**Severity: CRITICAL · Confirmed fail-closed behavior**

At the inspected code HEAD, `scripts/phase12_gate.py::inspector_pass()` unconditionally returns `False`. The gate adds `INSPECTOR_PASS_MISSING` when evaluating Phase 12. `PHASE12_TRUSTED_INSPECTOR_ATTESTATION_CONTRACT.md` explicitly says the trusted verifier is design-only/not implemented and that candidate-local JSON or a report field is not trusted provenance.

The README now distinguishes a historical successful workflow/attestation run from the repository-local gate consuming and verifying a signed bundle. Do not change the gate to PASS by reading candidate-controlled booleans, JSON, environment flags or report fields.

### F-03 — Project status is stale relative to the inspected branch

**Severity: HIGH · Confirmed**

`PROJECT_STATE.md` says it was last updated 2026-12-12, although the inspected branch HEAD is a later delivery snapshot and current PR activity includes 2026-12-29 changes. It also says current-head Trusted Attestation was not rerun. No current-head Phase 12 acceptance is established. The authoritative state file was not rewritten without exact-snapshot acceptance evidence.

### F-04 — Root-level project handoff is a different, stale project context

**Severity: HIGH · Confirmed scope collision**

Repository-root `docs/AI_HANDOFF.md`, `AI_MEMORY/01_STATE.md`, `docs/CURRENT_STATE.md`, and `docs/OPEN_ISSUES.md` describe the older Strategy Quant/A2.5 research project and its October 2026 state. They are not reliable status authorities for nested Guardian. Root-level `AGENTS.md` says not to modify outside the nested project without a specific task; these parent files were not changed.

### F-05 — PR work is fragmented and branches have material ancestry divergence

**Severity: CRITICAL · Confirmed by GitHub compare**

Relevant PRs remain open/unmerged:

- PR #40 — F5 fail-closed remediation; Draft; head `b7672d9f...`; base `fix/guardian-f01-f06-remediation-20261215`. Five current checks were green, including readiness fixtures. No review threads were returned. Exact-head independent trusted F5 inspection was not established.
- PR #43 — blocked merge state; 897 changed files and 69 commits.
- PR #44 — blocked pending owner decisions.
- PR #45 — dirty merge state; based on PR #44's branch.
- PR #46 — Draft and blocked merge state.

Exact ancestry comparisons:

| Compare (base → head) | Result | Meaning |
|---|---|---|
| `main` → `delivery/guardian-audit-20261229` | delivery ahead 1093, behind 1; diverged | main contains only one unique added Guardian file, `PHASE6_PLAN.md`; not the complete source line |
| `integration/mission23-unified-20261229` → delivery | delivery ahead 3, behind 0 | unified mission branch is an ancestor of delivery |
| delivery → PR #40 head | delivery ahead 2, PR #40 ahead 3; diverged | only three changed files in comparison, including `kill_switch.py`, its unit tests and `DECISIONS_LOG.md`; F5 behavior is not yet reconciled into delivery |
| `integration/pr44-pr46-delivery-20261227` → delivery | delivery ahead 43, behind 1090; diverged | separate integration line, not a clean continuation |
| `integration/mission23-build-20261229` → delivery | delivery ahead 44, behind 1093; diverged | separate build line with 85 changed files in the comparison |
| PR #44 branch → PR #45 head | PR #45 ahead 40, behind 33; diverged | 58 changed files; dirty merge state is consistent with real branch divergence |

Do not merge, cherry-pick or close these PRs based on titles, branch names, green checks or approximate SHA references. Reconcile exact commits and file-level behavior first. The three-file PR #40 delta touches the safety-critical kill switch and tests; it must receive independent inspection before any integration decision.

### F-06 — CI evidence is narrower than a release acceptance

**Severity: HIGH · Confirmed**

For inspected code HEAD `19a19fde...`, Guardian CI run `50021269743` completed successfully; Tests and Compile steps succeeded. No numeric pytest total was available in that run summary, so no count is claimed.

For documentation commit `1a370480...`, Guardian CI run `52571770622` completed successfully. Its job log confirms Windows CPython 3.11.8, the full pytest command reached 100%, and compileall succeeded. The quiet log did not provide a numeric test total. Later documentation-only commits `400d79b...` and `0b88c95...` were not yet verified by a completed workflow at the time of this report update; run `52572056200` for `400d79b...` was still in progress. This is not an exact-current-HEAD test PASS, independent Inspector verdict, scientific validation, market-data validation, or execution permission.

### F-07 — Product capability gaps remain

**Severity: HIGH · Confirmed by the current gap audit**

- Historical candle similarity retrieval: missing.
- Capital allocation: partial; durable production ledger and owner-approved policy incomplete.
- Broker session/calendar validation: actual Aron XAUUSD CFD schedule, holidays and DST need broker-specific evidence.
- Account/capital contract: synthetic-only; real account financial reads remain prohibited.
- Numeric risk policy: not approved.
- No validated historical dataset supports market-based risk ranking.
- Decision evidence/learning memory: partial.

These are product-completion gaps, not defects that can be closed by documentation or passing unit tests.

### F-08 — ML v2 is not a Guardian component

**Severity: HIGH · Confirmed by the recorded 2026-12-12 review**

ML v2 is a separate, unmerged research prototype (PR #5), not integrated with Guardian `SignalService`. The recorded review lists unpurged DNN validation, holdout overlap with the reserved evaluation window, unauthenticated joblib deserialization, weak synthetic-data hashing, incorrect baseline construction, silent DNN fallback, empty-input inference failure, inconsistent ensemble confidence, and non-idempotent feedback adaptation.

Do not integrate or load these artifacts operationally. Refresh the review against the current ML branch before any new acceptance claim.

### F-09 — Second Brain remains owner-gated

**Severity: MEDIUM · Confirmed by the recorded review**

PR #6 is open Draft/unmerged; schema v0.1 is design-only/not locked, and Layer 1 is not started. No schema lock or implementation permission is inferred.

### F-10 — Historical symbol-resolution warning remained in README

**Severity: HIGH · Confirmed documentation defect · Corrected**

The previous README described the old `xauusd_strict_v1` four-way scoring tie and called `spot_metal_usd_v2` pending approval. Current `configs/config.toml` selects `xauusd_identity_v3`, with exact `XAUUSD.` identity and metadata corroboration. Resolver source documents v3 as production path, and `DECISIONS_LOG.md` records D-003 as accepted and implemented. README now states the actual configured policy.

Configuration/code/decision alignment was verified; no fresh broker probe was run, so a current broker runtime result is **NOT_VERIFIED**.

### F-11 — Mirrored agent logs were in parity

**Severity: LOW · Verified**

Before this audit entry, the existing `docs/agent-log/` and `ایجنت/agent-log/` listings had matching file names and matching Git blob SHAs. The new `2026-12-29-guardian-repository-audit.md` was added to both locations. Post-commit retrieval confirmed identical blob SHA-256 identifiers for the two copies: `94bdaebe354d474b2815e9c70a508b1752fefaba`.

## Corrections made

- Updated `HANDOFF/00_READ_ME_FIRST.md` to remove obsolete Phase 3/S7 instructions and state current blockers.
- Updated `README.md` to distinguish workflow attestation from the local Inspector gate, correct the configured symbol policy, and state remaining blockers.
- Added this report at `reports/REPOSITORY_AUDIT_2026-12-29.md`.
- Added identical audit-session logs to `docs/agent-log/` and `ایجنت/agent-log/`.

No runtime source, tests, dependencies, approvals, migrations, thresholds, existing evidence files, market data or execution controls were changed. No PR was merged or closed. `main` was not changed.

## Required closure order

1. Freeze a canonical delivery source line using exact ancestry. `delivery/guardian-audit-20261229` contains `integration/mission23-unified-20261229` plus three commits, but the final canonical selection still needs file-level verification.
2. Independently inspect exact PR #40 F5 head and reconcile the three-file kill-switch delta before integrating it.
3. Reconcile PR #43–#46 ancestry and overlapping changes; do not merge parallel branches blindly.
4. Implement a genuine trusted-run attestation verifier outside candidate-controlled inputs with adversarial negative tests; until then keep `INSPECTOR_PASS_MISSING`.
5. Close A-04, numeric risk policy and any separate execution grants only through explicit authenticated owner decisions. Until then no account financial reads or execution.
6. Resolve historical dataset/timezone provenance and validate broker session/economics; reference backtest remains blocked if proof is incomplete.
7. Complete missing similarity, capital-ledger, governed ML and learning-memory capabilities with separate tests and independent review.
8. Refresh `PROJECT_STATE.md` only after exact-snapshot evidence exists; do not convert historical PASS into current-head PASS.

## Final disposition

`PARTIAL / DELIVERY_NOT_ACCEPTED / PHASE12_BLOCKED`

No DEMO or LIVE execution, MT5 connection, account financial read, order construction/submission, merge to `main`, force-push, dependency installation, evidence mutation, approval mutation or threshold change was performed.
