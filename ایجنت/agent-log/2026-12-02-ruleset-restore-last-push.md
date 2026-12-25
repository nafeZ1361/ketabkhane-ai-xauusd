# 2026-12-02 — Ruleset 28492416: require_last_push_approval restored to true

- ROLE: Operator. ACTOR: nafeZ1361.
- CHANGE: `protect-trusted-inspector-source` (28492416) — `require_last_push_approval` false → **true**.
  `required_approving_review_count` stayed 0; dismiss-stale, extra-approval, deletion,
  non_fast_forward, pull_request, conditions, `bypass_actors []`, enforcement active and
  `current_user_can_bypass: never` all unchanged (field-by-field comparison true).
  `updated_at` 2026-12-02T14:34:24.957 → 2026-12-02T15:52:50.122 (+03:30).
- RESPONSE: `PUT /repos/…/rulesets/28492416` → 200. Independent `GET` reports `true`; effective rules on
  `refs/heads/inspector/trusted-20261201` also report `pull_request true 0`.
- PREMISE CORRECTION: the request said "after Phase 6 acceptance", but Phase 6 is **not** accepted — the
  trusted run after the PR #21 merge (`46868200233`) failed in the publisher job on a one-character
  bash defect, so no `acceptance_gate=ACCEPTED` exists. The change was applied anyway because restoring
  a protective control is the safer action; recorded rather than assumed.
- INTERACTION: with `required_approving_review_count` still 0 the review gate remains open; a real gate
  needs that field back at 1 as well. Not changed — the instruction scoped this to one field.
- NOT DONE: no repository files, branches, PRs or workflows modified; nothing merged; Phase 7 not started.
- EVIDENCE: `docs/audit/2026-12-02-ruleset-restore-last-push/{REPORT.md,evidence/}`.
