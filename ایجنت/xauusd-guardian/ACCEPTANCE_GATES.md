# ACCEPTANCE GATES — final evaluation

Ten gates, each with its own state. A gate is `ACCEPTED` only when its own criteria are met with
traceable evidence, and no gate may be closed on the implementer's own word — that is why every gate
here is `BLOCKED` or `IN_PROGRESS` while `G9` is blocked.
States: `NOT_STARTED | IN_PROGRESS | BLOCKED | ACCEPTED | REJECTED`. Evaluated 2026-12-09.

| Gate | Criterion | State | Evidence / blocking reason |
|---|---|---|---|
| G1 Repository Integrity | branches, tasks, decisions, evidence traceable | **IN_PROGRESS** | 27 registered tasks classified (2 withdrawn as duplicates), 37 decision IDs cited in the phase table, 56/56 logs mirrored; acceptance withheld pending G9 |
| G2 Engine Correctness | verified defects fixed and regression-tested | **IN_PROGRESS** | short ASK + exit index fixed and red/green proven (`5afffc2`); intrabar, long-symmetry, accounting tests mutation-proven; **not inspected** |
| G3 Data Integrity | provenance and timestamp handling validated | **BLOCKED** | structural integrity verified (3,234,040 M1, 0 duplicates, 0 weekend bars, hashes exact); timestamp *validation* needs B-02 |
| G4 Broker Model | timezone, DST, sessions, specs, costs evidenced | **BLOCKED** | evidence matrix (2026-12-10): 11/16 requirements measured and attributable for the current DEMO server; EU-DST REJECTED at 79.54 %; commission `UNKNOWN`, sessions and effective dates `MISSING` |
| G5 Pine Conversion | full source, faithful port, integration, parity | **BLOCKED** | source absent — 0 `.pine` files, 0 hits in working tree, git history and all objects (B-03) |
| G6 Backtest Validity | reproducible execution with valid data and justified assumptions | **BLOCKED** | harness is reproducible (T-026) but the time axis is uncertified and the engine has no swap term |
| G7 Scientific Validation | walk-forward, leakage, OOS, robustness | **BLOCKED** | depends on G6 |
| G8 Risk and Safety | boundaries and failure behaviour tested | **IN_PROGRESS** | fail-closed boundary mutation-swept (9/10 guards killed, 10th exercised); policy values absent (B-06) |
| G9 Independent Inspection | genuine independent review of the exact candidate | **BLOCKED** | an attempt exists (`docs/evidence/T012-INDEPENDENT-INSPECTION-5afffc2-20261209-R2.md`): content **PASS on 9/9 criteria**, but `INDEPENDENCE_NOT_ESTABLISHED` — same account/workstation, no fresh environment, no enforced read-only access. B-01 stays open |
| G10 Final Delivery | artefacts, tests, docs, hashes, reproduction | **IN_PROGRESS** | `RELEASE_MANIFEST_20261210.json` inventories 218 artefacts with verified SHA-256 (0 missing, 0 mismatched); desktop-backup comparison blocked (B-07); completeness depends on G2–G9 |

**Gates ACCEPTED: 0 / 10.**

## Gate-closing actions

| Gate | What would move it | Who |
|---|---|---|
| G1, G2, G8 | independent inspection of `5afffc2` | B-01 |
| G3, G4, G6, G7 | dated broker documents (offset, DST, sessions, commission, swap) | B-02 |
| G5 | the Pine v5 source file | B-03 |
| G9 | an inspector that is not the implementer | B-01 |
| G10 | follows the rest | — |

## Standing rules

A green CI on another branch is not validation of this candidate. Unit tests are not Pine parity.
Self-review is not independent inspection. An unverified broker assumption cannot produce a valid
backtest. A reproducible artefact is not an accepted result. Trading authorization remains `NONE`.

## Addendum — PR #43 candidate review (2026-12-25)

This addendum records the current PR #43 branch review and does not change any G1–G10 state above.

- PR #43 exact code snapshot 5cce12770bfc7e04e170e83ff79214e04f9c1e5f has green Guardian CI, root Python 3.10/3.12 CI, and Drift Sentinel. This is engineering evidence only.
- R43-02 is technically remediated with migration 0004 and regression/reversal tests; R43-01 remains blocked by D-021 owner approval.
- The PR mixes Guardian changes with the separate root research system, contains local Windows profile-path disclosures requiring owner review, and still lacks eligible independent inspection and required human approval.
- G9 remains BLOCKED; **Gates ACCEPTED remains 0 / 10**. A green CI or a resolved inline thread does not close G9 or authorize merge.
- PR #42 live-data readiness remains BLOCKED: its two CI jobs fail the A4 fixture tests because data/sample_300k.tsv is absent; no actual Windows/MT5 diagnostic run was performed.
- REFERENCE_BACKTEST remains BLOCKED. Trading authorization remains NONE.

