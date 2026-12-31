# 00 — READ ME FIRST (Guardian handoff)

Last reconciled: 2026-12-29. This handoff is a navigation aid; it does not override evidence or owner decisions.

## Project identity

- Repository: `nafeZ1361/ketabkhane-ai-xauusd`
- Guardian project: `ایجنت/xauusd-guardian/`
- Project backup and history: `ایجنت/` in the same repository.
- Inspected code snapshot: branch `delivery/guardian-audit-20261229`, HEAD `19a19fde3615b3be49de20bfcbc09e05b2787ecb`.
- Protected `main` is `c667cdb5ed3ad2707a6205bb2c672c93f409c00e` and does not currently contain the full Guardian implementation. Do not treat main as the canonical complete Guardian snapshot.

## Current verified disposition

- Phases 0–11 are recorded as accepted in `PROJECT_STATE.md`; those acceptances apply to their stated historical snapshots, not automatically to every later branch.
- Phase 12 is recorded as technical PASS on a historical candidate, but owner authorization and market-data ranking remain blocked.
- A-04 account-data authorization is NOT GRANTED. Account Balance/Equity/profit/margin reads remain prohibited.
- Numeric hybrid risk policy is NOT APPROVED.
- `scripts/phase12_gate.py::inspector_pass()` intentionally returns `False` at the inspected code snapshot. The trusted attestation verifier is documented as design-only/not implemented. `INSPECTOR_PASS_MISSING` must remain a blocker.
- DEMO execution is NOT AUTHORIZED. LIVE and CONTEST remain FORBIDDEN. `EXECUTION_AUTHORITY = NONE`.
- No profitability, strategy acceptance, validated historical dataset, or market-based risk ranking is claimed by this handoff.

## Mandatory reading order before implementation

1. `AGENTS.md` and repository-root `AGENTS.md`.
2. `PROJECT_STATE.md` and append-only `DECISIONS_LOG.md`.
3. `GUARDIAN_INTELLIGENCE_TARGET.md` and `GUARDIAN_INTELLIGENCE_GAP_AUDIT.md`.
4. `PHASE12_TRUSTED_INSPECTOR_ATTESTATION_CONTRACT.md` for the Inspector gate.
5. The specific phase plan, tests and evidence for the task being changed.

Older `HANDOFF/01_STATE_SNAPSHOT.md` and earlier handoff reports are historical snapshots. Do not follow their Phase 3/S7 next-step instructions as current work direction.

## Known delivery blockers

- The delivery branch and the protected main branch are materially different. Open PRs #40 and #43–#46 are not a single accepted integration chain; inspect ancestry, exact heads, base refs and changed-file overlap before proposing integration.
- PR #40 F5 remediation has green observed CI checks, but independent trusted F5 inspection for its exact head was not established in the 2026-12-29 audit.
- The current Inspector gate is intentionally fail-closed until a trusted provenance verifier exists.
- Historical similarity retrieval is missing; capital allocation is partial; broker-specific session/DST evidence and validated historical data are incomplete.
- ML v2 (PR #5) is a separate research prototype, not an accepted Guardian component. Second Brain PR #6 remains design-only/owner-gated.
- Current `configs/config.toml` selects `xauusd_identity_v3` with exact `XAUUSD.` identity and metadata checks. A fresh broker probe was not run in this audit.

See `reports/REPOSITORY_AUDIT_2026-12-29.md` for the exact findings and closure order.

## Hard safety rules

- No MT5 connection or account financial reads.
- No order construction, order submission, position operations, DEMO or LIVE execution.
- Never add a LIVE mode, override or bypass.
- Preserve fail-closed behavior, approvals, evidence, applied migrations and Git history.
- No dependency additions without explicit written approval.
- Never edit existing evidence files; add new evidence only after a real run.
- Do not weaken, delete, skip or xfail tests to obtain a green result.
- No merge to `main`, force-push, reset, clean, stash or history rewrite as part of routine remediation.
- A green CI run is not an independent Inspector PASS, scientific validation, profitability evidence or execution authorization.

## Verification discipline

Run only in the approved project environment (Python 3.11.8 as specified by project policy). Record exact branch, HEAD, dirty state, command, exit code, test count, skips, environment and evidence digest. A CI result applies only to the exact SHA it tested. If local execution is unavailable, state NOT_VERIFIED; do not infer success.

## Next work

Start with canonical branch/PR ancestry reconciliation and the exact-head F5 independent inspection. Finish one verifiable deliverable before starting unrelated work. If the required evidence or owner decision is absent, record BLOCKED and proceed only with independent, authorized work.
