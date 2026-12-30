# CANONICAL_SOURCE_MAP — Stage 0

- Generated: 2026-12-30T19:40:45Z
- Active working branch (fixed by session authority): `arena/0facbec5-ketabkhane-ai-xauusd`
- Active HEAD: `c667cdb5ed3ad2707a6205bb2c672c93f409c00e` (tree `1d5a7df7399b47e27211657ce2c85fc53534d13e`, shallow, no parent object locally)
- Guardian path in active HEAD: `ایجنت/xauusd-guardian/PHASE6_PLAN.md` only (1 file)

## Missing required documents in active revision (§1.2)
- MISSING `ایجنت/xauusd-guardian/AGENTS.md`
- MISSING `ایجنت/xauusd-guardian/PROJECT_STATE.md`
- MISSING `ایجنت/xauusd-guardian/DECISIONS_LOG.md`
- MISSING `ایجنت/xauusd-guardian/README.md`
- MISSING `ایجنت/xauusd-guardian/HANDOFF/00_READ_ME_FIRST.md`
- MISSING `ایجنت/xauusd-guardian/HANDOFF/02_ROADMAP.md`
- MISSING `ایجنت/xauusd-guardian/HANDOFF/03_AGENT_PROTOCOL.md`
- MISSING `ایجنت/xauusd-guardian/PHASE12_TRUSTED_INSPECTOR_ATTESTATION_CONTRACT.md`
- MISSING `ایجنت/xauusd-guardian/GUARDIAN_INTELLIGENCE_TARGET.md`
- MISSING `ایجنت/xauusd-guardian/GUARDIAN_INTELLIGENCE_GAP_AUDIT.md`
- MISSING `ایجنت/xauusd-guardian/reports/REPOSITORY_AUDIT_2026-12-29.md`

## Technical candidate lineage (live GitHub API)
| Label | Commit SHA | Tree SHA | Parent | Date UTC | Guardian files | PROJECT_STATE |
|---|---|---|---|---|---:|---|
| mission candidate | `409a5fcf27b1a8a85daa4afb06948aca9e4937a8` | `ff075936de58aeab848bf7f05fae55305b0effc2` | `973901e653ed` | 2026-12-30T19:36:36Z | 472 | PRESENT |
| phase12 gate | `ee3e1314931d97d8af4233a8804b9175c45a2329` | `026099bf00` | `973901e653ed` | 2026-12-29T20:55:29Z | 472 | PRESENT |
| audit 2026-12-29 | `973901e653ed38ff7ea4f11f47eddd97b25d6ddd` | `7b130be175` | `957bfca734d3` | 2026-12-29T20:12:37Z | 471 | PRESENT |
| PR #38 | `6cb17dd9e74a1773d724de09accfbca52be2ec19` | `b9f1078e94` | `6065d0a97283` | 2026-12-13T17:57:33Z | 235 | PRESENT |
| PR #39 | `2d7d6fac931e85c3665f05dee029141b5a0fbde8` | `0a8128952b` | `53748a9e26b7` | 2026-12-14T15:57:16Z | 232 | PRESENT |
| PR #43 | `d338d4bf3f71836d804a2c263ce7aea1dd687c06` | `832b56c8a1` | `5911dd58830a` | 2026-12-25T20:07:49Z | 290 | PRESENT |
| PR #44 | `903ec736c2ba4619cf7cce2b25367365a4ad3ceb` | `cac58d42b1` | `7ac899456664` | 2026-12-27T16:29:02Z | 8 | ABSENT |
| PR #45 | `5d8060b974eb0d74e31f9fe7c3a9dc8fe59bd3df` | `8f3b0b3e00` | `e568845fd05a` | 2026-12-27T16:34:57Z | 27 | ABSENT |
| PR #46 | `093f7a0bbd59c6c0b1437c2bdc9e2b830b0e737b` | `f7d408e3a6` | `3058c17fcab7` | 2026-12-27T16:29:33Z | 72 | ABSENT |
| PR #47 | `5919177fd34e40bff9006ff50a6326908736735a` | `60a4a88dfe` | `062e5b244d17` | 2026-12-30T19:12:36Z | 1 | ABSENT |

- `main` vs mission candidate: `diverged`, `ahead_by=1111`, `behind_by=1`, `merge_base=1dad9588083f210fca868f49358aff44826e6f2f`.
- All 11 §1.2 required Guardian documents are PRESENT on `409a5fcf…` (mission candidate) and ABSENT on active HEAD.
- **Path spelling anomaly:** mission candidate tree contains 3 files under `ایجانت/xauusd-guardian/` (U+0627 U+06CC U+062C **U+0627** U+0646 U+062A) in addition to `ایجنت/xauusd-guardian/` (U+0627 U+06CC U+062C U+0646 U+062A). Source provenance of those 3 files is UNKNOWN and must be resolved before freezing a candidate.
- **Conclusion (Stage 0):** technical canonical line for Guardian is `1dad9588… → … → 973901e6… → 409a5fcf…` (mission document branch) / `ee3e1314…` (attestation gate branch), NOT active branch `arena/0facbec5…` (which is based on `main` and contains no Guardian implementation). Import or switching to that line is NOT authorized under `EXECUTION_AUTHORITY = NONE` and §2.2; therefore `CANONICAL_SOURCE_BLOCKED` for engineering execution on the active branch, with technical candidate recorded.
