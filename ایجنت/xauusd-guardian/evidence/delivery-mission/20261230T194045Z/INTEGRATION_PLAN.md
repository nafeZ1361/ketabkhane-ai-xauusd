# INTEGRATION_PLAN — Stage 1 (read-only, no merges executed)

## Candidate-relative divergence (live /compare, base=`409a5fcf…`)
| Label | SHA | Status | Ahead/Behind/Files | Merge base |
|---|---|---|---|---|
| PR#38 | `6cb17dd9e74a` | diverged | ahead=7 behind=1111 files=269 | merge_base `1dad9588083f` |
| PR#39 | `2d7d6fac931e` | diverged | ahead=14 behind=1111 files=300 | merge_base `1dad9588083f` |
| PR#40 | `b7672d9f2148` | diverged | ahead=2 behind=21 files=3 | merge_base `19a19fde3615` |
| PR#41 | `2ff93a7ec7be` | diverged | ahead=12 behind=1111 files=5 | merge_base `1dad9588083f` |
| PR#43 | `d338d4bf3f71` | diverged | ahead=45 behind=1087 files=300 | merge_base `8a33cdd867d4` |
| PR#44 | `903ec736c2ba` | diverged | ahead=39 behind=1111 files=63 | merge_base `1dad9588083f` |
| PR#45 | `5d8060b974eb` | diverged | ahead=46 behind=1111 files=95 | merge_base `1dad9588083f` |
| PR#46 | `093f7a0bbd59` | diverged | ahead=4 behind=1111 files=112 | merge_base `1dad9588083f` |
| PR#47 | `5919177fd34e` | diverged | ahead=37 behind=1111 files=44 | merge_base `1dad9588083f` |
| phase12gate | `ee3e1314931d` | diverged | ahead=1 behind=1 files=1 | merge_base `973901e653ed` |
| audit1229 | `973901e653ed` | behind | ahead=0 behind=1 files=0 | merge_base `973901e653ed` |

## Per-change disposition (Stage 5 reconciliation input)
| Source | Decision | Rationale (evidence) |
|---|---|---|
| mission candidate `409a5fcf…` | INCLUDE (reference) | Only complete §1.2 set; includes MASTER_DELIVERY_MISSION |
| phase12 gate `ee3e1314…` | REWORK-CHECK | 1-file delta vs candidate; read exact file delta in Stage 4 before include |
| PR #38 `6cb17dd9` | DEFER | 235 Guardian files but 1111 behind candidate; file-level cherry-pick only after provenance map |
| PR #39 `2d7d6fac` | DEFER | Similar; 15/15 checks but stale base |
| PR #40 `b7672d9f` | REWORK-CHECK | F5 delta vs integrated line (base `19a19fde36`, only 21 behind candidate) — highest-value F5 source; must re-test on frozen candidate |
| PR #41 `2ff93a7e` | DEFER | Inspector workflow only; overlaps candidate `.github/guardian-inspector/` |
| PR #43 `d338d4bf` | DEFER | Ledger integrity; overlapping ledger code with candidate |
| PR #44/#45 | DEFER | Root research hardening; #45 depends on #44 |
| PR #46 | EXCLUDE (current head) | 0/3 checks, 3 failures — do not integrate red head |
| PR #47 | EXCLUDE from Guardian | Independent mt5-ea package; not Guardian source |
| typo-path files | BLOCKED | Provenance unknown; owner disposition required |

## Gate 1
`BLOCKED` — no critical change has unknown origin *within* the candidate line itself, but freeze+integration cannot execute under current authority (see CANONICAL_DECISION.md). Next: owner decisions (1)-(3).
