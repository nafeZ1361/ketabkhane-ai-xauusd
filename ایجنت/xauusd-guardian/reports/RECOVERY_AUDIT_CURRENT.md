# RECOVERY AUDIT — CURRENT

Purpose: the single current-state pointer required by the directive (§6). It supersedes the *state*
described in `RECOVERY_AUDIT_20261209.md` and `TECHNICAL_AUDIT_20261209.md` **only where marked
corrected**; the originals stay untouched as history.

## Verified current facts (measured this session)

| Item | Value |
|---|---|
| Git root | `C:\Users\icFixer.ir\Desktop\پروژه ایجنت` |
| Remote | `origin` = `https://github.com/nafeZ1361/ketabkhane-ai-xauusd.git` |
| Branch | `fix/w1-timezone-validation` |
| HEAD | `fa642b724cd3b5cc0d83e59b608dae646fde81b5` — unchanged by this session |
| Divergence | ahead 6 / behind 21 vs `origin/fix/w1-timezone-validation @ dfa5c96` |
| Worktree | 11 modified tracked · 0 staged · 82 untracked · 138 ignored · 0 stashes |
| Local / remote branches / tags | 8 / 73 / 0 |
| Worktrees | 13 |
| `origin/main` | `c667cdb` — 12 consecutive `drift-check` failures, last 2026-12-08 |
| GitHub CLI | unauthenticated (exit 4) → reviews, mergeability, CI logs unmeasured |
| Independent inspector | `NOT_RUN` |
| Agent-log mirror | `docs/agent-log/` and `ایجنت/agent-log/` byte-identical, verified by SHA-256 |

## Corrected relative to the earlier audits

1. **Short-side ASK fix is not "unfixed everywhere".** It exists as local commit `c603c9e` on
   `work/guardian-dataset-aromarkets-20261204 @ 021aff5`, which is **7 commits ahead** of the remote
   base `d80e2a2` that PRs #30/#33 target. Three refs carry it; none is merged; `main` has no engine.
   Verified and proven by red/green tests — `reports/T012_ENGINE_VERIFICATION_20261209.md`.
2. **Test counts are now real, not claimed.** `1225 passed` (full unit suite) and `58 passed`
   (backtest trio) on Python 3.11.8 / pytest 9.2.0 against candidate `5afffc2`.

## Unchanged and still blocking

- `timezone.state = UNVERIFIED` in the dataset metadata; EU-DST model rejected at 79.5 %; the file
  named `…_utc_corrected.sqlite3` stores raw server stamps relabelled as UTC. Reference backtest
  remains **BLOCKED**.
- Pine source `DIY Custom Strategy Builder [ZP] - v1`: **absent** (0 `.pine` files, 0 hits for the
  name, 0 hits for Range Filter / RQK / CondIni anywhere in the workspace or reachable refs).
- No approval record conforms to the required field set; trading authorization `NONE`.

## Single next action

Owner names which ref of the short-side fix is canonical (`5afffc2` PR #33, `d8cda47` PR #30, or the
local `c603c9e`). Everything else is either done, blocked on broker evidence, or blocked on an
independent inspector.
