# THREAT MODEL — XAUUSD Guardian

**Commit:** recorded in `PROJECT_COMPLETION_LEDGER.json` · **Method:** STRIDE, applied to the modules that
actually exist in this repository · **Author:** implementation agent · **Review status:** `SELF_REVIEWED`,
independent review pending.

**Scope and honesty note.** This model was written by reading the code surface, not by a security review
team. Each row names the file that implements the control and the test that exercises it, so anyone can
falsify a row by running the test. Where no control exists, the row says so — a threat model that claims
complete coverage is the first thing an attacker disproves.

Assets: broker connectivity, the DEMO account, order path integrity, risk limits, historical data and
evidence, authorization records, logs.

---

## 1. Firewall and order path

| ID | Threat | Attack path | Mitigation in code | Test | Residual risk |
|---|---|---|---|---|---|
| T-01 | Order constructed outside the firewall | a module imports `order_send` directly or builds a trade request | `MetaTrader5` import is confined to `src/guardian/adapters/`; order construction confined to the firewall process (`src/guardian/firewall/ipc.py`, `launcher.py`) | `tests/security/test_boundaries.py` (AST scan) | a new module could still be written by a future change; the boundary test only fails if it is run — CI must keep running it |
| T-02 | Payload mutated after validation (TOCTOU) | caller validates, then mutates the dict before submission | immutable payload contracts in `src/guardian/contracts/firewall.py`; revalidation at the serialisation boundary | `tests/unit/test_firewall_contracts.py` | serialisation revalidation depends on every consumer calling it |
| T-03 | Protocol/version confusion | old or unknown protocol version accepted after an upgrade | explicit version field, unknown versions rejected | firewall contract tests | version negotiation is not implemented — only rejection |
| T-04 | Kill switch bypassed | position opened while the switch is engaged, or the switch silently disabled | `src/guardian/firewall/kill_switch.py`; the boundary denies `KILL_SWITCH_ENGAGED` | `tests/unit/test_phase12_boundary.py` | the switch is in-process; a separate live supervisor is not implemented |

## 2. Risk engine

| ID | Threat | Attack path | Mitigation | Test | Residual |
|---|---|---|---|---|---|
| T-05 | Risk escalation | per-trade or aggregate caps exceeded via a fabricated request | hard caps in `scripts/phase12_boundary.py` (`RISK_ESCALATION`) and `scripts/phase12_risk_contract.py` | boundary tests + 13 mutation probes | caps are constants; changing them requires an owner decision, not a code path |
| T-06 | Unauthorized account data read | sizing reads `balance`/`equity`/`margin*`/`profit` without A-04 | A-04 gating in the risk contract and the snapshot contract (`scripts/phase12_account_snapshot_contract.py`) | `tests/unit/test_phase12_account_snapshot_contract.py` | a new caller could read the field and pass it in; the contract validates provenance of the record, not the intent of the caller |
| T-07 | Correlated exposure hidden | two XAUUSD positions counted separately | aggregate exposure includes pending and correlated positions (`scripts/phase12_exposure_reconciliation.py`) | `tests/unit/test_phase12_exposure_reconciliation.py` | correlation modelling is limited to the same symbol |

## 3. Market data and research inputs

| ID | Threat | Attack path | Mitigation | Test | Residual |
|---|---|---|---|---|---|
| T-08 | Poisoned or mixed-resolution input | an export that is partly daily aggregates sold as M1 | density guard in `scripts/export_m1_history.py` (abort below 0.05 bars/minute); structural checks in `scripts/validate_m1.py` | `tests/unit/test_export_m1_history.py`, `test_validate_m1.py` | a mixed feed that is dense but wrong would pass; only cross-source comparison catches it |
| T-09 | Silent timezone shift | timestamps converted twice, or per-row offset drift | single documented rule in `scripts/build_research_dataset.py`; the validator compares **every** stored stamp with the raw file | `tests/unit/test_research_dataset_build.py`, `scripts/validate_research_dataset.py` | the *historical broker rule* is unverified, so the labels are consistent but their meaning is not proven |
| T-10 | Evidence tampering | a report or manifest edited to improve a result | SHA-256 manifests (`FINAL_SHA256SUMS.txt`, `evidence/phase12/risk-manifest.json`); append-only agent logs | manifest tests | hashes prove content identity, not authorship or time |

## 4. Authorization and approval records

| ID | Threat | Attack path | Mitigation | Test | Residual |
|---|---|---|---|---|---|
| T-11 | Forged approval | hand-written A-xx JSON claiming owner consent | digest verification plus chain checks (`scripts/phase12_records.py`); gate reports `OWNER_AUTHENTICITY_VERIFIER_NOT_CONFIGURED` and stays blocked | `tests/unit/test_phase12_records.py`, `test_phase12_gate.py` | **no cryptographic identity exists** — a digest is tamper evidence only, which is exactly why the gate refuses to treat it as consent |
| T-12 | Replayed single-use approval | A-09 reused after its window | consumed-digest ledger in the boundary (`AUTHORIZATION_REPLAYED`) | boundary tests | the ledger is caller-supplied data; real replay protection needs the persisted ledger |
| T-13 | Scope creep by interpretation | reading A-09 as permission for LIVE or for A-04 data | explicit exclusions in `AUTHORIZATION_REGISTER.md`; §1.3 fail-closed rule in the mandate | this document | human interpretation remains the last line |

## 5. Monitoring, logging, configuration, deployment

| ID | Threat | Attack path | Mitigation | Test | Residual |
|---|---|---|---|---|---|
| T-14 | Silent degradation | stale feed or dead executor with no alarm | monitoring state machine `HEALTHY/DEGRADED/FAILED/RECOVERING` (`src/guardian/monitoring.py`) | `tests/unit/test_monitoring*.py` | thresholds are baseline-relative and not yet owner-approved for production |
| T-15 | Secret or account identifier leakage | a token or login written to a log or evidence file | redaction in `src/guardian/audit/trail.py`; collectors store only server/company/currency | audit tests | a new log site must be added to the redaction path deliberately |
| T-16 | Unsafe configuration default | an unknown config key silently ignored | config validation rejects unknown keys (`src/guardian/config/settings.py`) | settings tests | defaults themselves are reviewed by humans, not by a test |
| T-17 | Irreversible deployment action | a migration or revert executed automatically | `src/guardian/storage/db.py` performs no destructive DDL; reverse SQL is emitted for a human to run | `tests/unit/test_migrations.py` | an operator can still run the script by hand |

---

## 6. Threats with no control (explicit)

| ID | Threat | Why it is open |
|---|---|---|
| T-18 | A future change adds a LIVE route behind a flag | no static rule forbids a `LIVE` string; only review does. The boundary rejects LIVE at runtime, but a new path could bypass the boundary |
| T-19 | Insider with repository write access rewrites evidence | Git history and hashes are the only defence; there is no signing key configured |
| T-20 | Broker-side behaviour change (swap, spread, session) | outside the repository's control; only monitoring and provider confirmation address it |

## 7. Review status

`SELF_REVIEWED`. No independent security reviewer was available in this environment, so per the mandate
§7.3 this section is a residual limitation, not a pass. The rows are written so that a reviewer can
disagree with a specific test line rather than with the whole document.
