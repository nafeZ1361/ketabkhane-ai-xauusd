# DELIVERABLES INDEX — mapping the mandate's §24 list to what actually exists

The mandate lists twenty required documents and says to reuse existing equivalents rather than create
duplicates. This index is the map. **"NOT PRODUCED" is a real status**, not a placeholder: each one names why
it does not exist and what would have to happen first.

Commit: recorded in `PROJECT_COMPLETION_LEDGER.json`. Author: implementation agent. Review: `SELF_REVIEWED`.

| # | Required document | Repository file | Status | Note |
|---|---|---|---|---|
| 1 | `PROJECT_COMPLETION_MASTER.md` | `PROJECT_COMPLETION_MASTER.md` | PRESENT (generated) | plus `PROJECT_COMPLETION_LEDGER.json` and `PROJECT_COMPLETION_PLAN.md` (earlier planning doc) |
| 2 | `PROJECT_STATE.md` | `PROJECT_STATE.md` | PRESENT | authoritative phase table |
| 3 | `PHASE_COMPLETION_MATRIX.md` | `PHASE_COMPLETION_MATRIX.md` | PRESENT (generated) | provisional weights flagged |
| 4 | `OPEN_BLOCKERS.md` | `OPEN_BLOCKERS.md` | PRESENT (generated) | six blockers, two of them authorization facts |
| 5 | `DECISION_LOG.md` | `DECISIONS_LOG.md` | PRESENT | append-only; D-001…D-059 |
| 6 | `AUTHORIZATION_REGISTER.md` | `AUTHORIZATION_REGISTER.md` | PRESENT (generated) | digests recomputed from `approvals/*.json` |
| 7 | `THREAT_MODEL.md` | `THREAT_MODEL.md` | PRESENT | STRIDE; 20 threats, three without a control |
| 8 | `SECURITY_AUDIT_REPORT.md` | `SECURITY_AUDIT_REPORT.md` | PRESENT (self-review) | aggregates the Phase 9/10 claims and re-tests the controls; per-finding artefacts missing (finding S-01) |
| 9 | `BACKTEST_REFERENCE_REPORT.md` | `reports/RESEARCH_REFERENCE_BACKTEST.md`, `reports/RESEARCH_UTC_CORRECTED.md` | PRESENT (equivalent) | reference run + rebuilt UTC-preserved run |
| 10 | `WALK_FORWARD_REPORT.md` | `WALK_FORWARD_REPORT.md`, `artifacts/walk_forward/` | PRESENT (equivalent) | 10 chronological folds on the verified dataset; verdict `INCONCLUSIVE` because time and cost inputs are unverified |
| 11 | `OUT_OF_SAMPLE_REPORT.md` | — | **NOT PRODUCED** | no frozen OOS window has been evaluated; doing so before the timezone/cost gates clear would burn the holdout |
| 12 | `DATA_PROVENANCE_REPORT.md` | `reports/DATASET_ARONMARKETS_M1_REPORT.md`, `reports/DATA_VALIDATION_XAUUSD_M1.md`, `data/metadata/*.json` | PRESENT (equivalent) | two datasets, hashes, exclusions, conflicts |
| 13 | `RISK_VALIDATION_REPORT.md` | `RISK_EXPERIMENT_LAB.md`, `PHASE12_RISK_VALIDATOR_DESIGN.md`, `MONTE_CARLO.md`, `scripts/phase12_risk_contract.py` | PARTIAL | validator and Monte Carlo are implemented and tested; no validated risk-policy conclusion (A-04 absent) |
| 14 | `MONITORING_VALIDATION_REPORT.md` | `MONITORING_OPERATIONS.md`, `PHASE7_ACCEPTANCE_REPORT.md` | PRESENT (equivalent) | Phase 7 accepted under D-049 |
| 15 | `INTEGRATION_TEST_REPORT.md` | `PHASE8_PLAN.md`, `src/guardian/integration.py` | PARTIAL | Phase 8 accepted under D-052; the consolidated test report lives in the decision log, not in one file |
| 16 | `REMEDIATION_REPORT.md` | `reports/PHASE2-REMEDIATION-REPORT.md`, `PROJECT_STATE.md` (Phase 10) | PRESENT (equivalent) | Phase 10 accepted under D-054 |
| 17 | `DEMO_READINESS_REPORT.md` | `PHASE11_PLAN.md`, `PHASE11_CONTROL_EVIDENCE_MATRIX.md`, `PHASE11_RECOVERY_RUNBOOK.md` | PRESENT (equivalent) | Phase 11 accepted under D-056 |
| 18 | `FINAL_EVIDENCE_MANIFEST.json` | `FINAL_EVIDENCE_MANIFEST.json` | PRESENT (generated) | hashes of the generated document set |
| 19 | `FINAL_SHA256SUMS.txt` | `FINAL_SHA256SUMS.txt` | PRESENT (generated) | `sha256sum -c` compatible |
| 20 | `FINAL_HANDOFF.md` | `reports/FINAL_HANDOFF_REPORT.md` | PRESENT (equivalent) | Persian owner summary in `reports/OWNER_SUMMARY_FA.md` |

## Documents the mandate asks for indirectly

| Item | File | Status |
|---|---|---|
| Four-pass checklists | `checklist_contradictions.yaml`, `checklist_scope.yaml`, `checklist_security.yaml`, `checklist_evidence.yaml` | PRESENT (generated, self-assessed; two items `PENDING` for independent review) |
| Authorization interpretation | `AUTHORIZATION_REGISTER.md` | PRESENT |
| Experiment ledger | `src/guardian/domain/experiment_ledger.py` + `RISK_EXPERIMENT_LAB.md` | PRESENT (hash-chained, append-only) |
| Broker cost model | `data/metadata/broker_spec_xauusd.json`, `reports/BROKER_SPECIFICATION_REPORT.md` | PARTIAL — symbol constants verified, commission `UNKNOWN` |
| Timezone analysis | `reports/RESEARCH_UTC_CORRECTED.md`, `evidence/data/*server_time*.json` | PRESENT — rule unverified, which is recorded as a blocker |

## What is deliberately not produced

- **A completion percentage presented as acceptance.** The ledger reports a provisional weighted figure and
  states that it mixes implementation with acceptance.
- **An independent review.** No separate reviewer context exists here, so every new deliverable is
  `SELF_REVIEWED` with `INDEPENDENT_REVIEW_PENDING`.
- **A Phase 12 dry-run or LIVE-impossibility package.** The authorization gate is blocked; producing those
  artifacts would imply a readiness that does not exist.
