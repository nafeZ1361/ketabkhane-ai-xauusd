# 2026-12-09 — Repository recovery audit (Directive v3.0 §3–§4)

- ROLE: Orchestrator · ACTOR: AutoClaw (single agent, one session) — **not an independent inspector**
- SCOPE: read-only recovery only. In scope: git identity/HEAD/worktree, branches, PRs, CI
  conclusions, governing documents, approvals, evidence inventory, agent-log mirror integrity.
  Out of scope and not performed: code edits, commits, pushes, branch switches, `stash`,
  `reset`, `clean`, dependency installs, test execution, MT5/network-to-broker actions.
- BASE: HEAD `fa642b724cd3b5cc0d83e59b608dae646fde81b5` (`fix/w1-timezone-validation`,
  ahead 6 / behind 21 vs `origin/fix/w1-timezone-validation@dfa5c96`) · worktree
  `11 M / 0 staged / 77 ?? (497 expanded) / 138 ignored` · snapshot: no full-tree manifest
  was taken (tree carries a 155 MB gitignored dataset); per-file digests are in the report §C.
- CHANGED:
  - `ایجنت/xauusd-guardian/reports/RECOVERY_AUDIT_20261209.md` — `3e1b11bad95eceefc19891165e8efed98a3b182da83f6d78532a6ac6eb74faa0` (new, 18155 bytes)
  - `docs/agent-log/2026-12-09-recovery-audit.md` — mirror of this entry (hash below)
  - `ایجنت/agent-log/2026-12-09-recovery-audit.md` — byte-identical copy of this entry
- TESTS: none executed in this phase — recovery only, per Directive §4/§19.
  `exit n/a`, `0/0`. Every test count in the report is `CLAIMED` by a document, not re-run.
  Commands that were run are git/GitHub read-only queries; their exit codes were 0 except
  `gh` (exit 4, not authenticated).
- VERDICT: `BLOCK`
- EVIDENCE:
  - `ایجنت/xauusd-guardian/reports/RECOVERY_AUDIT_20261209.md` — `3e1b11bad95eceefc19891165e8efed98a3b182da83f6d78532a6ac6eb74faa0`
- REMAINING:
  - R-01 `main` @ `c667cdb` red: 17/17 check runs `failure` (drift-check); 12 consecutive
    scheduled failures 2026-11-26 → 2026-12-08; failure cause `UNVERIFIED` (Actions logs need a token).
  - R-02 no independent inspection for `fa642b7` or any open PR → `NOT_RUN`.
  - R-03 approval records do not conform to Directive §7 (no owner_identity, repository, branch,
    commit_sha, allowed/prohibited actions, expires_at, revocation_status, signature).
  - R-04 `gh` unauthenticated → PR reviews, mergeability, CI logs unverified.
  - R-05 local checkout is 21 commits behind its own remote and misses Phase 5–12.
  - R-06 absent: `TASK_REGISTRY.md`, `MISTAKE_REGISTER.md`, `ARCHITECTURE.md`, `schemas/`.
  - R-07 `ایجنت/xauusd-guardian/PROJECT_STATE.md` stale (2026-11-21, Phase 5–11 "NOT STARTED").
  - Verified positive: agent-log mirror intact — 44 files in each location, 0 missing,
    0 SHA-256 mismatches.
  - Next action: one documentation-only reconciliation branch/PR (no merge to `main`, no `src/`
    edits) fixing the state documents and adding the missing registries.
    Owner decision required before any protected action.

## Persian summary

بازیابی مخزن بدون هیچ تغییری در شاخه/HEAD/فایلهای کاربر انجام شد. حکم `BLOCK` است، نه به
دلیل خرابی کار، بلکه چون پذیرش هر تحویل ممکن نیست: گیت حاکمیتی روی `main` دوازده اجرای
پیوسته قرمز است، بازرس مستقل برای `fa642b7` اجرا نشده، و رکوردهای تأیید مالک با الزامات
بند ۷ دستور تطابق ندارند. تنها اقدام مجاز بعدی، یک PR صرفاً مستندی برای همترازکردن اسناد
وضعیت است؛ ادغام هیچکدام از ۳۰ PR باز، فاز ۵ تا ۱۲، یا هر کار معاملهگرانه مجاز نیست.
