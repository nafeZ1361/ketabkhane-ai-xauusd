# 2026-12-02 — Phase 12 boundary and gate hardening (v2)

- ROLE: Developer (automation agent, AutoClaw) · ACTOR: local automation, separate worktree `C:/GuardianP12/wt` (branch `work/phase12-local`)
- SCOPE: allowed — read the Phase 12 code/docs, fix approval/gate/boundary defects, add tests, manifest, proposals, Inspector harness, commit and push to `work/guardian-phase12-prep-20261202` (PR #26, Draft). Out of scope — merging, force-push, history rewrite, editing A-08/A-09, granting A-04 or approving a risk contract, MT5/broker/account/order access, Phase 13.
- BASE: HEAD `c6b8018bd28faa1e242cdf3ca40869bfc0a417d4`; `git ls-remote` confirmed `refs/heads/work/guardian-phase12-prep-20261202` = the same SHA; worktree clean before the first edit.
- CHANGED (SHA-256):
  - `ایجنت/xauusd-guardian/scripts/phase12_boundary.py` — c22b9f1fb44888686aee9ebcc3d6e4c93b6f19cc509e65786d02132b7fc3ed37
  - `ایجنت/xauusd-guardian/scripts/phase12_records.py` — fab90a82cd3942c4e2bf81ba43cc4da85c3eee72197f2172a86296cbdc943cc5
  - `ایجنت/xauusd-guardian/scripts/phase12_gate.py` — 6bb1d195e99e9574b5bf1284e07c0a171ce44522ca0cef48ff69dcd3330921e0
  - `ایجنت/xauusd-guardian/scripts/phase12_manifest.py` — aa73695b870cf8d8276884b1a0e015c91ab8a038c19c98957399643bc5e21bea
  - `ایجنت/xauusd-guardian/tests/unit/phase12_support.py` — b57cee1b7f1e60b0b85f2e690b8d21449591070fece2210d8b8317df61480082
  - `ایجنت/xauusd-guardian/tests/unit/test_phase12_boundary.py` — fcb38fa24fec954e539d76cf030e28bedb36fa473d6d00d31ebd03458dbe74b0
  - `ایجنت/xauusd-guardian/tests/unit/test_phase12_boundary_mutation.py` — cbc529becf41c3b591ee2ac48777bd554cbb0733741ec86b19d3a4ff52795834
  - `ایجنت/xauusd-guardian/tests/unit/test_phase12_gate.py` — d06d14f426c1f1e2424290bae3ba8a5c55d54013d7adcdae611f982fc78ff2cd
  - `ایجنت/xauusd-guardian/tests/unit/test_phase12_records.py` — 9476b8167646e637c9b56fb2265cf6ed67d42c15ab0bba139142876d9eff2dcb
  - `ایجنت/xauusd-guardian/tests/unit/test_phase12_manifest.py` — 818cbaa85b2a867c2f34a6ab85ed33b5c08a7d7056f287a0b0e8868836434c10
  - `ایجنت/xauusd-guardian/PHASE12_EXECUTION_BOUNDARY_CONTRACT.md` — 14fe94f402263646ba0a4594935481bfa51072ac0194cf574ecf6be3a4600fb7
  - `ایجنت/xauusd-guardian/PHASE12_DEMO_EXECUTION_PLAN.md` — 639351e63eb462d42860d21e861ce2443487b2e562365e74629cc37dcc3829a7
  - `ایجنت/xauusd-guardian/RISK_MANIFEST_PHASE12.md` — d647c860153cb1af94636cbd1aaa6ac7cc5fe7ff0030adb691c3f6eea37badc0
  - `ایجنت/xauusd-guardian/A04_MINIMUM_FIELD_PROPOSAL.md` — 1934dae64117a1eb607c1653f859e092aefa6b762c1a8dac0872f2e8da467514
  - `ایجنت/xauusd-guardian/RISK_CONTRACT_FIXED_VOLUME_PROPOSAL.md` — 1973625571c4cecf50b77575103438c2951d3c2b6571a76c78e770e0ccd0573b
  - `ایجنت/xauusd-guardian/PROJECT_STATE.md` — 2bedc722baeba88631c8464f909e0288b6d5c4fd9ecf791bcb8966fdfd10f1e6
  - `ایجنت/xauusd-guardian/DECISIONS_LOG.md` — 5c4386e7385ceff47e75decad8886b8002fc6f7b08d80a2fdc69e58881b95e95
  - `ایجنت/xauusd-guardian/evidence/phase12/risk-manifest.json` — 0dcf52b5a1edea1c3327922b41ec5aca1f04be6cdd479331bac1f9dd9077c8ab
  - `.github/workflows/guardian-phase12-independent-inspector.yml` — b0984b6755fb8e6eb5295fd0db0e137803c691b88579b79a380c9ea1b25ee7a4
  - `.github/guardian-inspector/phase12_inspector.py` — bead0f263e03727bfc5f34be17e48c1d2a60eddb6b8802d9807071b31ac381ef
- DEFECTS FIXED (each reproduced first, pinned by a test afterwards):
  1. Caller-supplied authorization booleans (`a09_present`, `a09_hash_valid`, `risk_data_authorized`, `demo_window_authorized`) are gone; the boundary now recomputes record digests, chain links, type, phase, scope, window, expiry, prerequisites and single-use state.
  2. Malformed input raised instead of denying (naive timestamp, `None` account, string window, `float('inf')`, `Decimal('NaN')`, str stop distance); the contract now returns a deterministic denial and never raises.
  3. `Decimal('Infinity')` stop distance produced `allowed=True`; numeric fields are type- and finiteness-checked before comparison.
  4. `phase12_gate._chain_intact` compared one link without verifying the parent digest; the gate now verifies every record and every link.
  5. `boundary_contract_frozen` was a substring test on the source; it now compares the module digest against the manifest.
  6. `evaluate_phase12_gates(...)` accepted seven booleans and returned PASS for truthy strings; replaced by `evaluate_phase12_gate(root)`, which derives everything from repository state.
- TESTS (interpreter `C:/Python311/python.exe` = 3.11.8, `pytest 9.2.0`; `PYTHONDONTWRITEBYTECODE=1`, `-p no:cacheprovider`):
  - baseline focused Phase 12 (3 files): 43 passed, exit 0
  - baseline full Guardian suite: 690 passed, exit 0
  - focused now (5 files): **181 passed / 0 failed**, exit 0
  - `python -m pytest` (full Guardian suite): **828 passed / 0 failed**, exit 0
  - `python -m compileall -q src scripts tests`: exit 0
  - `python scripts/phase12_manifest.py --check`: `OK`, exit 0
  - `python scripts/phase12_gate.py .`: `BLOCKED exit=2` with `EXECUTION_AUTHORIZATION_MISSING`, `EXECUTION_AUTHORIZATION_UNUSABLE`, `RISK_DATA_CONTRACT_MISSING`, `INSPECTOR_PASS_MISSING`
  - `python .github/guardian-inspector/phase12_inspector.py ...` (functional smoke test of the harness, harness = candidate): all checks OK, 181 tests, `verdict=INDEPENDENCE_NOT_ESTABLISHED`, exit 2 — the harness refused to call itself independent
  - manifest digests are computed over LF-normalised bytes because `core.autocrlf=true` rewrites text files to CRLF on a Windows checkout; without normalisation a committed manifest would disagree with an identical tree (pinned by `test_digest_ignores_line_endings`).
- VERDICT: **PASS** for the engineering scope above (local tests and manifest verified). **PHASE 12 GATE: BLOCKED** (exit 2). **INDEPENDENT INSPECTION: NOT_RUN** — no GitHub authentication in this environment, so no workflow was dispatched and no run ID exists.
- EVIDENCE: `ایجنت/xauusd-guardian/evidence/phase12/risk-manifest.json` — 0dcf52b5a1edea1c3327922b41ec5aca1f04be6cdd479331bac1f9dd9077c8ab; the `.json.sha256` sidecar carries the same digest. Smoke-test report kept outside the repository (`%TEMP%\p12-smoke2`) and not committed.
- NOT COVERED: GitHub Actions runs, CI status, PR #26 review state and any run/artifact IDs (no `gh` session, no token). The workflow YAML was authored and structurally inspected (no tabs; `on`/`permissions`/`jobs` present) but **not machine-parsed** — no YAML parser is installed and adding one needs owner approval. The workflow has never executed.
- REMAINING: owner decision on path A (`A04_MINIMUM_FIELD_PROPOSAL.md`) or path B (`RISK_CONTRACT_FIXED_VOLUME_PROPOSAL.md`); a correctly sealed phase-12 `RISK_AUTHORIZATION` and `EXECUTION_AUTHORIZATION` record; a fresh independent Inspector PASS on the final candidate SHA; manifest regeneration after that SHA is fixed.
