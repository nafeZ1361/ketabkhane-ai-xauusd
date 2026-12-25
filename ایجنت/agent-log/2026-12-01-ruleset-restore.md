# 2026-12-01 — Restore trusted-inspector ruleset approval count to 1

- ROLE: Operator (security restoration). ACTOR: `nafeZ1361`.
- SCOPE: Allowed — change only `protect-trusted-inspector-source` (28492416) approvals 0 → 1, verify,
  report. Forbidden and honoured — touching `protect-main`, the `main` ruleset or `main`; bypass actors;
  disabling enforcement; merging any PR.
- CHANGE: `28492416` `required_approving_review_count` **0 → 1**. Every other field preserved:
  deletion, non_fast_forward, pull_request (dismiss stale, last-push approval, extra-approval),
  conditions, `bypass_actors: []`, `enforcement: active`, `current_user_can_bypass: never`.
  `updated_at` moved from `2026-12-01T20:34:06.148+03:30` to `2026-12-01T20:57:12.865+03:30`.
- VERIFICATION: independent GET before and after, compared field by field excluding only the approval
  count — identical. The restored configuration also matches the original pre-change snapshot from
  2026-12-01 exactly. `main`: `protected: true`, rules still deletion + non_fast_forward + pull_request.
- DISCLOSURE: the helper first printed `approvals_before 1`; that was a reference-aliasing bug in the
  script (the PUT body shared nested objects with the parsed "before" document). The archived snapshots
  were written before the mutation and correctly show 0 → 1; the comparison was redone from those
  immutable files. Helper fixed with `copy.deepcopy`.
- PRs: #19, #20, #21 all OPEN, Draft, unmerged; nothing merged.
- EFFECT: the trusted source is review-gated again; with a single collaborator it is effectively frozen
  until a second reviewer with write access is added.
- EVIDENCE: `docs/audit/2026-12-02-phase6-ruleset-restore/REPORT.md`;
  `evidence/ruleset-28492416-{pre-restore,restore-request,post-restore}.json`.
