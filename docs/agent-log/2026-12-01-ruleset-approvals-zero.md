# 2026-12-01 — Ruleset 28492416: required approvals 1 → 0

- ROLE: Operator. ACTOR: nafeZ1361.
- CHANGE: protect-trusted-inspector-source (28492416) required_approving_review_count 1 → 0.
  Everything else preserved: deletion, non_fast_forward, pull_request (dismiss stale, last-push
  approval, extra-approval), conditions, bypass_actors [], enforcement active, can_bypass never.
  updated_at 2026-12-01T20:57:12.865+03:30 → 2026-12-01T22:45:36.407+03:30.
- VERIFY: independent GET before/after compared field by field with only the approval count
  normalised → all_other_fields_identical true. main untouched (protected true).
- CORRECTION: the first scripted comparison normalised the count to the post-change value on both
  sides and therefore reported false; the re-run from saved files with the pre-change value returns
  true. Helper fixed.
- NOT DONE: no code change, no merge, no ruleset disable, no bypass actor, Phase 7 not started.
  PR #19/#20 Draft; PR #21 OPEN and no longer Draft (changed outside this task), unmerged.
- EFFECT: trusted source is no longer review-gated; restore to 1 after the pending merge.
- EVIDENCE: docs/audit/2026-12-01-ruleset-approvals-zero/{REPORT.md,evidence/}.