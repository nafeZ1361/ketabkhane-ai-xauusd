+# 2026-12-11 — FINAL UNLOCK baseline

- ROLE: Orchestrator · ACTOR: Codex /root
- SCOPE: Read-only baseline, publishing identity and specified data-artifact availability for the FINAL UNLOCK mission. No code/test/workflow/PR/branch/MT5/order-path change.
- BASE: HEAD `fa642b724cd3b5cc0d83e59b608dae646fde81b5` on `fix/w1-timezone-validation`; extensive pre-existing dirty/untracked worktree preserved.
- CHANGED: `docs/evidence/2026-12-11-final-unlock-baseline.md` — `7c15c0b8c092e7d17ff6609817463c543d88aabda15268bda84581501a31c73b`; this mirrored log pair.
- TESTS: `git rev-parse HEAD` → exit 0; `git config --show-origin --get-regexp ^user\\.` → placeholder global email; two `certutil -hashfile` artifact checks → non-zero, file-not-found; full suite/preflight → NOT RUN.
- VERDICT: BLOCK
- EVIDENCE: `docs/evidence/2026-12-11-final-unlock-baseline.md` — `7c15c0b8c092e7d17ff6609817463c543d88aabda15268bda84581501a31c73b`
- REMAINING: owner-approved commit email; local copies of the corrected database and raw TSV; then exact artifact-integrity checks. Commit/push cannot be claimed until verified identity and remote delivery are available.
