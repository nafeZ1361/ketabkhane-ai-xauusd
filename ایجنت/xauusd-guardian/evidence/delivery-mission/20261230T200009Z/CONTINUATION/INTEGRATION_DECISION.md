# INTEGRATION_DECISION — continuation 2026-12-30T20:00:09Z (read-only; no merge executed)

Candidate reference: `409a5fcf27b1a8a85daa4afb06948aca9e4937a8` (tree `ff075936de58aeab848bf7f05fae55305b0effc2`, Guardian subtree `c992f946cb8255648e62760f02809a6115741f8e`), unchanged live. Gate 1/5 remain BLOCKED pending the 3 owner decisions; this file only dispositions each change with file-level evidence.

| PR | Head | Files (Guardian-path) | In candidate tree | Decision | Rationale |
|---|---|---|---|---|---|
| #38 | `6cb17dd9` | 268 (234) | 255 | DEFER | 265-file overlap with #39 (duplicate lineage); candidate line already supersets; cherry-pick only file-level after freeze |
| #39 | `2d7d6fac` | 314 (231) | 277 | DEFER | Same duplicate-lineage problem (248 overlap with #43); 15/15 checks do not override provenance |
| #40 | `b7672d9f` | 6 (5) | 6 | REWORK (priority 1) | Exact 3-file delta vs candidate (PR40_DELTA.md); apply+test on frozen candidate in Stage 3 |
| #41 | `2ff93a7e` | 4 (0) | 2 | DEFER | Inspector workflow only; overlaps candidate `.github/guardian-inspector/` |
| #43 | `d338d4bf` | 897 (290) | 268 | DEFER | Ledger delta vs main is huge (897 files); reconcile against candidate ledger in Stage 6 |
| #44 | `903ec736` | 62 (7) | 31 | DEFER | Root research hardening; parent of #45 |
| #45 | `5d8060b9` | 58 (24) | 26 | BLOCKED (current head) | `mergeable=False/dirty`; depends on #44; 0 recorded checks |
| #46 | `093f7a0b` | 111 (71) | 32 | EXCLUDE (current head) | RED 0/3 checks; do not integrate a red, divergent head |
| #47 | `5919177f` | 43 (0) | 19 | EXCLUDE from Guardian | Independent mt5-ea package; 0 Guardian-path files |

## Typo-path files on candidate (provenance BLOCKED — owner disposition required)
| Path | Blob | Bytes |
|---|---|---|
| `ایجانت/agent-log/2026-12-11-guardian-completion-audit.md` | `1ca297e67527…` | 2749 |
| `ایجانت/xauusd-guardian/PHASE5_F5_KILL_SWITCH_PLAN.md` | `929d46b6dec0…` | 1896 |
| `ایجانت/xauusd-guardian/src/guardian/firewall/kill_switch.py` | `2ba3b9503dc2…` | 5145 |
| `ایجانت/xauusd-guardian/tests/unit/test_firewall_kill_switch.py` | `6b971842ebc5…` | 3152 |

Critical note: typo-path `kill_switch.py` (5,145 B) is a different, smaller variant from the canonical-path `kill_switch.py` (14,428 B, blob `9862ea32…`). Neither may be chosen by guesswork.

## Gate decision
`BLOCKED` — every change now has a disposition, but execution (freeze/cherry-pick/test) still requires the 3 owner decisions. No PR merged/closed; `main` untouched.
