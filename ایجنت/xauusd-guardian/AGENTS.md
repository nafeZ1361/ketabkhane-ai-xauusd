# AGENTS.md — working rules for this repository

Scope: `xauusd-guardian`. Other user projects (e.g. `ketabkhane-ai-xauusd`) are out of scope and must never be touched.

## Hard rules

1. DEMO only. There is no live mode, no live flag, no override. Do not add one.
2. `MetaTrader5` may be imported **only** inside `src/guardian/adapters/`. `order_send`, `order_check`, and any trade request construction are forbidden everywhere in Phase 1–4 and, after Phase 5, allowed **only** in `firewall_process/`.
3. Never read `balance`, `equity`, `margin*`, `profit` from the account until approval A-04 exists in `approvals/`.
4. Never log account numbers, credentials, tokens, or secrets. All log output passes the redaction filter.
5. Fail closed: unknown config keys, unknown message fields, missing data, ambiguous symbols → stop, do not guess.
6. Do not weaken, delete, or skip tests to make a gate green. Do not edit evidence.
7. No new dependency without a written justification and human approval. Banned without approval: pandas, numpy, scipy, matplotlib.
8. Standard library first: `dataclasses`, `sqlite3`, `logging`, `decimal`, `statistics`, `tomllib`.
9. Preserve history. No force-push, no reset of user history, no rewriting unrelated files.
10. Every behaviour change → test + evidence + `DECISIONS_LOG.md` entry if it changes a contract.

## Workflow per change

inspect state → identify blast radius → smallest edit → unit tests → regression tests → record evidence → update `PROJECT_STATE.md`.

## Verification

```powershell
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe scripts\preflight.py
```

Report actual output and exit codes. "Should pass" is not evidence.

## Shared protocol (added 2026-11-26)

Read [`../../AI_WORK_PROTOCOL.md`](../../AI_WORK_PROTOCOL.md) before your first action in this
repository. It is binding for every AI agent and adds: verified repository identity and the
current branch/HEAD reality, snapshot (manifest) discipline, token discipline, git rules, the
DEMO-only safety boundary, the evidence/verdict vocabulary, and the conditions under which an
independent-inspection verdict is valid.

Reconciliation note — no rule above is changed. The sentence "Other user projects (e.g.
`ketabkhane-ai-xauusd`) are out of scope" predates the current layout: `ketabkhane-ai-xauusd` is
the **same** repository that contains this subdirectory. The scope boundary still holds in the
sense that matters — the root research system (`src/xauusd_research/`, root `tests/`, root
`docs/`) is a separate project whose state must never be reported as Guardian's state, and a
Guardian change must never alter it.

## Current-state warning (added 2026-11-26)

`HANDOFF/00_READ_ME_FIRST.md`, `HANDOFF/01_STATE_SNAPSHOT.md` and `HANDOFF/03_AGENT_PROTOCOL.md`
are historical. They describe Phase 3 as in progress and Phase 4+ as unauthorized, superseded by
D-022 (Phase 3 accepted) and D-024 (Phase 4 accepted). For current state use `PROJECT_STATE.md` +
`DECISIONS_LOG.md` + `evidence/`, and see `../../docs/audit/2026-11-26T122358Z/FULL_AUDIT.md` for
the state verified on 2026-11-26.
