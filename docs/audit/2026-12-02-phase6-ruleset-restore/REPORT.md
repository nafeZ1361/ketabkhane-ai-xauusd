# Ruleset restoration — `protect-trusted-inspector-source` (28492416)

**Date:** 2026-12-01 (UTC) · 20:57 Asia/Tehran
**Repository:** `nafeZ1361/ketabkhane-ai-xauusd`
**Result:** **SUCCESS** — `required_approving_review_count` restored **0 → 1**, nothing else changed
**PRs:** #19, #20, #21 remain OPEN, Draft, unmerged; nothing merged

---

## 1. Before / after

| Field | Before | After |
|---|---|---|
| `required_approving_review_count` | **0** | **1** |
| `dismiss_stale_reviews_on_push` | true | true |
| `require_last_push_approval` | true | true |
| `require_extra_approval_for_unattributed_changes` | true | true |
| `require_code_owner_review` | false | false |
| `required_review_thread_resolution` | false | false |
| `required_reviewers` | `[]` | `[]` |
| `allowed_merge_methods` | merge, squash, rebase | merge, squash, rebase |
| rule `deletion` | present | present |
| rule `non_fast_forward` | present | present |
| rule `pull_request` | present | present |
| `enforcement` | active | active |
| `bypass_actors` | `[]` | `[]` |
| `current_user_can_bypass` | never | never |
| `conditions.ref_name.include` | `refs/heads/inspector/trusted-20261201` | same |
| `updated_at` | `2026-12-01T20:34:06.148+03:30` | `2026-12-01T20:57:12.865+03:30` |

Verified by comparing the two saved API snapshots field by field, ignoring only the approval count:
**every other field is identical**. The resulting configuration is also **identical to the original
pre-change snapshot** taken on 2026-12-01 before the temporary change — so the ruleset is byte-for-byte
back to its original shape.

## 2. How it was verified

1. `GET /repos/…/rulesets/28492416` before the write → snapshot
   `evidence/ruleset-28492416-pre-restore.json` (approvals **0**).
2. `PUT /repos/…/rulesets/28492416` with a body built entirely from the live ruleset, changing only the
   approval count → body archived as `evidence/ruleset-28492416-restore-request.json`.
3. `GET` again after the write → `evidence/ruleset-28492416-post-restore.json` (approvals **1**).
4. Field-by-field comparison of the two snapshots (count excluded) → identical.

## 3. Disclosure — a flaw in my own first check

My helper script printed `approvals_before 1`, which was **wrong**. Its `normalise()` returned
references into the parsed document, so building the PUT body mutated the in-memory "before" object
before it was printed. The archived snapshots were written before that mutation and are correct:
**0 before, 1 after**. I re-ran the comparison from the immutable files, and that is what the table
above reports. The helper has been fixed (`copy.deepcopy`) so a re-run cannot repeat the mistake.

This is recorded rather than quietly corrected because a wrong "before" number in a security report is
worse than the extra paragraph.

## 4. What was not touched

- `protect-main` (`28492411`) — unchanged.
- The pre-existing `main` ruleset (`28491450`) — unchanged.
- `main` itself — no push, no commit, no change; `branches/main.protected = true` and the effective
  rules still read `deletion`, `non_fast_forward`, `pull_request`.
- No bypass actor was created; enforcement was never disabled.

## 5. Consequence of the restoration

With one required approval and exactly one collaborator (`nafeZ1361`), the trusted source branch is
**review-gated again and effectively frozen**: no further change to the trusted inspector can be merged
until a second reviewer with write access exists. That is the intended security posture; it also means
any future harness change needs that reviewer.

## 6. PR status at the time of this record

| PR | State | Draft | Merged |
|---|---|---|---|
| #19 | OPEN | yes | no |
| #20 | OPEN | yes | no |
| #21 | OPEN | yes | no |

## 7. Evidence

`docs/audit/2026-12-02-phase6-ruleset-restore/evidence/`

| File | Content |
|---|---|
| `ruleset-28492416-pre-restore.json` | live ruleset before the write (approvals 0) |
| `ruleset-28492416-restore-request.json` | exact PUT body sent |
| `ruleset-28492416-post-restore.json` | live ruleset after the write (approvals 1) |
