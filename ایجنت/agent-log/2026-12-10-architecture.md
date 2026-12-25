# 2026-12-10 — ARCHITECTURE.md (canonical), T-028

- ROLE: Mother Agent · ACTOR: AutoClaw — **not an independent inspector**
- SCOPE: one deliverable — the mandatory architecture document. No Python source, trading logic, risk
  parameter, broker data or acceptance decision was changed. T-012 tests not repeated; T-014 not
  re-run; B-07 not reopened; nothing pushed, merged or closed.
- BASE: HEAD `fa642b724cd3b5cc0d83e59b608dae646fde81b5` (unchanged) · 13 tracked modified (unchanged).
- CHANGED:
  - `ایجنت/xauusd-guardian/ARCHITECTURE.md` — `38bdc1a08232fc7280ead403e2495d335325749b039993051d446bb10abb31b2` (16,069 B, new)
  - `ایجنت/xauusd-guardian/TASK_REGISTRY.md` — T-028 added, denominator 28
  - `docs/agent-log/2026-12-10-architecture.md` + byte-identical copy in `ایجنت/agent-log/`
- VERDICT: `PASS` for the document. It does **not** imply project completion.

## Pre-check result

An equivalent document was searched for first. Found:

| Candidate | Finding |
|---|---|
| `ARCHITECTURE.md` | absent anywhere in the tree |
| `docs/audit/2026-11-26T122358Z/evidence/guardian-architecture.md` (`1880f32b…7b7c`, 35,739 B) | a **line-level audit of commit `a121855`**, 25 modules, dated 2026-11-26 |
| `CAPITAL_MANAGEMENT_ARCHITECTURE.md` (12,700 B) | only in `.work/` and `artifacts/` copies, a Phase-12 design doc, not a system architecture |
| 8 × `.zwork/artifacts/*/guardian-architecture.md` | copies of the same audit |

The audit does **not** satisfy the requirement: it predates `domain/backtest.py`, `firewall/`,
`reporting/` and `application/`, which is most of the current system. It is retained as the historical
baseline and cited as limitation L10 rather than duplicated.

## Method and numbers

Computed, not asserted — AST walk of `src/guardian/**/*.py` on the canonical tree `5afffc2`:

- **52 modules, 10,655 lines**, 13 packages.
- Package edge graph derived from real imports; **no cross-package cycle** (self-package imports excluded).
- Dependency sink: `contracts` (zero outgoing edges). Hub: `monitoring` (6 outgoing).
- MT5 reached only through `importlib.import_module` in `adapters/` — no static import anywhere.

## Three claims I made, then had to correct

Recorded because the point of the document is that its statements are checkable:

| Draft claim | Reality | Fix |
|---|---|---|
| "no `account_info` in `src/`" | `mt5.account_info()` **is** called at `adapters/mt5_readonly.py:138` | corrected to "no **financial fields** are read"; the call returns 4 identity fields only |
| "no HTTP client in `src/`" (implying no network surface) | `urllib.parse.quote` used in `monitoring.py`; a **loopback-only** socket IPC exists (`firewall/launcher.py:74`, `bind(("127.0.0.1", 0))`) | corrected to name both |
| "no cycle between packages" | true, but the first detection pass reported a `domain → domain` self-edge | re-run with self-edges excluded; claim kept, wording made explicit |

## Mirror verification

`docs/agent-log/` ↔ `ایجنت/agent-log/`: byte-identical, per-file SHA-256 compared, **0 mismatches**.

## Manifest impact

`ARCHITECTURE.md` is a new file inside the manifest's hash set, so the manifest **does** require an
update — regenerated in this session, then re-verified (0 missing, 0 mismatched). No other artefact
was touched.

## Unverified statements left in the document (declared, not hidden)

1. Time axis correctness — `UNVERIFIED` (B-02).
2. Commission and session economics — `UNKNOWN` / `MISSING` (B-02).
3. Pine strategy components — `PLANNED`, nothing implemented (B-03).
4. Approval identity beyond body integrity — `UNVERIFIED` (B-05).
5. Independent inspection — `NOT ESTABLISHED` (B-01).
6. The worktree the reader is likely standing in is **not** the tree this document describes (L9).

## Owner input required

`NONE` for this deliverable.

## Exactly ONE next deliverable

**B-03 recovery attempt is blocked and B-02 needs documents**, so the next unblocked deliverable is
the **operational runbook required by §20.11–20.12** (`docs/operations/RUNBOOK.md`): install,
reproduce, recover, troubleshoot — written only from commands that were actually executed in this
repository. It needs no broker evidence and no inspector.
