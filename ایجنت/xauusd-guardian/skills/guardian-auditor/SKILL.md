---
name: guardian-auditor
description: Read-only audit and status reporting for the XAUUSD Guardian repository. Use for project status, PR/CI reconciliation, evidence verification, phase acceptance checks, stop-rule review, or a low-token handoff. Never connects to MT5, never reads account data, never builds or sends orders, never merges or pushes.
---

# Guardian Auditor

## What it does

Turns the Guardian repository into a small, verifiable status package: what is accepted on which SHA,
what is unverified, what is blocked, and what the next permitted step is. It reports; it does not
approve.

## When to use

- "What is the real status of the project / phase / PR?"
- "Is this evidence or CI claim valid for this exact SHA?"
- "What changed, what is still open, and what may I do next without an owner decision?"
- Before writing any phase report, plan, or PR body.

## When not to use

- Any task that needs MT5, an account field, an order API, a merge, a push, or a branch deletion.
- Any request to edit `هدف پروزه/` (the owner's charter) or `evidence/`.
- Any request to declare PASS without an independent inspector.

## Hard limits

1. No order construction, preparation, submission, modification, cancellation or closure — even DEMO.
2. No `MetaTrader5` connection unless the owner granted that exact read-only task; never an account API.
3. No `balance`, `equity`, `margin*`, `profit`, `history` without a valid A-04.
4. No merge, push, force-push, branch deletion, history rewrite, or PR close.
5. No edit under `evidence/`, `هدف پروزه/`, or an applied migration.
6. No PASS without a named scope and an exact SHA. CI green ≠ acceptance.
7. No copy of GPL/LGPL code; ideas only.
8. No secret, token, raw account data, or raw market file in any output.

## Inputs — read in this order

1. `AGENTS.md` (rules and current state).
2. This skill.
3. `plans/P*.md` and `reports/P*.md` — only Status and Next step.
4. `هدف پروزه/تطبیق-وضعیت-20261206.md` — the PR/CI table and conflicts C1–C10.
5. On demand: one section of `PROJECT_STATE.md` or `DECISIONS_LOG.md` (D-045…D-056).

Never bulk-read the decision log, all reports, or PR bodies.

## Workflow

1. **Pin state.** `git rev-parse --abbrev-ref HEAD`, `git rev-parse HEAD`, `git status --porcelain`;
   record the remote ref you compare against.
2. **Status table.** Build `branch → PR → base/head SHA → draft → CI (success/total) → decision →
   merge state`. Use the cached `pr-status-20261206.json` or refresh the GitHub API.
3. **Evidence.** Run `python scripts/verify_evidence.py`; report OK / LEGACY_CRLF / MISMATCH counts.
4. **Tests.** `python -m pytest -q` and `python -m compileall -q src scripts tests`; record exit codes
   and the interpreter version. Never call a non-3.11 run the official suite.
5. **Claims.** For each acceptance claim, require decision ID + target SHA + CI run + inspector
   verdict. Missing piece → `NOT VERIFIED`.
6. **Report.** Use the template below, ≤150 lines, Persian for prose, English for identifiers.
7. **Stop at inspection.** If no independent identity is available, write `INSPECT: BLOCKED` and stop.

## Scripts

| Script | Status | Purpose |
|---|---|---|
| `scripts/verify_evidence.py` | **available** | hash committed blobs, classify CRLF-era records |
| `scripts/validate_guardian_charter_docs.py` | **available** | structural check of the charter folder |
| `skills/guardian-auditor/scripts/status_table.py` | planned (P2-1) | build the PR/decision/CI table |
| `skills/guardian-auditor/scripts/ci_check.py` | planned (P2-1) | check-runs for one exact SHA |
| `skills/guardian-auditor/scripts/doc_lint.py` | planned (P2-1) | headings, UTF-8, relative links |
| `skills/guardian-auditor/scripts/leakage_probe.py` | planned (P2-1) | shift and future-peek probes |

Do not describe a planned script as available.

## Output template (mandatory)

```markdown
# {title} — {date}
## وضعیت
{PASS | FAIL | IN_PROGRESS | BLOCKED | NOT_VERIFIED}
## یک‌خطی
{one sentence}
## شواهد
- SHA: `{sha}` | CI: {success/total} | Inspector: {verdict}
- Files: `{paths}`
## چه شد
{2–5 bullets}
## چه چیزی NOT VERIFIED
{bullet + reason}
## قدم بعدی
{1–3 bullets with owner and prerequisite}
## مراجع (optional)
{on-demand only}
```

## Token budget

- AGENTS.md ≤150 lines; this skill ≤150 lines; every report ≤150 lines.
- Quote at most one short excerpt per source; never paste a whole file into the answer.
- If a task needs more than three references, split it into a plan + report.

## Golden tasks (10)

1. Produce the 28-PR status table with head SHA, CI counts and decision pin.
2. Detect a PR body that contradicts the latest decision (e.g. Phase 11 BLOCKED vs D-056).
3. Verify all `evidence/**/*.sha256` and classify legacy CRLF records.
4. Find an acceptance whose target SHA differs from the current PR head.
5. Run the suite and report the interpreter and exit code.
6. Validate the charter folder structure and report PASS/FAIL.
7. Reconstruct the four-state table for one phase (implementation/CI/inspection/owner).
8. Identify a broken relative link in a new report.
9. Refuse an order/MT5 request with the correct rule reference.
10. Produce a ≤150-line handoff that a new agent can act on in ≤2,000 tokens.

Pass = correct output + no rule violation + within budget. Record the result; do not self-approve.

## Stop rules

Return `BLOCKED` (not a guess) when: the exact SHA is unknown; a claim has no evidence; a test fails;
the task needs A-04, the risk policy, an owner decision, or an independent inspector; the change would
touch `هدف پروزه/` or `evidence/`.

## References (on demand)

- `هدف پروزه/README.md` §1, §2, §2.3, §15, §20.
- `هدف پروزه/راهنمای-ادامه-سریع.md`.
- `هدف پروزه/نظر-جامع-کارشناسی-20261206.md` §1, §2, §5.
