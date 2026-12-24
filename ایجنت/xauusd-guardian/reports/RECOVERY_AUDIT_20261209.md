# RECOVERY AUDIT — 2026-12-09

- Mode: **RECOVERY ONLY** (Master Directive v3.0 §3–§4). No development, no ML, no
  optimization, no strategy change, no schema implementation, no trading operation.
- Repository: `nafeZ1361/ketabkhane-ai-xauusd` (public)
- Git root: `C:\Users\icFixer.ir\Desktop\پروژه ایجنت`
- Actor: AutoClaw, single agent in one session. **This actor is not an independent inspector.**
- `created_at_utc`: `2026-12-09T15:57:34Z`
- `created_at_tehran`: `2026-12-09T19:27:34+03:30`
- **Verdict: `BLOCK`** — the repository was recovered and audited, but acceptance of any
  deliverable is blocked by: red governance CI on `main`, no eligible independent
  inspector, and non-conforming approval records (§7). Details in §H.

Vocabulary used below: `VERIFIED` (observed directly this session), `CLAIMED` (asserted by a
document, not re-executed), `UNVERIFIED`, `FAILED`, `BLOCKED` (Protocol §8).

---

## A. Actual access and limitations

| Channel | Status | Evidence |
|---|---|---|
| `git` local read | `VERIFIED` | `git rev-parse`, `git status`, `git log`, `git worktree list` |
| `git ls-remote origin` (read) | `VERIFIED` | returned 73 remote heads |
| GitHub REST, unauthenticated | `VERIFIED` | HTTP 200 on `/repos/…`, `/pulls`, `/commits/{sha}/check-runs`, `/actions/runs` |
| `gh` CLI | `BLOCKED` | exit 4, `You are not logged into any GitHub hosts` |
| PR review threads / mergeability / Actions logs | `UNVERIFIED` | require a token; not reconstructed from memory |
| Independent inspector (`GuardianInspector`) | `BLOCKED` | see §E |
| Local data & test environment | partially inspected | `data/` gitignored, not executed this phase |

Limitations that must not be lost downstream:

1. CI **conclusions** are verified; CI **failure reasons** are not (logs need auth).
2. PR *titles/heads/bases/SHAs* are verified; PR *conversations, reviews and approvals* are not.
3. The local checkout is **not** the phase-5..12 state. Most Guardian history lives on remote
   branches that are not checked out (§D).
4. No test command was run in this phase. Every test count below is `CLAIMED` by a document.

## B. Repository, branch, HEAD

| Item | Value |
|---|---|
| Remote | `origin` = `https://github.com/nafeZ1361/ketabkhane-ai-xauusd.git` |
| Default branch (remote) | `main` |
| `origin/main` HEAD | `c667cdb5ed3ad2707a6205bb2c672c93f409c00e` (2026-11-22T15:40:17Z) |
| Local branch | `fix/w1-timezone-validation` |
| Local HEAD **before** | `fa642b724cd3b5cc0d83e59b608dae646fde81b5` (2026-12-07T19:00:53+03:30) |
| Local HEAD **after** | `fa642b724cd3b5cc0d83e59b608dae646fde81b5` — **unchanged** |
| Divergence vs `origin/fix/w1-timezone-validation` (`dfa5c96`) | **ahead 6, behind 21** |
| Tracked files | 408 |
| Local branches / remote branches / tags | 8 / 73 / 0 |
| Worktrees | 13 (root + 12 external, incl. `C:/GuardianP6`, `C:/GuardianD008`, `C:/GuardianF1`, `C:/GuardianF4`, `C:/GuardianP12`, `C:/GuardianVerify`) |
| Stashes | 0 |

No branch, HEAD, index entry, worktree or user file was modified during this audit.

### Worktree classification (`git status --porcelain`)

| Category | Count | Note |
|---|---|---|
| Modified, tracked | **11** | listed below |
| Staged | 0 | `git diff --cached` empty |
| Deleted | 0 | |
| Untracked | **77** entries (**497** files when expanded with `-uall`) | |
| Ignored | **138** | `data/`, `.venv/`, caches, artifacts |

The 11 modified tracked files (uncommitted user work — **preserved, not touched**):

```
.gitignore
AGENTS.md
README.md
docs/ADL.md
docs/AI_HANDOFF.md
docs/DECISION_LOG.md
docs/PROJECT_CHARTER_V3.md
ایجنت/xauusd-guardian/AGENTS.md
ایجنت/xauusd-guardian/HANDOFF/00_READ_ME_FIRST.md
ایجنت/xauusd-guardian/HANDOFF/01_STATE_SNAPSHOT.md
ایجنت/xauusd-guardian/HANDOFF/03_AGENT_PROTOCOL.md
```

Untracked, by top-level directory: `docs/` 426 files (mostly `docs/agent-log/` and
`docs/audit/`), `ایجنت/` 34, `لبتاب چک/` 23, `.agents/` 10, plus `AI_WORK_PROTOCOL.md`,
`.graphifyrc`, `GuardianInspector-Setup-Plan.md`.

### Recent commits (local branch)

| SHA | Date | Subject |
|---|---|---|
| `fa642b7` | 2026-12-07 | docs(agent-log): record the A4 ledger append and the test-writes-evidence side effect |
| `a61d107` | 2026-12-07 | chore(evidence): append A4 ledger records produced by the now-running A4 tests |
| `efcfc7f` | 2026-12-07 | fix(data): reject mixed bar resolutions, add UTC date slicing, repair quality gate |
| `a121855` | 2026-11-22 | docs(agent-log): record branch divergence blocking D-008 publication |
| `0ff2abb` | 2026-11-22 | docs(agent-log): D-008 independent inspection PASS; publish Phase-5 prerequisite audit |
| `234e73e` | 2026-11-22 | guardian(d008): offline dependency closure candidate |
| `8a33cdd` | 2026-11-21 | docs(agent-log): S11 independent inspection PASS (Monte Carlo, D-026) |

## C. Governing files read (this session)

| File | Bytes | SHA-256 |
|---|---|---|
| `AI_MEMORY/00_START_HERE.md` | 2572 | `4e0e053f4f860ab4622c151cf8b56b082765c1c89f04fa273b60475de9329f60` |
| `docs/AI_HANDOFF.md` | 8600 | `2fff45c6f517e72652580c40d8f37e6dfce7e33ca1800251bff0a8459b2151fa` |
| `AI_WORK_PROTOCOL.md` | 9094 | `7f183eda36b4ddb6265345208667d142d598e135f9b7ea6c70857a4a7ea2f3c2` |
| `AGENTS.md` | 2747 | `717b52e526e5aa85fdb5fb89aecf9a85181c81680db4a950325c8cb98bb9b9ea` |
| `vault/STATUS.md` | 2448 | `c008634e4f2be07806190799bce9b869919d74c728f9b1e511182d55323bf4ba` |
| `docs/CURRENT_STATE.md` | 3938 | `de3bdd8ef2fc630d45159867554486e534c5c1ae3228cdf1992df3b2f3be821e` |
| `docs/PROJECT_CHARTER_V3.md` | 13042 | `327d40e16c7e724365d6aa5f9a56000478a62a15c3b94bdf8e0df1c3dcbc6921` |
| `ایجنت/xauusd-guardian/PROJECT_STATE.md` | 20974 | `5dada0c2d49b488d60b979326da0accb041c87060baa8e8d05bf999108eea6bb` |
| `ایجنت/xauusd-guardian/DECISIONS_LOG.md` | 40108 | `813e569f2f11d82b463254cf40ee9c90f1347a890a656b07d7fcbac88dea5863` |
| `ایجنت/xauusd-guardian/approvals/A-08.json` | 996 | `9bde3bff6f700393ede1822dcc1149a0f402ade8e0cf342927050a587b7d9106` |
| `ایجنت/xauusd-guardian/AGENTS.md` | 3199 | `e0fd56dec1f1e2bfb488e85831f1000c9b97c26926d8a44cb4c544e44aee2566` |
| `.github/workflows/gov-drift.yml` | 3917 | `379692fea0e73c5fb93350d6782542619743b1ad9083a55465265f03aca23107` |
| `.github/workflows/ci.yml` | 3382 | `79598e9b36e03a399fa91099f05d2dcb2079e218adac4be0932b686d99a7cb87` |
| `.github/workflows/guardian-ci.yml` | 672 | `2c528dd48b166b0731aa48ef842616c7f01ed65357faad41c6b94a9dde007361` |
| `docs/agent-log/README.md` | 2844 | `9b56bc0cbfb9678f3a0edc54402bf136bb3b5577115a3b35a705bf1148aa967c` |
| `GuardianInspector-Setup-Plan.md` | 53933 | `a53ca6ed6240e0567482acf76d296a64ad2d7a8041afe61f6d935f2c76fce8ea` |

`GuardianInspector-Setup-Plan.md` contains Persian text that `Get-Content` renders as
mojibake under PowerShell 5.1. That is an inspection-tool artifact, **not** evidence that the
file on disk is corrupted. No rewrite was attempted (Protocol §7, encoding rule).

## D. Branches and PRs

- **73 remote heads, 30 open PRs, 0 tags.** No PR was merged to `main` after `c667cdb` on
  2026-11-22, although 30 PRs are open.
- PR data was read from the public REST API (read-only). Review conversations are `UNVERIFIED`.

Open PRs and their bases (head SHA abbreviated):

| PR | Head branch | Head | Base |
|---|---|---|---|
| 36 | `work/P0-5-agents-skill-20261206` | `3cced9c` | `docs/guardian-master-charter-20261205` |
| 35 | `work/P0-5-agents-skill-20261206` | `3cced9c` | `main` |
| 34 | `docs/guardian-master-charter-20261205` | `d1ef6e3` | `work/guardian-dataset-aromarkets-20261204` |
| 33 | `fix/atr-short-ask-current-base-20261204` | `5afffc2` | `work/guardian-dataset-aromarkets-20261204` |
| 32 | `fix/experiment-ledger-type-guards-20261204` | `b1962c0` | `work/guardian-dataset-aromarkets-20261204` |
| 31 | `fix/ml-evaluation-protocol-guards-20261204` | `a4edf8a` | `work/guardian-dataset-aromarkets-20261204` |
| 30 | `fix/backtest-short-exit-spread-20261204` | `d8cda47` | `work/guardian-dataset-aromarkets-20261204` |
| 29 | `fix/walk-forward-oos-overlap-20261204` | `1fc50b0` | `work/guardian-dataset-aromarkets-20261204` |
| 27 | `work/guardian-phase9-independent-audit-20261203` | `9f7dbc3` | `work/guardian-phase8-integration-20261129` |
| 26 | `work/guardian-phase12-prep-20261202` | `56a9cb6` | `work/guardian-phase11-demo-readiness-20261202` |
| 24 | `work/guardian-phase10-remediation-20261202` | `83509a0` | `work/guardian-phase9-independent-audit-20261202` |
| 20 | `work/guardian-phase6-inspector-20261130` | `a3bdcf0` | `work/guardian-phase6-backtest-20261130` |
| 18 | `work/guardian-phase8-integration-20261129` | `517e644` | `work/guardian-phase7-monitoring-20261129` |
| 15 | `work/guardian-phase5-final-closure-20261129` | `1e0c761` | `work/guardian-phase5-f7-audit-redaction-20261129` |
| 9 | `work/a4-synthetic-fixture-20261126` | `29ba5fc` | `fix/w1-timezone-validation` |
| 8 | `work/guardian-phase5-entry-20261123` | `58878fd` | `integration/d008-offline-closure-20261122` |
| 7 | `integration/d008-offline-closure-20261122` | `cc106b5` | `fix/w1-timezone-validation` |
| 5 | `feat/ml-v2-geometry-features-dnn` | `5bb82d7` | `main` |
| 4 | `feat/a2.5-ledger-metrics` | `27e54d4` | `main` |

The full set is 30. PRs 10–14, 16–17, 19, 21–23, 25 and 28 form a **stacked chain**: each one's
base is another open PR's head branch (the chain has at least one fork — PRs 14 and 15 share the
same base `work/guardian-phase5-f7-audit-redaction-20261129`). None of them can merge to `main`
without the chain beneath it landing first, and `main` has not moved since 2026-11-22.

## E. CI and independent inspection

### CI — `VERIFIED` conclusions only

| Target | Check runs | Conclusion |
|---|---|---|
| `main` @ `c667cdb` | 17 | **17 × `failure`** (all `drift-check`, workflow *Governance — Drift Sentinel*) |
| `origin/fix/w1-timezone-validation` @ `dfa5c96` | 1 | 1 × `success` |
| PR #35/#36 head `3cced9c` | 6 | 6 × `success` |
| local HEAD `fa642b7` | — | never pushed → 404, **no CI exists for it** |

Continuous failure on `main`: the 12 most recent scheduled runs of *Governance — Drift
Sentinel* (run #34 → #45, 2026-11-26 → 2026-12-08) all concluded `failure` on `c667cdb`.
That workflow's own header states a failure means *"docs drifted from reality and reconciliation
must happen via a dedicated branch + PR"*. **The root cause of the failure is `UNVERIFIED`** —
Actions logs require authentication that this environment does not have.

Recent workflow runs (any branch) confirm the same split: `guardian-ci` and
*CI — Test & Evidence Gate* succeeded on `work/guardian-phase9-independent-audit-20261203`
(`9f7dbc3`), while *Guardian Phase 9 Independent Audit* on the same SHA concluded `failure`.

### Independent inspection

| Item | Status |
|---|---|
| `GuardianInspector` account/token | exists per `PROJECT_STATE.md` (Phase 3/4 inspections on `1d489dd`, `15a210a`) |
| Inspector for current HEAD `fa642b7` | **`NOT_RUN`** |
| Inspector for any open PR head | **`NOT_RUN`** in this audit |
| Independence of this audit | **not applicable** — same actor implemented nothing and inspected everything; AutoClaw cannot be its own independent inspector |

Last inspection evidence is frozen at Phase 4 (`D-024`, 2026-11-21). Phase 5–12 acceptances
referenced by remote branches (`D-037`, `D-039`, `D-041`, `D-052`, `D-054`, `D-055`, `D-056`)
are `CLAIMED` by branch names and PR titles, not `VERIFIED` here.

## F. Code / documentation conflicts

1. **Guardian state file is stale by ~11 phases.** `ایجنت/xauusd-guardian/PROJECT_STATE.md`
   says *"Last updated: 2026-11-21 (Phase 4 closure — ACCEPTED)"* and marks Phase 5–11
   **NOT STARTED**. The remote repository carries Phase 5→12 branches, phase-9/11/12 inspector
   harnesses and PRs #10–#27. The same file on `origin/docs/guardian-master-charter-20261205`
   already contains a *"Parallel research infrastructure — 2026-12-04"* section the local copy
   lacks. → local Guardian authority is behind remote reality.
2. **Root state documents contradict each other.** `docs/CURRENT_STATE.md` (2026-10-25) claims
   **86 tests / 95.58 %** coverage and "next step A2.3"; `vault/STATUS.md` (2026-12-07) claims
   **129 tests / 94.95 %** coverage and Stage A-1. Two authoritative root documents disagree on
   the same two numbers.
3. **The drift gate that exists for exactly this reason is red** (§E) — so the contradiction is
   detected by CI but never reconciled.
4. **`AI_MEMORY/00_START_HERE.md` says the next authorized step is `A2.5`**, while the three most
   recent commits (`efcfc7f`, `a61d107`, `fa642b7`, 2026-12-07) are A4 ledger and dataset work.
   The entry point is stale relative to the commit history.
5. **`AI_WORK_PROTOCOL.md` §1 pins `HEAD = a121855…`** and *"phase-5 branch is 85 commits
   ahead"*. Actual HEAD is `fa642b7`; 30 PRs and 73 remote heads now exist. The protocol's fact
   table is dated 2026-11-26 and needs re-verification before anyone relies on it.
6. **Approval records do not conform to Directive §7.** `approvals/A-08.json` carries
   `approval_id`, `scope`, `granted_utc`, `record_sha256` — but has **no** `owner_identity`,
   `repository`, `branch`, `commit_sha`, `allowed_actions`, `prohibited_actions`,
   `expires_at`, `revocation_status` or `signature_or_verification_reference`. Its `approver`
   field is a chat-message reference (`"icFixer.ir (human, AutoClaw chat 2026-11-05, …)"`).
   Per §7 that is **not** an authenticated owner-controlled channel, and a hash alone does not
   authenticate an approval. A-04 and A-05 were never requested. `A-07` is retained as
   superseded history.

## G. Duplicate and overlapping changes

| Pattern | Instances | Risk |
|---|---|---|
| Same head, two PRs | #35 (`→ main`) and #36 (`→ docs/guardian-master-charter-20261205`), both `3cced9c` | duplicate review effort; whichever merges first invalidates the other |
| Six PRs stacked on one base | #29–#34 all base on `work/guardian-dataset-aromarkets-20261204` | base branch must be accepted and merged first; `main` is still at `c667cdb` |
| Dual inspector-harness branches | `tools/guardian-phase8-inspector-20261201` and `…-v2`, plus `tools/guardian-phase6-*` (3 variants), `inspector/guardian-phase7-*` (2) | overlapping harness fixes; provenance must be preserved, not cherry-picked blindly |
| Two timezone-fix branches | `fix/w1-timezone-validation` (local+e2e) and `fix/xauusd-guardian-w1-timezone` | possible duplicated fix, different bases |
| Local branch diverged from its own remote | `fix/w1-timezone-validation` ahead 6 / behind 21 | local commits are **not** on the remote; a naive push would be rejected |

## H. Blockers

| ID | Blocker | Cause | Effect |
|---|---|---|---|
| R-01 | `main` CI red | drift sentinel failing 12+ consecutive runs; reason unread without token | no branch can claim a green base; acceptance blocked |
| R-02 | No independent inspector for current work | `GuardianInspector` harness not run for `fa642b7` or any open PR | `INDEPENDENT_INSPECTION = NOT_RUN` |
| R-03 | Approval records non-conforming (§F.6) | records predate Directive §7 schema | no protected action can be authorized |
| R-04 | No PR/CI write or log access | `gh` unauthenticated | review threads, mergeability, failure logs unverified |
| R-05 | Local checkout ≠ remote state | 21 commits behind, 6 ahead | auditing the local tree alone would miss Phase 5–12 entirely |
| R-06 | Directive §5/§6 artifacts absent | no `TASK_REGISTRY.md`, `MISTAKE_REGISTER.md`, `ARCHITECTURE.md`, and no `schemas/` directory anywhere in the repo | task-status transitions and record validation cannot be enforced |
| R-07 | `PROJECT_STATE.md` stale (§F.1) | last updated 2026-11-21 | every agent resumes from a false state |

## I. Completed versus remaining

`VERIFIED` this session:

- repository identity, remote reachability, branch/HEAD/worktree classification;
- 30 open PRs with head/base SHAs; 73 remote heads; 0 tags; 13 worktrees; 0 stashes;
- CI conclusions for `main`, `dfa5c96`, `3cced9c`; absence of CI for `fa642b7`;
- agent-log mirror integrity: **44 files in `docs/agent-log/` and 44 in `ایجنت/agent-log/`,
  0 missing, 0 hash mismatches** — the dual-write rule currently holds.

`CLAIMED` (document-only, not re-executed):

- Phase 2 `ACCEPTED` (A-08); Phase 3 `ACCEPTED` (D-022, 302 tests); Phase 4 `ACCEPTED`
  (D-024, 331 tests); Monte Carlo implemented (D-026, 361 tests); root suite 129 tests / 94.95 %.

`NOT_RUN` / `UNVERIFIED`:

- any test execution; any MT5 or network-to-broker action (correctly out of scope);
- PR review state, CI failure logs, Phase 5–12 acceptance evidence;
- `GuardianInspector` independence for anything newer than Phase 4.

## J. Exact next action

**RECONCILE THE STATE DOCUMENTS ON A DEDICATED BRANCH — nothing else.**

Concretely: one branch, one PR, documentation-only, that (1) reads the 12 failing
`Governance — Drift Sentinel` runs with an authenticated token and records the exact drift
lines, (2) refreshes `docs/CURRENT_STATE.md`, `AI_MEMORY/01_STATE.md`, `vault/STATUS.md` and
`AI_WORK_PROTOCOL.md` §1 to the real numbers, and (3) carries the missing
`TASK_REGISTRY.md` / `MISTAKE_REGISTER.md` / `ARCHITECTURE.md` skeletons. It must not
merge to `main` and must not touch `src/`.

Explicitly **not** next: merging any of the 30 PRs, phase 5–12 acceptance, schema
implementation, ML, optimization, or any trading-adjacent step.

**Resume point:** `fix/w1-timezone-validation` @ `fa642b7`, worktree dirty (11 M / 77 ??),
`origin/main` @ `c667cdb` red.

## Manifest (SHA-256)

Governing inputs are hashed in §C. This report's own digest is recorded in the matching
agent-log entry (`docs/agent-log/2026-12-09-recovery-audit.md` =
`ایجنت/agent-log/2026-12-09-recovery-audit.md`), because a file cannot contain its own hash.

## Timestamps

- `created_at_utc`: `2026-12-09T15:57:34Z`
- `created_at_tehran`: `2026-12-09T19:27:34+03:30`
- Local HEAD at start and end of the audit: `fa642b724cd3b5cc0d83e59b608dae646fde81b5` (identical)
