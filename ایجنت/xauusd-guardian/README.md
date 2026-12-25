> **CURRENT STATUS — this banner supersedes the Status paragraph below (added 2026-11-26).**
>
> Per `PROJECT_STATE.md`: Phase 3 **ACCEPTED** (D-022, 2026-11-20), Phase 4 **ACCEPTED**
> (D-024, 2026-11-21), Phase 4b Monte Carlo implemented with acceptance **pending** (D-026,
> no S11 PASS), D-008 a **closed candidate** awaiting independent review. The paragraph below
> ("Phase 3 … in progress", "Phase 4 and later are not authorized") is obsolete.
>
> The reading rule below ("read `HANDOFF/00` first … the handoff snapshot and `evidence/` are
> authoritative") is also obsolete: `HANDOFF/00`, `HANDOFF/01` and `HANDOFF/03` are historical
> and now carry superseded banners. Authority for state is `PROJECT_STATE.md` +
> `DECISIONS_LOG.md` + `evidence/`, plus the binding shared protocol
> [`../../AI_WORK_PROTOCOL.md`](../../AI_WORK_PROTOCOL.md).
>
> Phase 5 is not accepted. In the checkout audited on 2026-11-26 the phase table lists Phase 5
> as NOT STARTED and no `firewall` module exists in `src/guardian/contracts/`; the remote branch
> `work/guardian-phase5-entry-20261123` (`58878fd`) carries Phase-5 entry work that is **absent**
> from that checkout. Verify the branch you are on before reading any status claim.
> Full verified state: `../../docs/audit/2026-11-26T122358Z/FULL_AUDIT.md`.
>
> No historical content was deleted; this banner is the only addition.

# XAUUSD Guardian

DEMO-only, offline-first XAUUSD research and execution system. Python 3.11, standard library first.

**LIVE TRADING IS UNSUPPORTED AND PROHIBITED.**

## Status

Phase 3 (analysis & strategy) is in progress: S1–S5 PASS, S6 (reversible migration 0003) implemented
and independently inspected PASS. Gate S7 is open. Phase 4 and later are **not authorized**.

**Any AI agent starting work here: read `HANDOFF/00_READ_ME_FIRST.md` first**, then
`HANDOFF/01_STATE_SNAPSHOT.md`. The phase table lives in `PROJECT_STATE.md`; where a status line
disagrees with `HANDOFF/01_STATE_SNAPSHOT.md`, the handoff snapshot and `evidence/` are authoritative.

## Layout

```text
xauusd-guardian/
├── AGENTS.md  PROJECT_STATE.md  DECISIONS_LOG.md  README.md  CHANGELOG.md
├── pyproject.toml  requirements.lock
├── configs/config.toml
├── approvals/            signed-off approval records (hash-chained)
├── src/guardian/
│   ├── contracts/        versioned data contracts (no I/O)
│   ├── domain/           pure logic: symbol resolution
│   ├── config/           TOML settings loader (strict, fail-closed)
│   ├── observability/    logging + redaction
│   ├── storage/          sqlite + migrations runner
│   ├── audit/            hashing + run manifests
│   └── adapters/         MT5 read-only adapter (only place importing MetaTrader5)
├── migrations/
├── scripts/preflight.py
├── tests/{unit,security}
├── data/ logs/ reports/ evidence/
```

## Install (project-local only)

```powershell
cd xauusd-guardian
C:\Python311\python.exe -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.lock
```

No global installs, no PATH changes. The AutoClaw bundled Python 3.13 is never used here.

## Run

```powershell
.\.venv\Scripts\python.exe -m pytest          # test suite
.\.venv\Scripts\python.exe scripts\preflight.py   # read-only environment gate
```

`preflight.py` is read-only: it attaches to the already-running terminal and never sends orders.

## Known blocker

On this broker the strict spec resolver (`xauusd_strict_v1`) returns `AMBIGUOUS` because four symbols tie at score 6. The evidence-based amendment `spot_metal_usd_v2` resolves `XAUUSD.` uniquely but is **PENDING_APPROVAL** (D-003) and is therefore not the default.
