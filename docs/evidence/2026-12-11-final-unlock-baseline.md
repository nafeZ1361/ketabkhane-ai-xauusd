# FINAL UNLOCK baseline — 2026-12-11

- Environment: Windows 10 / Python 3.11.8. Current local HEAD: `fa642b724cd3b5cc0d83e59b608dae646fde81b5` on `fix/w1-timezone-validation` with extensive pre-existing dirty/untracked work.
- Scope: read-only baseline, Git publication identity, and the two explicitly named data artifacts. No source, tests, workflow, branch, PR, MT5, or order path was changed.

## Verified blockers

1. The configured global identity is `nafeZ1361 <your-email@example.com>`. The email is a placeholder and is not an owner-approved publishing identity. No commit or push was attempted.
2. `data/research/xauusd_research_utc_corrected.sqlite3` is absent.
3. `data/raw/aronmarkets_xauusd_m1_20171001_20261204.tsv` is absent.
4. Consequently neither expected SHA-256 (`2cb882e6…f2f26` and `7556a810…34af`) can be reproduced, and all data-dependent validation is `BLOCKED`.

## Commands

| Command | Result |
|---|---|
| `git rev-parse HEAD` | `fa642b724cd3b5cc0d83e59b608dae646fde81b5`, exit 0 |
| `git config --show-origin --get-regexp ^user\.` | global name present; placeholder email, exit 0 |
| `certutil -hashfile` for each required artifact | exit non-zero, `ERROR_FILE_NOT_FOUND` |

## Next action

The owner must provide a verified commit email (or configure it directly) and make the two data artifacts available locally. Re-run existence, size, SHA-256, manifest, and integrity checks before any A/B/ML data-dependent claim. No status is promoted by this report.

## Verdict

`BLOCK` — safe read-only reconciliation completed; publication and data-dependent engineering are blocked by missing external inputs.
