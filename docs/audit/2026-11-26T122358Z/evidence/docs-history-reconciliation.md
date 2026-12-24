# Documentation, History and Phase-Gate Reconciliation

**Audit ID:** 2026-11-26T122358Z · **Stream:** docs/history reconciliation · **Mode:** read-only
**Repository:** `C:\Users\icFixer.ir\Desktop\پروژه ایجنت` (Git root, remote `nafeZ1361/ketabkhane-ai-xauusd`)
**Local HEAD:** `a12185544473a57e565a0efde513f7be1d92d3f9` on `fix/w1-timezone-validation`
**Worktree:** dirty — 40 porcelain entries (11 modified, 29 untracked)
**Remote reference (read-only, never checked out):** `work/guardian-phase5-entry-20261123` = `58878fd86af837f37a4c6e1947d1d6f94eee64ff`

## 0. Method and evidence classes

Every row below distinguishes **documented** from **verified**:

| Class | Meaning |
|---|---|
| `CODE` | Read from a source file in the local tree, with `file:line`. |
| `GIT` | Read from Git objects (`rev-parse`, `rev-list`, `ls-tree`, `show`); remote content only via `git show <rev>:<path>`. |
| `RUNTIME` | Read from a live command in this session (`python --version`, `git status`, hash of a file on disk, parse of `graph.json`). |
| `DOC` | Read from a document. **A document is evidence of what was claimed, never of what is true.** |

Not executed, by constraint: the project test suites, `scripts/quality.py`, `compileall`, any script that writes into the repository, any `checkout`/`fetch`/network call. No test PASS in this report is produced by this audit; test counts are reported as *claimed* unless a committed evidence file is the source.

Divergence numbers used throughout (`git rev-list --left-right --count`, `RUNTIME`):

| Comparison | Ahead | Behind |
|---|---:|---:|
| `HEAD...origin/fix/w1-timezone-validation` | 3 | **21** |
| `HEAD...pr/8` (`177cf62`) | 3 | 64 |
| `HEAD...pr8/head` (`58878fd`) | 3 | **85** |
| `HEAD...58878fd`, Guardian subtree only | 1 | **80** |

> The number **21** is real but refers to the *current branch's own upstream*, not to the Phase-5 branch. The Phase-5 branch is **85** commits ahead (80 within `ایجنت/xauusd-guardian/`). At least one document conflates the two — see row 15.

---

## 1. Headline conclusions

1. **Both projects are documented by two disjoint, internally inconsistent document sets, and each set contains stale "current state" claims.** The root research system's authority is `docs/CURRENT_STATE.md` (+ `DECISION_LOG.md`, `OPEN_ISSUES.md`); Guardian's is `PROJECT_STATE.md` + `DECISIONS_LOG.md` + `evidence/` + `approvals/`. The root `AI_MEMORY/`, `docs/AI_HANDOFF.md` and `vault/STATUS.md` describe the root research system and are **not** authoritative for Guardian — this is now stated explicitly in `AI_WORK_PROTOCOL.md:57-58` and was already implicit in the documents' own scope.
2. **The local Guardian state documents stop at D-026 and 2026-11-21, while the tree's own agent-log records an S11 PASS and the remote branch carries D-027–D-032.** `PROJECT_STATE.md:15` ("Phase 4b … acceptance pending") is contradicted by `docs/agent-log/2026-11-21-s11-inspection.md:9` **in the same checkout**. The local `DECISIONS_LOG.md` ends at line 430 with no D-027.
3. **Phase 3 and Phase 4 are independently accepted** (D-022, D-024); Phase 4b is accepted on the remote branch (D-027); Phase 5 entry gates are independently closed (D-032) but **F1–F8 remain 0/100** and PR #8 is unmerged. The operative blocker is no longer technical: it is that **no acceptance decision has been recorded for F1**, although two separate PASS records for `e48729c` (same inspector identity) exist in the local agent-log.
4. **The strongest single contradiction is checkable in one command:** the remote intake says the F1 report digest "has not been recomputed" because bytes/sidecar were unavailable (`PROJECT_STATE.md:16` @ `58878fd`; `PHASE5_PLAN.md:58` @ `58878fd`), yet `docs/PHASE5-F1-INSPECTION-REPORT-e48729c.md` exists in this workspace and hashes **exactly** to the declared `f8b8ae53…9854` (`RUNTIME`). The stated integrity barrier no longer holds.
5. **Correction banners added today (2026-11-26) are themselves partly wrong and partly dangling.** They point to `docs/audit/2026-11-26T122358Z/FULL_AUDIT.md`, which does not exist at audit time (`README.md:18`, `AGENTS.md:51`, `HANDOFF/00:7`, `HANDOFF/01:7`), and `AI_WORK_PROTOCOL.md:33` repeats the "21 commits on the phase-5 branch" error.

---

## 2. Evidence table: document → claim → actual state → verdict

`Verdict` uses the requested vocabulary. `Basis` is the evidence class that establishes the *actual* column.

### 2.1 Root research system

| # | Document (path:line) | Claim it makes about current state | Actual state | Verdict | Basis / evidence |
|---|---|---|---|---|---|
| 1 | `vault/STATUS.md:3` | `Stage: A-1 (MVP-1 core)` | Root docs place the project at A2/A2.5 (`AI_MEMORY/01_STATE.md:3`; `docs/PROJECT_CHARTER_V3.md:56`) | STALE | DOC vs DOC |
| 2 | `vault/STATUS.md:11` and `:16` | "34 unittest tests", "Tests: 34 passed" | `AI_MEMORY/01_STATE.md:6` claims 109; `docs/CURRENT_STATE.md:35` claims 92; `docs/evidence/coverage.md:9-11` lists modules (`fracdiff`, `meta_labeling`, `regime`) that are not part of the A-1 core | CONTRADICTED | DOC vs DOC (count itself UNVERIFIED — suite not run) |
| 3 | `vault/STATUS.md:17` | "Coverage: 99.69% (`docs/evidence/coverage.md`)" | The cited file itself computes **94.92%** (`docs/evidence/coverage.md:20`; 673/709 at `:18`) | CONTRADICTED | RUNTIME arithmetic over cited DOC |
| 4 | `docs/AI_HANDOFF.md:8` | "شاخهٔ کاری: `main`" (working branch: main) | `fix/w1-timezone-validation` @ `a121855`; `main` is not checked out and is not the branch carrying the work | CONTRADICTED | GIT |
| 5 | `docs/AI_HANDOFF.md:9` | Local folder `C:\Users\icFixer.ir\Desktop\ketabkhane-ai-xauusd` | Working directory is `C:\Users\icFixer.ir\Desktop\پروژه ایجنت` | CONTRADICTED | RUNTIME (cwd) |
| 6 | `docs/AI_HANDOFF.md:15` | `docs/PROJECT_CHARTER.pdf` — "سند مادر (نسخهٔ ۱، مرجع اصلی)" (v1 is the primary reference) | `docs/PROJECT_CHARTER_V3.md:4` — "این سند، مرجع الزامات است (جایگزین نسخهٔ ۱٫۰ …)" (this document is the requirements reference, superseding v1.0) | CONTRADICTED | DOC vs DOC |
| 7 | `docs/AI_HANDOFF.md:20` | "۲۲ تصمیم ثبت‌شده" (22 recorded decisions) | 31 `## DEC-2026-` entries (001–025, 027–029, 031–033) | STALE | RUNTIME count over `docs/DECISION_LOG.md` |
| 8 | `docs/AI_HANDOFF.md:89` | Next step **A2.3** (results page), then A3 | `AI_MEMORY/00_START_HERE.md:32` and `AI_MEMORY/01_STATE.md:11` say A2.5; `PROJECT_CHARTER_V3.md:56` marks A2.5 "اولویت فعلی"; A2.3 appears at `:58` only as "در انتظار" (pending), not as the named next step | CONTRADICTED | DOC vs DOC |
| 9 | `docs/AI_HANDOFF.md:99` | "کامیت با پیام انگلیسی و push به `main`" (commit in English and push to main) | Contradicts the repository's own no-push / human-authorised-git discipline (`AI_WORK_PROTOCOL.md:102-110`; root `AGENTS.md` rule 2) and the actual branch | FAILED (as guidance) | DOC vs DOC + GIT |
| 10 | `README.md:41` | UI "Localhost only, no write endpoints" | `src/xauusd_research/ui/server.py:298` implements `do_POST`; `:300-303` routes `POST /runs`. The same README advertises `POST /runs` at `:38` | CONTRADICTED | CODE |
| 11 | `AI_MEMORY/01_STATE.md:2` | "محیط: Linux / Python 3.10" (environment: Linux / Python 3.10) | Windows 10 Pro 19045 (`ایجنت/xauusd-guardian/PROJECT_STATE.md:134`), approved interpreter Python 3.11.8 (`:135`), and `python` on PATH here is **3.13.15** | CONTRADICTED | RUNTIME + DOC |
| 12 | `AI_MEMORY/02_LEDGER.md:18` vs `:24` | Item 12 `ADL.md` = DONE, yet "بعدی" (next) begins "`ADL.md` بساز" (build ADL.md) | `docs/ADL.md` exists with ADL-001…006 | CONTRADICTED (internal) | DOC + CODE-adjacent (file exists) |
| 13 | `docs/CURRENT_STATE.md:16` | "۸۶ آزمون، پوشش ۹۵٫۵۸٪" (86 tests, 95.58% coverage) | Same file says 92 tests at `:35`; coverage file says 94.92% (`docs/evidence/coverage.md:20`); `AI_MEMORY/01_STATE.md:6` says 109 | STALE | DOC vs DOC + RUNTIME arithmetic |
| 14 | `docs/DECISION_LOG.md` DEC-2026-033 | "`graph.json` = ۱۸۳۷ نود/۴۵۷۱ یال با `built_at_commit=1d489dde` برابر HEAD" (1837 nodes / 4571 edges, built_at_commit 1d489dde equal to HEAD) | `graphify-out/graph.json` actually holds **2762 nodes / 5783 links**, `built_at_commit = 15a210a05c16744b9f114b13a86a76871b77b27c`; HEAD is `a121855` | CONTRADICTED | RUNTIME (graph metadata parsed; `GRAPH_REPORT.md`/`graph.html` not read) |
| 15 | `AI_WORK_PROTOCOL.md:33` | "the local tree lacks **21 commits present on the phase-5 branch**" | Phase-5 branch is **85** commits ahead (80 in the Guardian subtree). 21 is the deficit against `origin/fix/w1-timezone-validation`, a different comparison | CONTRADICTED | GIT |
| 16 | `GuardianInspector-Setup-Plan.md:14` | "Source of truth: `docs/PROJECT_CHARTER_V3.md` + D-2 disposition in `…/DECISIONS_LOG.md`" | The root charter is not a Guardian authority; Guardian authority is `PROJECT_STATE.md` + `DECISIONS_LOG.md` + `evidence/` (`README.md:34-35` as originally written; `AI_WORK_PROTOCOL.md:57-58`; D-028:432 for Phase 5) | CONTRADICTED (authority) | DOC vs DOC |
| 17 | `GuardianInspector-Setup-Plan.md:50` | Workspace HEAD `a121855…` with "**12** pre-existing worktree changes" | 40 porcelain entries | STALE | RUNTIME (`git status --porcelain`) |
| 18 | `GuardianInspector-Setup-Plan.md:26` (and `:9`) | PR #8 target = `177cf62…` = `refs/pull/8/head` | `refs/remotes/pr8/head` = `58878fd`; the older `refs/remotes/pr/8` still = `177cf62`. Two PR refs disagree; the plan pins the stale one | STALE | GIT |

### 2.2 Guardian

| # | Document (path:line) | Claim it makes about current state | Actual state | Verdict | Basis / evidence |
|---|---|---|---|---|---|
| 19 | `ایجنت/xauusd-guardian/README.md:30-31` | "Phase 3 … **in progress** … Gate S7 is open. Phase 4 and later are **not authorized**." | Phase 3 ACCEPTED 2026-11-20 (D-022, `DECISIONS_LOG.md:258`); Phase 4 ACCEPTED 2026-11-21 (D-024, `:333`) | CONTRADICTED | DOC (same file's own banner `:3-6` concedes it) |
| 20 | `ایجنت/xauusd-guardian/README.md:34-35` | "where a status line disagrees with `HANDOFF/01_STATE_SNAPSHOT.md`, the handoff snapshot and `evidence/` are authoritative" | The same file's banner `:8-10` declares this rule obsolete and names `PROJECT_STATE.md` + `DECISIONS_LOG.md` + `evidence/` as authority. `PROJECT_STATE.md:3` is dated later than `HANDOFF/01:15` | CONTRADICTED | DOC vs DOC |
| 21 | `ایجنت/xauusd-guardian/PROJECT_STATE.md:3` | "Last updated: 2026-11-21 (Phase 4 closure — ACCEPTED, D-024)" | Remote `PROJECT_STATE.md:3` = 2026-11-24; 80 Guardian-subtree commits separate the two | STALE | GIT + DOC |
| 22 | `ایجنت/xauusd-guardian/PROJECT_STATE.md:15` | "4b Monte Carlo \| **IMPLEMENTED — acceptance pending (D-026)**" | `docs/agent-log/2026-11-21-s11-inspection.md:9` records `VERDICT: PASS — S11 … obtained`; remote D-027:417 records **ACCEPTED** | CONTRADICTED (internally, not only vs remote) | DOC in the same checkout |
| 23 | `ایجنت/xauusd-guardian/PROJECT_STATE.md:16` | "5 Firewall \| NOT STARTED" | Accurate for the local tree (no firewall module — `CODE`), stale for `pr8/head`: `src/guardian/contracts/firewall.py` + 408-line test exist there; remote row reads "ENTRY READY — … ACCEPTANCE PENDING" | STALE (locally true, globally false) | GIT + CODE |
| 24 | `ایجنت/xauusd-guardian/MONTE_CARLO.md:3` | "Status: **implemented and tested; acceptance pending independent inspection (S11)**" | S11 PASS recorded 2026-11-21; D-027 accepts D-026 | STALE | DOC (`docs/agent-log/2026-11-21-s11-inspection.md:9`) |
| 25 | `ایجنت/xauusd-guardian/PHASE3_PLAN.md:3` and `:50` | "Status: **ACTIVE** … S7 review returned BLOCK three times … re-review pending" | D-022 closed S7 and accepted Phase 3 on 2026-11-20 | STALE | DOC (`DECISIONS_LOG.md:258-272`) |
| 26 | `ایجنت/xauusd-guardian/PHASE4_PLAN.md:3` | "Status: **AUTHORISED 2026-11-21**" (and nothing later) | D-024 accepted Phase 4 the same day; the plan never records acceptance | STALE (incomplete) | DOC (`DECISIONS_LOG.md:333-355`) |
| 27 | `ایجنت/xauusd-guardian/PHASE2_PLAN.md:17` | "Working tree \| **27 dirty paths** (11 M, 16 ??)" | 40 entries (11 M, 29 ??) | STALE | RUNTIME |
| 28 | `ایجنت/xauusd-guardian/CHANGELOG.md:3` | Latest release `[0.3.0] — 2026-11-05 — Phase 2: market data` | Phase 3 (D-022), Phase 4 (D-024), 4b (D-027) and Phase-5 entry work all postdate it; no changelog entry exists for any of them | STALE | DOC + GIT |
| 29 | `ایجنت/xauusd-guardian/HANDOFF/00_READ_ME_FIRST.md:40-48` | "Phase 3 … is **in progress**" … "Phase 4 and everything after it is **NOT AUTHORIZED**" | D-022/D-024 accepted both | STALE (banner `:3-12` says so) | DOC |
| 30 | `HANDOFF/00_READ_ME_FIRST.md:73` | "`pytest -q` … expect **279 passed**" | 302 at Phase 3, 331 at Phase 4, 361 after Monte Carlo (`PROJECT_STATE.md:188,211,15`); remote suite 443 (`docs/agent-log/2026-11-24-pr8-f1-e48729c-review.md:7-11`) | STALE | DOC |
| 31 | `HANDOFF/00_READ_ME_FIRST.md:105` | "`origin/fix/w1-timezone-validation` is in sync as of `f3f6644` (pushed 2026-11-12)" | 3 ahead / 21 behind `origin/fix/w1-timezone-validation` | CONTRADICTED | GIT |
| 32 | `HANDOFF/00_READ_ME_FIRST.md:110` | "The next authorized gate is **S7**" | S7 closed inside D-022; the frontier is F1 acceptance / F2–F8 under D-028/D-032 | STALE | DOC |
| 33 | `HANDOFF/01_STATE_SNAPSHOT.md:3-5` | "Snapshot written **2026-11-15**, after seven S7 rounds … **S7 PASS is still not claimed**" | S7 PASS obtained 2026-11-20 (D-022) | STALE (historical by its own banner `:1-9`) | DOC |
| 34 | `HANDOFF/02_ROADMAP.md:6`, `:16`, `:38` | "Phase 3 gate map (**current phase**)"; S7 "re-review pending"; "Phase 4 is **not authorized**" | D-022/D-024 | STALE | DOC |
| 35 | `HANDOFF/03_AGENT_PROTOCOL.md:37`, `:44`, `:71` | Default branch `fix/w1-timezone-validation`; "in sync with `origin` as of `f3f6644`"; "Full suite is ~45 s and **267 tests**" | Branch is the checked-out one but 3/21 divergent; suite ≥ 331 (documented) / 443 (remote claim) | CONTRADICTED | GIT + DOC |
| 36 | `HANDOFF/04_PROMPT_TEMPLATES.md:19` | "HEAD must be `9a3b53af…`" | HEAD is `a121855` | CONTRADICTED | GIT |
| 37 | `HANDOFF/04_PROMPT_TEMPLATES.md:74` | "Phase 4 is **not** authorized. Do not write code." | D-024 accepted Phase 4; the template would block an accepted phase | STALE | DOC |
| 38 | `ایجنت/xauusd-guardian/approvals/README.md:24-28` | Record table lists only A-01…A-05 | `approvals/` contains A-01, A-02, A-03, A-06, A-07, A-08 locally; `A-09.json` exists on `58878fd` (cited by D-030:456) | STALE | RUNTIME (`ls`) + GIT |
| 39 | `ایجنت/xauusd-guardian/DECISIONS_LOG.md` (ends line 430, D-026) | Implicitly, the decision record is complete up to now | D-027–D-032 exist only on `58878fd`; the local file contains no D-027 despite the local tree carrying the S11 evidence commit `8a33cdd` | STALE (incomplete) | GIT |
| 40 | `ایجنت/xauusd-guardian/AGENTS.md:3` | "Other user projects (e.g. `ketabkhane-ai-xauusd`) are out of scope and must never be touched" | `ketabkhane-ai-xauusd` **is** this repository; the same file reconciles this at `:40-44` | CONTRADICTED (resolved in-file) | GIT (remote URL) + DOC |
| 41 | `PROJECT_STATE.md:200` vs `:125` (+ D-032:509) | Ticket `PHASE2-CLOCK-RECHECK-1` has a **PASS** (2026-11-20, evidence `920cfef6…2588`) *and* an "attempt 1 **BLOCKED**" note (2026-11-21), while D-032:509 says it "remains OPEN" | Three incompatible statuses in force; no decision explains why the 2026-11-20 PASS did not close the ticket | CONTRADICTED (unresolved) | DOC vs DOC |
| 42 | Correction banners: `README.md:18`, `AGENTS.md:51`, `HANDOFF/00:7`, `HANDOFF/01:7` | "Verified state on 2026-11-26: `docs/audit/2026-11-26T122358Z/FULL_AUDIT.md`" | That file does not exist at audit time | UNVERIFIED (dangling reference) | RUNTIME (`Test-Path` = False) |

---

## 3. Authority map: Guardian vs the root research system

### 3.1 Where Guardian's authority is stated

| Statement | Location | Notes |
|---|---|---|
| Phase table lives in `PROJECT_STATE.md`; handoff snapshot + `evidence/` override status lines | `ایجنت/xauusd-guardian/README.md:34-35` | **Self-contradicted by the same file's banner** at `:8-10` |
| Authority = `PROJECT_STATE.md` + `DECISIONS_LOG.md` + `evidence/`; HANDOFF is historical | `README.md:8-10` (banner, uncommitted, added 2026-11-26) | Consistent with `AGENTS.md:46-53` |
| For Phase 5, `PHASE5_PLAN.md` is controlling | D-028 @ `58878fd`, `DECISIONS_LOG.md:432` | `PHASE5_PLAN.md` is **absent from the local tree** (present on remote) |
| Guardian authority = `PROJECT_STATE.md`, `DECISIONS_LOG.md`, `evidence/`, `approvals/`; root docs "not authoritative for Guardian's state" | `AI_WORK_PROTOCOL.md:44-58` | New, **untracked** file (created 2026-11-26) claiming precedence over project rulebooks (`:13-18`) |

Conclusion: **the authority claim itself is documented in four places, with one internal inconsistency.** The newest statement (`AI_WORK_PROTOCOL.md §2`, restated in the README banner) is the only one that matches the evidence: Guardian's state is carried by `PROJECT_STATE.md` + `DECISIONS_LOG.md` + `evidence/`. But neither of those files, *as present in the local tree*, is current (rows 21–23, 39). The current Guardian record lives on `58878fd`.

### 3.2 Where the root research system's authority is stated

| Statement | Location |
|---|---|
| "`CURRENT_STATE.md` منبع یگانه است" (CURRENT_STATE is the single source) | `AI_MEMORY/00_START_HERE.md:20` |
| "Authoritative state: `docs/CURRENT_STATE.md`" | `vault/STATUS.md:6` |
| "این سند، مرجع الزامات است (جایگزین نسخهٔ ۱٫۰ …)" | `docs/PROJECT_CHARTER_V3.md:4` |
| Document conflicts are resolved in `DECISION_LOG.md` | `docs/PROJECT_CHARTER_V3.md:30` |
| Reading order starts at `PROJECT_CHARTER.pdf` **v1**, "مرجع اصلی" | `docs/AI_HANDOFF.md:15` — **conflicts with the charter's own line 4** |

### 3.3 Is the root set authoritative for Guardian? — No.

Verified, not merely asserted:

- The root documents describe a different artefact set: `src/xauusd_research/` (`docs/AI_HANDOFF.md:33-40`), phases A/A2/A3 (`PROJECT_CHARTER_V3.md:52-62`), strategy `ma_100_400` (`CURRENT_STATE.md:7-12`). Guardian has its own tree, its own phase numbering (0–11), its own decision IDs (D-0xx) and its own interpreter pin.
- The root documents never claim Guardian's phase state. `ایجنت/` appears in root docs only as a **graph/quarantine boundary** — `docs/AI_HANDOFF.md:83` ("نودهای `legacy/` و `ایجنت/` فقط سرنخ‌اند؛ import/execute/ویرایش ممنوع") and `docs/DECISION_LOG.md:153` — and once as an unrelated word in `PROJECT_CHARTER_V3.md:112`.
- Guardian's own `AGENTS.md:3` puts "other user projects" out of scope and `:40-44` reconciles that the repository is shared while the *projects* are not.
- The single cross-boundary claim is wrong: `GuardianInspector-Setup-Plan.md:14` names the root charter as a Guardian "source of truth" (row 16).

**Verdict:** the suspicion in the brief is confirmed — root `AI_MEMORY/`, `docs/AI_HANDOFF.md` and `vault/STATUS.md` are **not** authoritative for Guardian. They are also not reliable for the root project's own current state (rows 1–13).

---

## 4. Operational guidance that is now wrong

Quoted exactly. Each is a candidate for correction or supersession; none should be followed as written.

### 4.1 Wrong branch

| # | Quote | Location | Why it is wrong |
|---|---|---|---|
| B1 | "شاخهٔ کاری: `main` \| شاخهٔ کمکی: `stage-0/legacy-import` (آینهٔ main)" | `docs/AI_HANDOFF.md:8` | `main` is not checked out; the work is on `fix/w1-timezone-validation`, and the Phase-5 frontier is on `work/guardian-phase5-entry-20261123` (remote only) |
| B2 | "Work on `fix/w1-timezone-validation` unless a human names another branch." | `HANDOFF/03_AGENT_PROTOCOL.md:37` | Names the right local branch but as a *default*, with no warning that it is 3 ahead / 21 behind its upstream and 85 behind the Phase-5 branch |
| B3 | "- The branch is in sync with `origin` as of `f3f6644` (2026-11-12)." | `HANDOFF/03_AGENT_PROTOCOL.md:44` | False: 3 ahead / 21 behind |
| B4 | "`origin/fix/w1-timezone-validation` is in sync as of `f3f6644` (pushed 2026-11-12)." | `HANDOFF/00_READ_ME_FIRST.md:105` | Same falsehood |
| B5 | "HEAD must be `9a3b53af95267c6ecaeca6b567006f671786ecd7`" | `HANDOFF/04_PROMPT_TEMPLATES.md:19` | HEAD is `a121855`; following this would demand a checkout the rules forbid |
| B6 | "کامیت با پیام انگلیسی و push به `main`." | `docs/AI_HANDOFF.md:99` | Push to `main` is prohibited by the shared protocol and by Guardian's git discipline |

### 4.2 Wrong path

| # | Quote | Location | Why it is wrong |
|---|---|---|---|
| P1 | "پوشهٔ محلی: `C:\Users\icFixer.ir\Desktop\ketabkhane-ai-xauusd`" | `docs/AI_HANDOFF.md:9` | The workspace is `…\Desktop\پروژه ایجنت` |
| P2 | "Source of truth: `docs/PROJECT_CHARTER_V3.md` + D-2 disposition in `ایجنت/xauusd-guardian/DECISIONS_LOG.md` @ `177cf62`" | `GuardianInspector-Setup-Plan.md:14` | Points a Guardian inspection at the root charter, and at a superseded commit |
| P3 | "`C:\Python311\python.exe` (3.11.8, pytest 9.2.0)" as *the* approved interpreter | `HANDOFF/00_READ_ME_FIRST.md:70` | Still the approved interpreter (`PROJECT_STATE.md:135`), but `python` on PATH is 3.13.15 — the guidance does not say which one a bare `python` resolves to, and `AI_MEMORY/01_STATE.md:2` claims 3.10 |
| P4 | "Verified state on 2026-11-26: `docs/audit/2026-11-26T122358Z/FULL_AUDIT.md`" | `README.md:18`, `AGENTS.md:51`, `HANDOFF/00:7`, `HANDOFF/01:7` | File absent at audit time |

### 4.3 Wrong workflow

| # | Quote | Location | Why it is wrong |
|---|---|---|---|
| W1 | "where a status line disagrees with `HANDOFF/01_STATE_SNAPSHOT.md`, the handoff snapshot and `evidence/` are authoritative" | `README.md:34-35` | Inverted: `HANDOFF/01` is a 2026-11-15 snapshot; following this resurrects S7-pending state |
| W2 | "The next authorized gate is **S7**." | `HANDOFF/00_READ_ME_FIRST.md:110` | S7 closed in D-022; the next decisions are F1 acceptance and F2–F8 |
| W3 | "Phase 4 is **not** authorized. Do not write code." | `HANDOFF/04_PROMPT_TEMPLATES.md:74` | Phase 4 was authorised (D-023) and accepted (D-024) |
| W4 | "Other user projects (e.g. `ketabkhane-ai-xauusd`) are out of scope and must never be touched." | `AGENTS.md:3` | The named repo *is* this repo; only the projects are separate (`:40-44`) |
| W5 | "`pytest -q` … expect **279 passed**" / "~45 s and **267 tests**" | `HANDOFF/00:73` / `HANDOFF/03:71` | Both far below the documented 302/331/361 and the remote 443 |
| W6 | "Phase 3 (analysis & strategy) is **in progress** … Phase 4 and later are **not authorized**." | `README.md:30-31` | D-022 and D-024 accepted both |

### 4.4 Wrong phase

| # | Quote | Location | Why it is wrong |
|---|---|---|---|
| F1 | "Status: **ACTIVE** — S1–S5 PASS; S6 PASS … S7 review returned BLOCK three times … **re-review pending**." | `PHASE3_PLAN.md:3` | Phase 3 accepted 2026-11-20 (D-022) |
| F2 | "4b Monte Carlo \| **IMPLEMENTED — acceptance pending (D-026)**" | `PROJECT_STATE.md:15` | S11 PASS exists in this checkout; D-027 accepts it on the remote |
| F3 | "5 Firewall \| NOT STARTED" | `PROJECT_STATE.md:16` | True locally, false for `pr8/head` (F1 contracts implemented, acceptance pending) |
| F4 | "Status: **implemented and tested; acceptance pending independent inspection (S11)**." | `MONTE_CARLO.md:3` | S11 PASS obtained 2026-11-21 |
| F5 | "Phase 3 gate map (**current phase**)" | `HANDOFF/02_ROADMAP.md:6` | Phase 3 is closed |
| F6 | "Stage: A-1 (MVP-1 core)" | `vault/STATUS.md:3` | Root project is at A2/A2.5 |

### 4.5 Wrong next action

| # | Quote | Location | Why it is wrong |
|---|---|---|---|
| N1 | "گام بعدی طبق `docs/ROADMAP.md`: **A2.3**" | `docs/AI_HANDOFF.md:89` | Charter: A2.5 is current priority (`PROJECT_CHARTER_V3.md:56`); A2.3 is listed only as "در انتظار" / pending (`:58`), not as the next action |
| N2 | "`A2.5` — ماژول اعتبارسنجی آماری" | `AI_MEMORY/00_START_HERE.md:32` | Consistent with the charter, but `AI_MEMORY/02_LEDGER.md:24` still says the next action is to build `ADL.md`, which already exists (`:18`) |
| N3 | "1) `ADL.md` بساز (سند پنجم الزامی)." | `AI_MEMORY/02_LEDGER.md:24` | `docs/ADL.md` exists with six entries |
| N4 | "The next authorized gate is **S7**." | `HANDOFF/00:110` | Duplicate of W2 — the most-repeated stale next action in the pack |

---

## 5. Decision chain: D-022 → D-024 → D-027 → D-028 → D-032

All quotes below are from `git show 58878fd:ایجنت/xauusd-guardian/DECISIONS_LOG.md` (520 lines). Line numbers are **remote-blob** lines and are marked `@58878fd`. In the local tree the file stops at line 430 with D-026.

### D-022 — Phase 3 accepted (2026-11-20) · `:243-272`

- **What it decided:** "**Phase 3 ACCEPTED.** Basis: an inspector execution run entirely under the `GuardianInspector` token (standard local account, non-admin, member of `Users` only, explicit deny of every write-class right on the frozen snapshot … ACL inheritance check 146 objects / 0 problems) against revision `1d489dde + c4bb3356…` (120 files …). Results: junit **302 tests / 0 failures / 0 errors** … `journal_mode=wal` + `synchronous=2`" (`:245-251`).
- **Independent acceptance recorded?** **Yes.** Named inspector token; every write-class right explicitly denied and verified by the inspector's own access-mask probes; manifest reproduced before/after. Verdict `PASS`.
- **Blockers carried forward:** D-019 formally DEFERRED (`:265-269`); `PHASE2-CLOCK-RECHECK-1` split out as a separate open ticket (`:270-272`); F2/F3 recorded ADVISORY in the phase row (`PROJECT_STATE.md:13`).
- **Caveat:** acceptance is pinned by a *manifest hash*, not a commit id — "no commit/push; acceptance pinned by the manifest hash above, not by a commit id" (`PROJECT_STATE.md:231`). That is legitimate but means the accepted artefact is not retrievable from Git alone.

### D-024 — Phase 4 accepted (2026-11-21) · `:318-355`

- **What it decided:** "**Phase 4 ACCEPTED.** Basis: an inspector execution run entirely under the `GuardianInspector` token … against commit `15a210a05c16744b9f114b13a86a76871b77b27c` … snapshot manifest `e939719f…6ca1` (124 files) … `git diff 15a210a -- <Guardian subtree>` empty" (`:320-325`).
- **Independent acceptance recorded?** **Yes.** `DESKTOP-2NLF7CP\GuardianInspector`, six/six probes DENIED, 247 ACL objects / 0 problems, junit 331/0/0; the 31/31 contract-probe result is recorded at `PROJECT_STATE.md:14`.
- **Blockers:** R1 (harness provenance shared with implementer sessions) and R2 carried as disclosed residuals (`:343-349`); D-019 unchanged; Phase 5 "remains NOT STARTED and requires explicit human authorization" (`:350-351`).
- **Note:** D-024 explicitly closes the S7 gap D-023 had recorded ("S7 is not obtained… implemented but unaccepted", `:301-302`).

### D-027 — Phase 4b Monte Carlo accepted (2026-11-21) · `:417-426`

- **What it decided:** "**Decision.** D-026 is **ACCEPTED**. Its pre-registered acceptance criteria remain unchanged; criterion 11 is satisfied by the independent S11 PASS." (`:419`). Inspected revision `701a4dd…`; snapshot `0eadf45e…` (128 files); inspector `DESKTOP-2NLF7CP\GuardianInspector`, six of six write probes DENIED, ACL 253 objects / 0 problems; "Full suite: 361 tests … 30 Monte Carlo cases" (`:423`).
- **Independent acceptance recorded?** **Yes**, per the text; evidence cited to `docs/agent-log/2026-11-21-s11-inspection.md` (published in `8a33cdd`) with primary SHA `7735b6a5…` and JUnit SHA `91bb5ab6…`.
- **Consistency check (this audit):** the cited agent-log exists locally and records `VERDICT: PASS` at line 9. So D-027's evidentiary basis is present **in this checkout**, even though D-027 itself is not.
- **Blockers:** `PHASE2-CLOCK-RECHECK-1` remains OPEN; D-019 DEFERRED; "does not authorize Phase 5, live trading, order execution, PR merge" (`:425`).

### D-028 — Phase 5 scope and weighted acceptance (2026-11-21) · `:429-437`

- **What it decided:** scope + frozen weights — "F1=10, F2=12, F3=12, F4=15, F5=15, F6=15, F7=13, F8=8 (total 100)" (`:433`), with "A gate earns its weight only after a genuinely independent read-only Inspector PASS on a frozen snapshot. In-progress, blocked, failed, and unverified work earns zero." (`:434`).
- **Independent acceptance recorded?** **N/A** — this is a scope/weight decision, not an acceptance.
- **Entry blockers named:** "D-008 remains ACCEPTED_PROVISIONAL until a hermetic, hash-verified, reproducible environment and full verification evidence are recorded. Redaction bypass remediation and nested AGENTS scope clarification are required before Phase 5 implementation begins." (`:435`). All three were later satisfied (AP-7, D-031, D-032).

### D-032 — Phase 5 Gate 2 closed (2026-11-24) · `:504-511`

- **What it decided:** "The current D-008 / Phase 5 Gate 2 preflight component is **CLOSED / MET** on the exact current PR #8 evidence. This supersedes D-031 only for its then-current Gate 2 status" (`:506`). Preflight `1d80668e…`, 9/9 checks PASS; independent review by `GuardianInspector`, report `ced929a1…`, result `fa07fc49…`, verdict `PHASE5_ENTRY_READY` (`:507-508`).
- **Independent acceptance recorded?** **Yes for the entry gate**, not for any F-gate: "F1-F8 remain NOT STARTED (0/100). No merge, Phase 5 implementation, DEMO activation, order construction/submission, LIVE trading, or authorization expansion" (`:510`).
- **Blockers still open at D-032:** D-4 OPEN/ADVISORY; D-2 owner-accepted, no ACL remediation; D-3 preserved/unused; D-019 DEFERRED; `PHASE2-CLOCK-RECHECK-1` OPEN (`:509`); and "A fresh independent inspection of the exact post-D-032 commit is still required before merge or Phase 5 implementation" (`:511`).

### F1 intake — administrative record (2026-11-24) · `:513-520`

- "**No acceptance decision is made here.** F1 remains **0/10 / INDEPENDENT ACCEPTANCE PENDING**; F2-F8 remain NOT STARTED; Phase 5 remains 0/100." (`:519`).
- Stated reason: "original report bytes and detached sidecar were not provided as files; the declared digest could not be recomputed" (`:517`).

**Chain integrity assessment.** Each phase acceptance in the chain cites a named inspector identity, a frozen snapshot hash, access probes, and a test run — the pattern is consistent and auditable. The weaknesses are: (i) acceptance pinned to hashes whose artefacts are "local/gitignored" (`D-031:495`), so an auditor cannot re-derive them from Git; (ii) the same person/preparer identity prepared the harness (R1 in D-024, disclosed); (iii) **no decision closes F1**, so the chain stops one step short of what the code on `pr8/head` actually implements.

---

## 6. The five specific claims: truth values

### (a) "F1 implementation exists but independent acceptance is pending"

**Verdict: TRUE on the remote, FALSE as a statement about the local tree, and the reason given for "pending" is no longer valid.**

| Element | Truth | Evidence |
|---|---|---|
| Implementation exists | **Yes — only on `58878fd`**: `ایجنت/xauusd-guardian/src/guardian/contracts/firewall.py` (310 lines) + `tests/unit/test_firewall_contracts.py` (408 lines) | `GIT`: `git diff --stat 8a33cdd 58878fd -- …/src …/tests` |
| Implementation in local tree | **No** — no `firewall` module under `src/guardian/contracts/` | `CODE`: directory listing of 25 `.py` files, none named `firewall*` |
| Independent inspection exists | **Yes, twice** (same inspector identity, separate records): `37880429` BLOCK (16 FAIL), `40250a6` BLOCK (3 FAIL), `e48729c` **PASS** in two separate records (`docs/agent-log/2026-11-24-pr8-f1-e48729c-review.md:12`; `…final-acceptance.md:8`) | `DOC` (agent-log, mirrored byte-identically) |
| Acceptance recorded | **No** — remote states 0/10 pending; no D-033/F1 entry exists | `GIT`: `DECISIONS_LOG.md:519` @ `58878fd`; `PROJECT_STATE.md:16` @ `58878fd` |
| Stated acceptance barrier | "declared digest could not be recomputed" because bytes/sidecar unavailable | `DECISIONS_LOG.md:517` @ `58878fd`; `PHASE5_PLAN.md:58` @ `58878fd` |
| Barrier as of this audit | **Removed**: `docs/PHASE5-F1-INSPECTION-REPORT-e48729c.md` (9,958 B, untracked, created 2026-11-24 22:57:57) hashes to `f8b8ae53f70b1112fa36d5b2c822ffcd433ad0d86ee105891b3485e2d2d29854`; its `.sha256` sidecar says the same and also verifies | `RUNTIME`: `Get-FileHash` (computed `F8B8AE53…9854`) |

**Caveats that must travel with this finding:** the report and sidecar are **untracked** (`??` in `git status`), so Git does not authenticate their provenance or arrival time; the sidecar was written 27 s after the report and is therefore not independent of it; and the digest match proves *correspondence to the declared value*, not *authenticity of the inspector*. Also, the report's internal claims (66 focused tests, 443 full suite, 102/102 harness) were **not re-executed by this audit** (`UNVERIFIED` here).

### (b) "F2–F8 are not accepted"

**Verdict: TRUE.**

- `PHASE5_PLAN.md:46` @ `58878fd`: each F-gate "requires … independent read-only Inspector PASS on a frozen snapshot. Developer self-approval is prohibited."
- `PROJECT_STATE.md:16` @ `58878fd`: "F1 remains **0/10 accepted points** … F2-F8 remain NOT STARTED; Phase 5 accepted completion remains 0/100."
- `DECISIONS_LOG.md:510` @ `58878fd`: "F1-F8 remain NOT STARTED (0/100)."
- `docs/agent-log/2026-11-24-pr8-f1-37880429-review.md:30`: "F2 has not started".
- Code: only F1 contracts exist; there is no `firewall_process/`, no policy/authorization module, no kill switch (`GIT`: `ls-tree` of `58878fd` — the only `firewall*` source file is `contracts/firewall.py`).

No F2–F8 acceptance record exists anywhere in scope.

### (c) "HANDOFF/00 and 01 hold historical state"

**Verdict: TRUE.**

- Both carry explicit, dated banners: `HANDOFF/00:1` ("SUPERSEDED … banner added 2026-11-26") and `HANDOFF/01:1` ("HISTORICAL SNAPSHOT … banner added 2026-11-26").
- `HANDOFF/01:3-5`: "Snapshot written **2026-11-15**, after **seven** S7 rounds … **S7 PASS is still not claimed**" — five days and one accepted phase before D-022.
- `HANDOFF/00:40-48` still describes Phase 3 in progress and Phase 4 unauthorised.

**One inaccuracy inside the banner itself:** `HANDOFF/01:4-5` asserts "`PROJECT_STATE.md` explicitly claims authority over this file". It does not; `README.md:34-35` says the reverse ("the handoff snapshot and `evidence/` are authoritative"). The banner's *conclusion* is right, but its stated warrant is wrong, and that matters because it substitutes one unsupported authority claim for another.

### (d) "HANDOFF/03 holds obsolete branch/workflow instructions"

**Verdict: TRUE, with one nuance.**

- Obsolete: `:44` "The branch is in sync with `origin` as of `f3f6644` (2026-11-12)" — actually 3 ahead / 21 behind (`GIT`); `:71` "Full suite is ~45 s and **267 tests**" — documented suite is 302/331/361, remote 443; `:127` stop condition "you would have to commit, push, fetch or rewrite history to proceed" is fine, but `:37`'s default-branch instruction has no staleness warning.
- Nuance: the branch it names (`fix/w1-timezone-validation`) **is** the one checked out. So the instruction is not "wrong branch" in the literal sense; it is wrong as a *default for current work*, because the Phase-5 frontier is 85 commits away on another branch.
- The banner at `:1-15` already lists these, and its own `:9` repeats the 21-commits confusion ("21 commits behind origin") — correct for the upstream, misleading next to a Phase-5 sentence.

### (e) "Root AI handoff files describe a separate research project"

**Verdict: TRUE.**

- `AI_MEMORY/00_START_HERE.md:3-6`: mission = "ساخت یک پلتفرم مستقل و قابل ممیزی پژوهش کمی برای XAUUSD: از دادهٔ خام تا استراتژی قابل اعتبارسنجی" (an independent auditable quantitative research platform, raw data → validated strategy).
- `docs/AI_HANDOFF.md:33-40`: file map is `src/xauusd_research/…`, `tests/`, `scripts/`, `config/`, `docs/evidence/` — no Guardian path.
- `vault/STATUS.md:9-13`: delivered artefacts are `src/xauusd_research/`, `tests/`, `scripts/quality.py`.
- Root docs mention `ایجنت/` only as a graph/search quarantine boundary (`docs/AI_HANDOFF.md:83`; `docs/DECISION_LOG.md:153`) — never as state they govern.
- Guardian confirms the separation from its side: `AGENTS.md:40-44`.

**Caveat:** the separation is stated most explicitly in `AI_WORK_PROTOCOL.md:44-58`, an **untracked file created today**, so it has no committed authority yet. And `GuardianInspector-Setup-Plan.md:14` violates the separation by naming the root charter as a Guardian source of truth.

---

## 7. Unverified, not run, or outside this stream

| Item | State | Why |
|---|---|---|
| Actual test counts (root 34/86/92/109; Guardian 279/302/331/361/443/377/374) | **UNVERIFIED** | Test execution is a separate stream and was prohibited here. Counts above are *documented* or *claimed in evidence files*, never re-run. |
| Coverage 94.92% vs 95.58% vs 99.69% | **94.92% VERIFIED as the number printed in `docs/evidence/coverage.md:20`**; which run produced it is `UNVERIFIED` | Arithmetic over the cited table only |
| F1 report authenticity / inspector identity | **UNVERIFIED** | Report bytes verify to the declared digest, but the file is untracked; identity claims inside it were not re-executed |
| CI runs `45452649612`, `45452649554` | **UNVERIFIED here** | No network calls permitted in this stream |
| `PHASE5_PLAN.md`, `PHASE12_DEMO_EXECUTION_PLAN.md`, `evidence/external-inspector/…REGISTRATION.md`, `A-09.json` | **ABSENT locally**, present on `58878fd` | `GIT`: `cat-file -e` |
| `docs/audit/2026-11-26T122358Z/FULL_AUDIT.md` | **ABSENT at audit time** | `RUNTIME`: `Test-Path` = False |
| Why the 2026-11-20 clock PASS did not close `PHASE2-CLOCK-RECHECK-1` | **UNRESOLVED** | No decision explains it; D-025/D-032 simply assert OPEN |
| `legacy/source/`, `ایجنت/` code execution | **NOT RUN — prohibited** | Scope boundary |

---

## 8. Recommended corrections (ordered by risk of misleading the next agent)

1. **Guardian:** one authoritative status line, in `PROJECT_STATE.md`, regenerated from `58878fd`, with the phase rows for 4b (ACCEPTED, D-027) and 5 (entry gates MET; F1 0/10 pending). Then delete or date-stamp every competing status paragraph (`README.md:30-31`, `HANDOFF/00:40-48`, `HANDOFF/01:3-5`, `HANDOFF/02:6/16/38`, `PHASE3_PLAN.md:3`, `PHASE4_PLAN.md:3`, `MONTE_CARLO.md:3`, `CHANGELOG.md:3`).
2. **Guardian:** record the F1 acceptance decision explicitly — either accept on the now-verifiable digest, or state a *new*, still-valid reason for withholding. The current reason ("bytes/sidecar unavailable") is demonstrably false in this workspace.
3. **Guardian:** reconcile `PHASE2-CLOCK-RECHECK-1` — a PASS at `PROJECT_STATE.md:200` and an OPEN status at `:125`/D-032:509 cannot both be current.
4. **Root:** fix `vault/STATUS.md:3/11/17` (stage, test count, and the 99.69% claim that its own cited file contradicts) or retire the file to `vault/archive/`.
5. **Root:** resolve the charter-version conflict — `docs/AI_HANDOFF.md:15` must point at `PROJECT_CHARTER_V3.md`, not the v1 PDF.
6. **Root:** correct `docs/AI_HANDOFF.md:8/9/20/89/99` (branch, path, decision count, next action, push-to-main).
7. **Cross-cutting:** replace the "21 commits" phrasing in `AI_WORK_PROTOCOL.md:33` with the two real numbers (21 behind `origin/fix/…`; 85 behind `pr8/head`, 80 in the Guardian subtree); fix or create the four `FULL_AUDIT.md` references.
8. **Cross-cutting:** remove `GuardianInspector-Setup-Plan.md:14`'s claim that the root charter is a Guardian source of truth; and refresh its target (`177cf62` → actual `pr8/head`) and its dirty-count (`12` → 40).

---

## 9. Limitations of this report

- Every "actual state" cell is backed by `CODE`, `GIT`, or `RUNTIME` evidence produced in this session, except the rows whose `Basis` column reads only "DOC vs DOC" (1, 6, 8, 19, 20, 25, 26, 29, 33, 34, 37). Those rows establish an **internal contradiction between documents**, not which document is right — in each case the resolution requires the fresher artefact, which is named in the "Actual state" column where it exists.
- Remote content was read only through `git show`/`ls-tree`/`rev-list`. Nothing was checked out, fetched, staged, committed, or pushed.
- The audit did not read `graphify-out/GRAPH_REPORT.md` or `graph.html`; the graph finding (row 14) comes from parsing `built_at_commit` and counts directly out of `graph.json`.
- No agent-log entry was written for this task, because this stream's write scope was restricted to `docs/audit/2026-11-26T122358Z/evidence/`. Root `AGENTS.md` rule 9 therefore still requires a mirrored entry under `docs/agent-log/` **and** `ایجنت/agent-log/` — this file is the evidence body that entry should cite.

## 10. Re-verification commands (read-only)

```powershell
git rev-parse HEAD
git rev-list --left-right --count "HEAD...origin/fix/w1-timezone-validation"   # 3   21
git rev-list --left-right --count "HEAD...pr8/head"                            # 3   85
git ls-tree -r --name-only 58878fd -- "ایجنت/xauusd-guardian/src/guardian/contracts"
git show 58878fd:ایجنت/xauusd-guardian/DECISIONS_LOG.md | Select-String '^## D-0'
(Get-FileHash docs/PHASE5-F1-INSPECTION-REPORT-e48729c.md -Algorithm SHA256).Hash  # F8B8AE53…9854
$env:PYTHONDONTWRITEBYTECODE='1'; python -c "import json;d=json.load(open('graphify-out/graph.json',encoding='utf-8'));print(len(d['nodes']),len(d['links']),d['built_at_commit'])"
Test-Path docs/audit/2026-11-26T122358Z/FULL_AUDIT.md                            # False at audit time
```
