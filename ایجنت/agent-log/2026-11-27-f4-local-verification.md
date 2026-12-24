# 2026-11-27 — F4 local verification: restricted worker and authenticated IPC

- ROLE: Developer · ACTOR: AutoClaw Developer session; Windows token `desktop-2nlf7cp\icfixer.ir`,
  Medium integrity, non-elevated
- SCOPE: Allowed — fetch the F4 branch read-only, freeze it in a detached worktree, run the focused and
  full suites, run the pinned independent harness locally, diagnose failures, fix F4 code/tests/harness,
  commit on a local branch, write audit evidence. Forbidden and honoured — any branch switch of the main
  worktree, any push/merge/PR change, any F2/F5 work, any ACL weakening, any deletion of evidence, any
  MT5/order/account/LIVE contact.
- BASE: starting HEAD `0f6bf6ad6ee5e760eab44995df40891f5c866213` (= `refs/pull/10/head`), fetched into
  detached worktree `C:\GuardianF4\cand-0f6bf6a` (433 tracked files, clean) · main worktree untouched at
  `a121855` / `fix/w1-timezone-validation`
- CHANGED (final commit `7a6fa0c`, parent `c3a796c`, base `0f6bf6a`):
  - `ایجنت/xauusd-guardian/src/guardian/firewall/launcher.py` — `ca382349…4e71` (6,878 B)
  - `ایجنت/xauusd-guardian/src/guardian/firewall/worker_security.py` — `b3012f34…f75f` (12,147 B)
  - `ایجنت/xauusd-guardian/tests/unit/test_firewall_ipc.py` — `6eaf7221…d27d` (2,507 B)
  - `ایجنت/xauusd-guardian/tests/unit/test_firewall_worker.py` — `c83e3b3c…3c66` (1,941 B)
  - `.github/guardian-inspector/f4_inspector.py` — `9b6d07ee…9dd9` (8,804 B)
  - Local branch `work/guardian-phase5-f4-worker-20261127` moved to `7a6fa0c`; **origin unchanged**
- TESTS:
  - focused F4 (`test_firewall_ipc.py` + `test_firewall_worker.py`) → exit **0**, **12 passed**
  - full Guardian suite → exit **0**, **518 passed** (F3 baseline 506 + 12)
  - `compileall -q src scripts tests` → exit **0**
  - pinned+fixed harness on a frozen `git archive` of `7a6fa0c` → exit **0**, **PASS**:
    6 black-box probes (0 failures, 0 errors, 1 skipped), mutation **detected**, static findings **0**,
    frozen manifest (266 files, `9ede1d5b…d03f`) and archive (`074e94c6…e7b2`) both stable
  - before-fix baselines preserved: `TimeoutError` at `server.accept()` on `0f6bf6a`; mutation `FAIL`
    with the pinned harness on `c3a796c`
- VERDICT: `PASS` for developer-side verification — **F4 acceptance NOT claimed (0/15)**.
  The independent GitHub Inspector did not run: it requires creating a local account and rewriting
  ACLs, which needs administrator rights this session does not hold.
- EVIDENCE: `docs/audit/2026-11-27-f4-verification/F4_VERIFICATION.md` · per-file digests in
  `docs/audit/2026-11-27-f4-verification/EVIDENCE.sha256` ·
  `evidence/harness-final-7a6fa0c.json` (PASS), `evidence/harness-c3a796c-pinned-harness.json` (BLOCK),
  `evidence/harness-before-0f6bf6a.json` (BLOCK)
- REMAINING: (1) the workflow pins the harness at `2650f036`, which predates the mutation-control fix;
  the pin must move to a published harness commit (cherry-pick `7a6fa0c` onto the harness branch), and
  `run_as_inspector.ps1` authority must be decided; (2) independent inspection cannot be constituted
  locally; (3) `7a6fa0c` is local only — pushing it changes PR #10's head and needs explicit
  authorization; (4) F5 not started, no merge, no acceptance record modified.
