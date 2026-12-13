# 00 — READ ME FIRST (agent handoff)

You are picking up an in-progress project. Read this page, then exactly one more file.
Everything else is optional and only worth its tokens if your task touches it.

## What this is

`nafeZ1361/ketabkhane-ai-xauusd` · project directory `ایجنت/xauusd-guardian/`
A DEMO-only, offline-first XAUUSD research system. Python 3.11, standard library first.

## State in one paragraph

**Phases 3, 4 and 4b are ACCEPTED** (D-022, D-024, D-027 — see `PROJECT_STATE.md`, the status
authority, and `DECISIONS_LOG.md`): S1–S7 closed with independent inspector passes, Decimal risk
sizing per D-023, Monte Carlo engine per D-026. **Phase 5 Firewall is PRE-REGISTERED and BLOCKED**
on the D-008 hermetic-environment entry gate (D-028; plan `PHASE5_PLAN.md`, weights F1–F8 frozen at
100). Phases 6–11 each need their own pre-registered plan (D-029). DEMO execution stays disabled —
A-05 is absent, no order construction is authorized. `HANDOFF/01_STATE_SNAPSHOT.md` is a **historical
snapshot** (2026-11-15), not current state. The suite on this tree is **379 tests**.

## Hard rules — do not negotiate these

1. **DEMO only.** There is no live mode, no live flag, no override. Do not add one.
2. `MetaTrader5` may be imported **only** inside `src/guardian/adapters/`. No `order_send`,
   no `order_check`, no trade-request construction anywhere else.
3. Never read `balance`, `equity`, `margin*`, `profit` — no approval A-04 exists.
4. Never log account numbers, credentials, tokens or secrets (redaction filter must stay in place).
5. **No git write or network operation without an explicit human go-ahead.** That means no commit,
   push, pull, fetch, merge, rebase, reset, amend, stash, branch deletion, or `git add -A`.
6. No new dependency without a written justification and human approval. pandas/numpy/scipy/
   matplotlib are banned without approval.
7. Never edit an **applied** migration. Its SHA-256 is pinned in `schema_migrations`; editing it
   makes every applied database refuse to migrate. Add a new numbered migration instead.
8. Never edit a file under `evidence/`. Add a new timestamped file.
9. Do not weaken, delete or skip a test to make a gate green. A red test is information.
10. Fail closed: unknown config key, unknown field, missing data, ambiguous symbol → stop.

## Verify before you trust

Run from `ایجنت/xauusd-guardian/`. The approved interpreter on this machine is
`C:\Python311\python.exe` (3.11.8, pytest 9.2.0). A `.venv` per approval A-02 is acceptable.

```powershell
C:\Python311\python.exe -m pytest -q                     # expect 379 passed
C:\Python311\python.exe -m pytest tests/unit/test_migration_reversal.py -q   # expect 46 passed
C:\Python311\python.exe -m compileall -q src scripts tests                   # expect exit 0
git status --porcelain            # compare with PROJECT_STATE.md / this file
```

If the counts differ from the numbers above, **the tree moved**: re-run and reconcile against
`PROJECT_STATE.md` and `CHANGELOG.md`. Do not assume the docs are newer than the code.

## Reading order (spend tokens deliberately)

| Read | When |
|---|---|
| `PROJECT_STATE.md` + `DECISIONS_LOG.md` | always — the status authorities |
| `01_STATE_SNAPSHOT.md` | only as historical context (marked SUPERSEDED) |
| `PHASE5_PLAN.md` | before any Phase 5 work (entry is blocked on D-008) |
| `02_ROADMAP.md` | only if you are planning or starting a new stage |
| `03_AGENT_PROTOCOL.md` | always before your first edit |
| `04_PROMPT_TEMPLATES.md` | if you need a ready-to-paste brief |
| `artifacts/*` | only when auditing a specific inspection |

Never bulk-read `src/` or `tests/`. Use `rg` for the symbol you need.

## Known traps in this workspace

- The project path contains Persian letters (`ایجنت`). Some tools mangle it; `git`, Python and
  pytest handle it. Quote paths.
- PowerShell 5.1 reads a BOM-less `.ps1` as ANSI and corrupts non-ASCII literals. Keep helper
  scripts ASCII-only, or save them UTF-8 **with BOM**.
- Files are checked out with CRLF on this machine while git stores LF. SHA-256 in `evidence/`
  is over **raw bytes**; `git hash-object` and `sha256sum` of the working file can differ from the
  blob. State which one you measured.
- `git add -A` would sweep in the untracked S5 evidence file. Always add explicit paths.
- `origin/fix/w1-timezone-validation` is in sync as of `f3f6644` (pushed 2026-11-12). Before that,
  the S5 commit existed only locally. Pushing is still a human-authorized action, not a routine one.

## What to do next

Phase 5 implementation is **not** the next action: D-008 (hermetic, hash-verified environment with
real provenance evidence) must close first, then Phase 5 runs against `PHASE5_PLAN.md` under a
human go-ahead (D-028). Check `PROJECT_STATE.md` → Blockers and `DECISIONS_LOG.md` (latest: D-029)
before starting anything. Never treat this file — or any agent's own statement — as approval.

## If something is ambiguous

Stop and write the question into your report. Guessing is a defect, not a shortcut. The project's
own rule (AGENTS.md) is: *"Should pass" is not evidence.*
