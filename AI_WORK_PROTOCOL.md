# AI_WORK_PROTOCOL.md — shared working protocol for every AI agent

Status: ACTIVE. Created 2026-11-26. Owner: project human maintainer.
Applies to: the whole workspace `پروژه ایجنت` (Git root), including
`ایجنت/xauusd-guardian/` and the root research system.
Referenced from: root `AGENTS.md`, `ایجنت/xauusd-guardian/AGENTS.md`.

This file is the single source for *how* to work here. It does not replace the
project rulebooks (`docs/PROJECT_CHARTER_V3.md`, `ایجنت/xauusd-guardian/AGENTS.md`);
it states the operating discipline that every agent must follow and that every
report is judged against.

Precedence when documents disagree:
`the human's explicit instruction this turn` → `this protocol` → `project rulebooks`
→ `task-specific skill instructions`. No layer may lower the truthfulness bar
below: *no claim without verifiable evidence*.

---

## 1. Verified repository identity

Facts below were verified on 2026-11-26 against the real Git state, not copied
from documentation. Re-verify with `git rev-parse` before relying on them.

| Item | Verified value |
|---|---|
| Git root | `C:\Users\icFixer.ir\Desktop\پروژه ایجنت` |
| Remote | `origin` = `https://github.com/nafeZ1361/ketabkhane-ai-xauusd.git` |
| Local branch at audit time | `fix/w1-timezone-validation` |
| Local `HEAD` at audit time | `a12185544473a57e565a0efde513f7be1d92d3f9` (2026-11-22) |
| Working tree | dirty; user work preserved, never reset/stash/clean |
| Phase-5 entry branch | `work/guardian-phase5-entry-20261123` = `58878fd86af837f37a4c6e1947d1d6f94eee64ff` (remote only) |
| Divergence | local and phase-5 branches share merge base `8a33cdd`; the phase-5 branch is **85** commits ahead of local `HEAD` (**80** of them inside `ایجنت/xauusd-guardian/`). The figure **21** is a *different* comparison — the deficit against `origin/fix/w1-timezone-validation` — and must not be used for the phase-5 gap |

Consequence that must never be lost: **the locally checked-out tree is not the
phase-5 entry state.** Work that exists on `58878fd` (Phase-5 firewall contract,
D-008 closure, F1 evidence intake) is absent from the local checkout. Audit the
real tree; cite the branch and commit with every claim.

Remote-only content is inspected read-only with `git show <rev>:<path>`.
Never `checkout`/`switch`/`stash`/`reset`/`clean` to "get to the right state" —
that would destroy user work.

## 2. Two projects, two authorities

1. **Root research system** — `src/xauusd_research/`, `tests/`, `validation/`,
   `config/`, `run_mvp.py`, `scripts/`. Authority: `docs/CURRENT_STATE.md`,
   `docs/DECISION_LOG.md`, `docs/OPEN_ISSUES.md`.
2. **Guardian** — `ایجنت/xauusd-guardian/`. Authority: `PROJECT_STATE.md`,
   `DECISIONS_LOG.md`, `evidence/`, `approvals/`.
3. **Historical material** — `legacy/source/` (quarantined, read-only, never
   imported or executed), `HANDOFF/00_READ_ME_FIRST.md`,
   `HANDOFF/01_STATE_SNAPSHOT.md`, `HANDOFF/03_AGENT_PROTOCOL.md`.
   These are **evidence to reconcile, not authority to trust**. They predate
   D-024 and still describe Phase 3 as in progress.

Root `AI_MEMORY/`, root `docs/AI_HANDOFF.md` and `vault/STATUS.md` describe the
root research system. They are **not** authoritative for Guardian's state.

## 3. Session start (every agent, every task)

1. Read this file.
2. Read the authority for the area you touch (§2), plus `AGENTS.md` files.
3. Record the pre-work state: `git rev-parse --abbrev-ref HEAD`,
   `git rev-parse HEAD`, `git status --porcelain`, UTC timestamp.
4. If the task changes files, take a manifest snapshot before the first edit
   (§4) and again after the last authorized edit.
5. State the acceptance criteria **before** running the work. Changing them
   after seeing results is prohibited.

## 4. Snapshot discipline

- Manifest = every file in the tree (tracked, untracked, ignored), excluding
  only `.git/` and the audit output directory.
- Each entry: normalized relative path, type, size, SHA-256. Sorted
  deterministically by UTF-8 path bytes. The canonical manifest text is hashed
  with SHA-256 → one snapshot hash.
- Symlinks are recorded, never followed outside the tree; unreadable paths are
  listed explicitly, never silently dropped.
- A commit hash is not a snapshot: it says nothing about dirty or ignored files.
- While a snapshot is under independent inspection, do not modify source.
  If a run must write caches, run with `PYTHONDONTWRITEBYTECODE=1` and
  `-p no:cacheprovider`, then re-verify the snapshot hash and report any drift.
- Never overwrite or "fix up" an earlier snapshot or evidence file. Add new ones.

## 5. Token discipline (without weakening verification)

- Read the current state and handoff before anything else; do not re-read
  unchanged files.
- Prefer inventories, `rg`, AST/graph leads, dependency maps, hashes and
  targeted `offset/limit` reads over full-file dumps. Never paste whole logs or
  whole modules into the conversation.
- Graph output (`graphify`) is a **lead**, not evidence, and never an
  authorization. Follow rule 7/8 of the root `AGENTS.md`.
- Minimise explanation; never minimise verification.
- A defect gets at most **three** distinct root-cause approaches; then report
  it unresolved.
- No arbitrary token ceiling that would cut coverage. Coverage wins.

## 6. Git discipline

- Never `git add -A`. Stage explicit paths only, after reviewing `git diff --staged`.
- Never push to `main`, never merge PR #8, never force-push, never rewrite
  history, never delete a branch.
- Never commit: market data (CSV/TSV/parquet/ZIP), secrets, credentials, tokens,
  account identifiers, caches, `.venv/`, wheelhouses, files > 5 MB.
- Preserve all unknown, dirty and uncommitted user work. If a required change
  would disturb it, stop and report instead.
- Synchronisation is a human-authorized action and only for explicitly listed
  files. Verify local and remote `HEAD` afterwards and report any mismatch.

## 7. Safety boundary (non-negotiable)

- DEMO only. No live mode, no live flag, no override — ever.
- No order submission, no broker execution, no trade-request construction
  outside a future approved firewall scope; no account financial fields
  (`balance`, `equity`, `margin*`, `profit`) without an existing approval.
- `MetaTrader5` may be imported only inside `src/guardian/adapters/`.
- Tests run offline only: no MT5 connection, no network egress to a broker.
- No new dependency without written justification and human approval.
- Never edit an applied migration; never edit, weaken or skip a test to get green;
  never edit an existing evidence file or an accepted decision record.
- `legacy/source/` is quarantined: read-only inspection, never import, execute or
  edit. The same holds for code of the sibling project reached by graph leads.

## 8. Evidence and verdict vocabulary

Every material claim is classified:
`VERIFIED | CLAIMED | UNVERIFIED | FAILED | BLOCKED`.
Every task verdict is one of:
`PASS | BLOCK | INDEPENDENCE_NOT_ESTABLISHED | NOT_RUN`.

- Documentation alone is never proof of PASS.
- Never inherit a PASS from an earlier snapshot without re-verification.
- Record exact commands, interpreter, environment, exit codes and counts.
- A negative valid result beats an invalid positive one.
- Report what you did **not** cover, and why.

## 9. Independent inspection

An inspector verdict is valid only when independence is demonstrable:
separate identity/context, fresh execution environment, read-only access to the
frozen snapshot, no ability to modify source/tests/config/evidence/approvals,
independently reproduced manifest hashes, and a sealed verdict produced before
reading the developer's conclusions.

If any of these cannot be demonstrated, the verdict is
`INDEPENDENCE_NOT_ESTABLISHED`. Never simulate independence, never self-approve,
never present a second context as a read-only one when it is not.

## 10. Logging (root `AGENTS.md` rule 9)

Before reporting any result, write one Markdown entry under `docs/agent-log/`
and the identical copy under `ایجنت/agent-log/`: actor, scope, changed files
with SHA-256, commands + exit codes, verdict, evidence path + hash, what remains.
Never rewrite an older entry. Template: `docs/agent-log/README.md`.

## 11. Stop conditions

Stop and report — do not improvise — when:
- two authoritative documents disagree and the human is not available to resolve it;
- the work needs a new dependency, an edited applied migration, or a scope change;
- a test fails for a reason you cannot explain, and three approaches are spent;
- proceeding would require an unauthorized git write, a branch switch, or
  disturbing uncommitted user work;
- the next step would connect to MT5, touch an order path, or touch financial fields.

## 12. Definition of done

Requirement satisfied by the smallest change + a test that fails without it +
the same-layer checks actually run with recorded exit codes + evidence file with
digests + snapshot re-verified + residuals declared + honest verdict.
"Should pass" is not evidence.
