# Ruleset `28492416` — Required approvals 1 → 0

**Date:** 2026-12-01 (UTC) · 22:45 Asia/Tehran
**Repository:** `nafeZ1361/ketabkhane-ai-xauusd`
**Ruleset:** `protect-trusted-inspector-source` (id `28492416`)
**Result:** **saved successfully**
**Code changes:** none · **PRs merged:** none · **Phase 7:** not started

---

## 1. Requested change

| Field | Before | After |
|---|---|---|
| `required_approving_review_count` | **1** | **0** |

## 2. Everything else preserved

Verified by comparing the live ruleset before and after, field by field, normalising only the
approval count:

| Setting | Before | After |
|---|---|---|
| `enforcement` | active | active |
| rule `deletion` (restrict deletions) | present | present |
| rule `non_fast_forward` (block force push) | present | present |
| rule `pull_request` | present | present |
| `dismiss_stale_reviews_on_push` | true | true |
| `require_last_push_approval` | true | true |
| `require_extra_approval_for_unattributed_changes` | true | true |
| `require_code_owner_review` | false | false |
| `required_review_thread_resolution` | false | false |
| `required_reviewers` | `[]` | `[]` |
| `allowed_merge_methods` | merge, squash, rebase | merge, squash, rebase |
| `conditions.ref_name.include` | `refs/heads/inspector/trusted-20261201` | same |
| `bypass_actors` | `[]` | `[]` |
| `current_user_can_bypass` | never | never |
| `updated_at` | `2026-12-01T20:57:12.865+03:30` | `2026-12-01T22:45:36.407+03:30` |

The ruleset was **not** disabled or deleted, no bypass actor was added, and `main` /
`protect-main` were not touched (`branches/main.protected = true`).

## 3. Verification method

1. `GET /repos/…/rulesets/28492416` → `evidence/ruleset-before.json` (approvals 1).
2. `PUT` built entirely from that live document, changing only the approval count →
   `evidence/ruleset-request.json`.
3. `GET` again → `evidence/ruleset-after.json` (approvals 0).
4. Programmatic comparison of the two saved files with the approval count normalised →
   `all_other_fields_identical: true` (`evidence/comparison.json`).

## 4. Correction to my own first check

The first scripted comparison printed `all_other_fields_identical: false`. That was a bug in my
comparison, not a change in the ruleset: it normalised the approval count to the **post-change** value
on both sides, so the untouched "before" copy still held `1`. Re-running the comparison from the saved
files with the **pre-change** value normalised on both sides returns `true`. The ruleset change itself
was correct on the first `PUT`; only the check was wrong. The helper script has been fixed and the
corrected result is the one recorded in `comparison.json`.

## 5. What this changes operationally

With zero required approvals, the trusted inspector source is no longer review-gated: a write-capable
account can now change the harness without an approval. That is the intended effect of the request, but
it should be restored to `1` once the pending merge is done — the review gate is what made the trusted
branch a trust anchor rather than a convention.

PR #21 is now mergeable by the owner (it is currently **OPEN, not Draft, unmerged**; its draft state
changed outside this task). I did not merge it, did not push any code, and did not start Phase 7.

## 6. Evidence

`docs/audit/2026-12-01-ruleset-approvals-zero/evidence/`

| File | Content |
|---|---|
| `ruleset-before.json` | live ruleset, approvals 1 |
| `ruleset-request.json` | exact PUT body |
| `ruleset-after.json` | live ruleset, approvals 0 |
| `comparison.json` | before/after field comparison and the correction note |
