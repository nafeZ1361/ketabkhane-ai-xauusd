# XAUUSD Guardian

Offline-first XAUUSD research and risk-control system. Python 3.11, standard library first.

**LIVE trading is unsupported and prohibited. No execution authority is granted by this repository status.**

## Status (reconciled 2026-12-29 audit)

- Phases 0–11 are recorded as accepted in `PROJECT_STATE.md` for their specified historical snapshots.
- Phase 12 is recorded as technical PASS on a historical candidate, but owner authorization, account-data authorization and market-data ranking remain blocked.
- A-04 is NOT GRANTED; account financial reads remain prohibited.
- The numeric hybrid risk policy is NOT APPROVED.
- DEMO execution is NOT AUTHORIZED. LIVE and CONTEST remain FORBIDDEN.
- The current repository-local `scripts/phase12_gate.py::inspector_pass()` returns `False` unconditionally. A trusted attestation contract exists, but its verifier is not implemented. A successful workflow/attestation run must not be described as satisfying this local gate.
- No current-head Phase 12 acceptance, profitability, validated market-based risk ranking or execution readiness is claimed.

The configured symbol policy is `xauusd_identity_v3` (D-003): exact configured alias `XAUUSD.` followed by broker-metadata corroboration. The historical four-way tie belongs to the retained `xauusd_strict_v1` scoring policy, not the current configured production policy. This audit verified the configuration, resolver implementation and recorded decision; it did not run a fresh broker probe.

The product capability target is recorded in `GUARDIAN_INTELLIGENCE_TARGET.md`; the known implementation gaps are recorded in `GUARDIAN_INTELLIGENCE_GAP_AUDIT.md`. These target requirements are not claims that every capability is implemented.

**Before work:** read `AGENTS.md`, `HANDOFF/00_READ_ME_FIRST.md`, `PROJECT_STATE.md`, `DECISIONS_LOG.md`, and `GUARDIAN_INTELLIGENCE_TARGET.md`. `PROJECT_STATE.md` and the append-only `DECISIONS_LOG.md` are the status authorities. The latest exact-snapshot evidence takes precedence over summaries.

## Layout

```text
xauusd-guardian/
├── AGENTS.md  PROJECT_STATE.md  DECISIONS_LOG.md  README.md  CHANGELOG.md
├── pyproject.toml  requirements.lock
├── approvals/            signed-off approval records (hash-chained)
├── src/guardian/         contracts, domain, config, adapters, firewall, audit, monitoring
├── migrations/
├── scripts/              preflight, research, risk contracts and offline gates
├── tests/{unit,security}
└── data/ logs/ reports/ evidence/
```

## Install and test

Use the approved Python 3.11.8 interpreter and project-local environment only. Follow the exact dependency and verification policy in `AGENTS.md`; do not install or upgrade packages without approval.

```powershell
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m compileall -q src scripts tests
.\.venv\Scripts\python.exe scripts\preflight.py
```

The preflight is read-only. A green test suite does not prove broker-data correctness, independent Inspector acceptance, profitability, account authorization or permission to execute.

## Known unresolved items

- Historical XAUUSD dataset/timezone provenance and broker-specific session/DST schedule require current evidence.
- Historical similarity retrieval is missing; capital allocation and durable decision/learning memory are partial.
- ML v2 remains a separate research prototype and is not accepted/integrated into Guardian. Second Brain remains owner-gated.
- Phase 12 remains blocked by missing authenticated owner/account authorization, unapproved numeric risk policy and the fail-closed trusted Inspector gate.

See `reports/REPOSITORY_AUDIT_2026-12-29.md` for the detailed audit, evidence boundaries and closure order.
