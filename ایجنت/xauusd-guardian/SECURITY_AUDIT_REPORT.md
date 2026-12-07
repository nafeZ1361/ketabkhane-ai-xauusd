# SECURITY AUDIT REPORT — XAUUSD Guardian

**Scope:** the security controls of the repository as they exist at the reviewed commit
(`PROJECT_COMPLETION_LEDGER.json` records it). **Author:** implementation agent.
**Review status:** `SELF_REVIEWED` — **not** an independent security audit. No separate reviewer exists in this
environment, and this document must not be cited as independent assurance.

## 1. What the repository actually records about Phase 9 and 10

| Record | Text (paraphrased only where quoted) | Source |
|---|---|---|
| D-053 | Phase 9 independent audit: **9 MUST-FIX findings and 1 ADVISORY**, no source remediation by the auditor | `DECISIONS_LOG.md` |
| D-054 | Phase 10: the nine MUST-FIX findings remediated; independent Phase 10 Inspector, full CI and artifact verification passed | `DECISIONS_LOG.md` |
| PROJECT_STATE | Phase 9 = `AUDIT_COMPLETE_WITH_FINDINGS`; Phase 10 = `ACCEPTED` | `PROJECT_STATE.md` |

**Documentation gap (finding S-01 below).** The decision log records *that* nine findings existed and were
remediated, but no file in the repository enumerates them with IDs, file/line, reproduction and per-finding
verification. Per-finding closure therefore **cannot be re-verified from this tree**; only the aggregate
claim can be. This report does not invent the missing IDs.

## 2. Controls verified in this pass (not inherited from a prior report)

| Control | Verification method | Result |
|---|---|---|
| `MetaTrader5` imported only inside `src/guardian/adapters/` | AST/regex scan of every `.py` outside adapters, tests, legacy | **PASS** — no offending file |
| No `order_send`/`order_check` outside the firewall package | same scan, scanner excluded | **PASS** |
| Boundary refuses LIVE/CONTEST/SIMULATED | `tests/unit/test_phase12_boundary.py` + 13 mutation probes | **PASS** |
| Malformed input denies instead of raising | boundary test matrix | **PASS** |
| Authorization recomputed from records, not caller booleans | `tests/unit/test_phase12_records.py` | **PASS** |
| Missing A-04 is a blocker, not implied consent | live gate output | **PASS** — `ACCOUNT_DATA_AUTHORIZATION_MISSING` |
| Phase 12 artifact manifest re-verifies | `scripts/phase12_manifest.py --check` | **PASS (OK)** |
| Security boundary suite | `pytest tests/security` | **PASS** |
| Evidence inventory integrity | `FINAL_SHA256SUMS.txt` recomputed | **PASS**, 0 mismatches |
| Independent inspection of these controls | — | **PENDING_INDEPENDENT_REVIEW** |

## 3. Threats without an effective control (verified still open)

Taken from `THREAT_MODEL.md`, re-checked here rather than assumed:

| ID | Threat | Why it remains open | Test that would change this |
|---|---|---|---|
| T-18 | A future change adds a LIVE route behind a flag | the runtime boundary rejects LIVE, but nothing static prevents a new path from bypassing it | a repository-wide static rule that fails on any `LIVE`/`CONTEST` constant outside the boundary and its tests |
| T-19 | An insider with write access rewrites evidence | hashes and Git history only; no signing key is configured | signed tags or an external timestamp service |
| T-20 | Broker-side change (swap, spread, session) | outside repository control | monitoring alert + broker notification |

## 4. Findings from this pass

| ID | Severity | Finding | Evidence | Disposition |
|---|---|---|---|---|
| S-01 | **MEDIUM** | Phase 9's nine findings are not enumerated anywhere in the repository, so their individual closure is unverifiable | `DECISIONS_LOG.md` D-053/D-054 contain only counts; no findings file exists | **OPEN** — needs the original audit artefact restored or regenerated |
| S-02 | **LOW** | The threat model's three uncontrolled threats are not represented as ledger tasks, so they can drop off the radar | `PROJECT_COMPLETION_LEDGER.json` has no T-18/T-19/T-20 entry | **OPEN** — ledger entries to be added |
| S-03 | **INFO** | `OWNER_AUTHENTICITY_VERIFIER_NOT_CONFIGURED` means a valid record digest is treated as insufficient for execution — the correct fail-closed behaviour, recorded so nobody "fixes" it by trusting hashes | gate output | CLOSED BY DESIGN |

## 5. What this report does not do

- It does not re-open Phases 9/10 acceptance; no contradictory evidence was found for the *aggregate* claim.
- It does not claim the controls are sufficient — only that the listed tests pass at this commit.
- It does not treat a remediation document as proof of remediation; where the artefact is missing, that is
  stated as S-01 rather than papered over.
- It does not constitute independent review.

## 6. Reproduce

```powershell
python -m pytest tests/security -q -p no:cacheprovider
python scripts/phase12_gate.py .
python scripts/phase12_manifest.py --check
python scripts/build_review_package.py          # reruns the security pass of the four-pass inspection
```
