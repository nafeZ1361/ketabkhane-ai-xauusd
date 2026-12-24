# 2026-12-01 — Trusted-source ruleset change and PR #21 security review

- ROLE: Operator (ruleset change) and Reviewer (PR #21). ACTOR: `nafeZ1361`.
- SCOPE: Allowed — change only `protect-trusted-inspector-source` approvals 1 → 0, verify permissions,
  review PR #21, re-run the trusted inspector, post evidence. Forbidden and honoured — touching
  `protect-main` or `main`, merging any PR, editing candidate code, MT5/broker/account/order,
  LIVE/DEMO, destructive Git, fabricating review or approval.
- RULESET: `28492416` `protect-trusted-inspector-source` — `required_approving_review_count` 1 → **0**;
  deletion, non-fast-forward, dismiss-stale, last-push approval, extra-approval and empty bypass all
  preserved; enforcement still active; `current_user_can_bypass: never`. Verified by an independent
  GET and a normalised field-by-field comparison (only the count differs).
  `protect-main` (`28492411`) and the pre-existing `main` ruleset (`28491450`) untouched;
  `rules/branches/main` still deletion + non-fast-forward + pull_request; `branches/main.protected`.
- PERMISSIONS: admin, rulesets read/write, PR read/write, contents read/write, actions/run read,
  checks read, artifact read — all evidenced by executed operations. Token scopes: gist, read:org,
  repo, workflow. Nothing missing.
- REVIEW PR #21 (`c37bc065…`, base `inspector/trusted-20261201`): **BLOCK**. It sets
  `identity_verified` from runner environment variables produced by the same run (self-attestation),
  and deletes the human-review blocker, which together would emit `ACCEPTED` / `PASS`. Frozen plan
  criterion 11 requires an independent read-only Inspector PASS, not self-asserted metadata. Its CI
  is also red: run `46696884085`, `test (3.10)` and `test (3.12)` fail with
  `SchemaError: input file not found: data/sample_300k.tsv` (2 failed, 118 passed).
- TESTS: trusted run `46700178249` (dispatch from `inspector/trusted-20261201`) → success;
  technical PASS 10/10; focused 21, full 570, compileall 0; M4/M5/M9 killed; manifest `9263b53e…`
  and archive `eea489…` unchanged; `trusted_workflow_source: PROTECTED_REF_MATCHED`;
  `identity_verified: false`; `acceptance_gate: NOT_ESTABLISHED`.
- VERDICT: ruleset change **SUCCESS**; PR #21 **BLOCK**; Phase 6 **`NOT_ESTABLISHED`**; Phase 7 **not
  authorized**. PRs #19, #20, #21 remain Draft and unmerged; `main` unchanged.
- EVIDENCE: `docs/audit/2026-12-01-phase6-pr21-review/REPORT.md` and `evidence/`;
  PR #21 comment `#issuecomment-7319018166`.
- REMAINING: restore approvals to 1 before merging any harness change; add an independent reviewer;
  have a separate principal execute or countersign inspection; do not merge PR #21 as written.
