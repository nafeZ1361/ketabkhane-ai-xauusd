# AGENTS.md — XAUUSD Guardian working rules

Scope: this nested project directory only (`ایجنت/xauusd-guardian/`). The containing repository is
`ketabkhane-ai-xauusd`; its root `AGENTS.md` keeps its repository-wide baseline. Do not modify files
outside this directory unless a specific owner-approved task requires it.

## 1. Read this first (token budget)

1. This file.
2. `skills/guardian-auditor/SKILL.md`.
3. The current `plans/P*.md` and the matching `reports/P*.md` — only the **Status** and **Next step** sections.
4. `PROJECT_STATE.md` only when 1–3 are not enough.

Never bulk-read `DECISIONS_LOG.md`, `reports/`, PR bodies, or the master charter. Read one section on
demand. If a fact is not in 1–4, say `NOT VERIFIED` instead of guessing.

## 2. Current state (2026-12-06)

- Accepted on pinned SHAs: Phase 1 (D-055), 5 (D-045), 6 (D-047), 7 (D-049), 8 (D-052),
  9 audit complete with findings (D-053), 10 (D-054), 11 (D-056).
- All open PRs are unmerged; most are Draft. Acceptance is pinned to the SHA in its decision, not to
  the current PR head.
- F1 (PR #8) remains **0/10**; Phase 5 accepted completion is 100/100 on `f098952`.
- Phase 12 is **ELIGIBLE_FOR_OWNER_REVIEW**, not authorized. A-04, the numeric risk policy and trusted
  attestation are absent.
- No order path exists and none may be added.
- P0 execution (2026-12-06): PR #36 Draft; P0-5/P0-2/P0-4 PASS, P0-1 BLOCKED, P0-3 owner-only. See `reports/P0-summary.md`.

## 3. Authority and precedence

- The repository-root `AGENTS.md` applies repository-wide (secrets, raw market data, 5 MB limit,
  read-only `legacy/source/`).
- This file adds Guardian-specific rules only inside this directory; it never weakens root rules.
- Where both apply, satisfy both. On an unresolvable conflict, apply the stricter rule and stop.
- A child `AGENTS.md` may narrow scope but may not weaken this file.
- The master goal is `هدف پروزه/README.md` (v1.1). **Do not edit it or any file under `هدف پروزه/`.**
  It is the owner's charter, not a working document.

## 4. Hard rules

1. **No execution of any kind.** No order construction, preparation, submission, modification,
   cancellation or closure — not even on DEMO. DEMO is a data/research label only. `order_send`,
   `order_check` and trade-request construction are forbidden everywhere, including `firewall_process/`.
2. `MetaTrader5` may be imported **only** inside `src/guardian/adapters/`, read-only, and only after
   explicit owner permission for that exact task (symbol and window recorded). No account or order API.
3. Never read `balance`, `equity`, `margin*`, `profit`, `history` until a valid A-04 exists in
   `approvals/` and its scope matches the task.
4. Never log account numbers, credentials, tokens, raw account data or secrets. Redaction stays on.
5. Fail closed: unknown config key, unknown field, missing data, ambiguous symbol, stale clock →
   stop; do not guess.
6. Do not weaken, delete or skip a test to make a gate green. Do not edit a file under `evidence/`.
7. No new dependency without a written justification and human approval. Standard library first;
   `pandas`, `numpy`, `scipy`, `matplotlib` stay out of Guardian without approval.
8. Internal time is UTC and timezone-aware; money and lots use `Decimal`; units are explicit in names.
9. Preserve history: no force-push, no reset of user history, no branch deletion, no merge without
   owner authorization.
10. Every behaviour change → test + evidence + a `DECISIONS_LOG.md` entry when a contract changes.
11. No PyTorch (or any ML runtime) inside `src/guardian/`. Research code lives under `research/` in a
    separate venv, CPU-only, and never enters the decision path.

## 5. Repository map

```text
src/guardian/      contracts, domain, application, adapters, storage, audit, observability, config
tests/             unit + security (AST boundary, forbidden calls)
scripts/           preflight.py, collect.py, verify_evidence.py, ...
migrations/        0001..0003 (never edit an applied migration)
configs/           config.toml (strict, fail-closed)
approvals/         A-01..A-09 records (append-only)
evidence/          timestamped evidence + .sha256 sidecars (never edit)
reports/           audit/phase reports (additive)
plans/             P*.md plans (this workflow)
skills/            guardian-auditor/SKILL.md
هدف پروزه/         master charter + reconciliation (read-only for agents)
```

## 6. Evidence model — four independent states

| State | Meaning | Who can set it |
|---|---|---|
| Implementation | code/docs exist | executor |
| Technical validation | tests + CI on the exact SHA | executor (CI log) |
| Independent inspection | separate identity, read-only, frozen snapshot | inspector only |
| Owner authorization | explicit, traceable human decision | owner only |

`PASS` is valid only for a named scope and SHA. CI green is not acceptance. An agent may never
self-approve or stand in for the inspector.

## 7. Workflow per change

1. `plans/P{NN}-{name}.md`: goal, scope, acceptance criteria, risks, rollback.
2. Smallest edit; no unrelated cleanup.
3. Positive + negative + boundary tests; deterministic, fixed seed, no network.
4. Evidence: command, exit code, SHA, and file hashes.
5. Update the matching `reports/P{NN}-{name}.md` with the mandated template.
6. One atomic commit: `P{NN}: {action} — {evidence_sha}`.
7. INSPECT: if no independent identity is available, record `BLOCKED`; do not fake a verdict.

## 8. Verification commands

```powershell
python -m pytest -q
python -m compileall -q src scripts tests
python scripts/verify_evidence.py
python scripts/validate_guardian_charter_docs.py
python scripts/preflight.py          # read-only; requires the running terminal
```

Report actual output and exit codes. "Should pass" is not evidence. The approved interpreter is
Python 3.11 (`.venv`); a run on another version is corroboration only and must say so.

## 9. Stop rules

Stop and report (`BLOCKED` / `NEEDS_RECONCILIATION`) when:

- the exact-SHA evidence does not exist;
- a request conflicts with this file or the master charter;
- a deterministic test fails;
- an independent inspector is required but unavailable;
- the task needs A-04, a numeric risk policy, or an owner decision;
- the change would touch `هدف پروژه`/`هدف پروزه` or any file outside this directory.

Guessing is a defect. A written question with the missing evidence is the correct output.

## 10. Where the truth lives

- Goal and boundaries: `هدف پروزه/README.md` (v1.1).
- Phase status: `PROJECT_STATE.md` + `DECISIONS_LOG.md` at the phase-11 branch head (D-045…D-056).
- PR/CI reconciliation: `هدف پروزه/تطبیق-وضعیت-20261206.md`.
- Low-token handoff: `هدف پروزه/راهنمای-ادامه-سریع.md`.
- Audit workflow: `skills/guardian-auditor/SKILL.md`.
