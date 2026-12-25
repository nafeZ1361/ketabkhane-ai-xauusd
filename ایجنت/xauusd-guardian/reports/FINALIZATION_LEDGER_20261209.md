# FINALIZATION LEDGER — 2026-12-09

Scope freeze. No new tasks. Every registered task receives exactly one status.
Session `2026-12-09T19:52:58Z` / `23:22:58+03:30` (Asia/Tehran).
Branch `fix/w1-timezone-validation` · HEAD `fa642b724cd3b5cc0d83e59b608dae646fde81b5` — unchanged
throughout. 13 tracked modifications, all pre-existing or governance docs.

## 1. Verified truth (re-measured this session, not inherited)

| Fact | Value |
|---|---|
| HEAD / branch | `fa642b7` / `fix/w1-timezone-validation` |
| Open PRs | **30** (REST, live) |
| `origin/main` | `c667cdb`, **18/18 check runs `failure`** (governance drift sentinel) |
| Registered tasks | **26** (T-001 … T-026) |
| Log mirror | `docs/agent-log/` = `ایجنت/agent-log/`, 55 files each, 0 mismatches |
| Approval records | 6, structurally valid, chain intact, **0 carry the 12-field authorization profile** |

## 2. Finalization ledger — one status per task

`COMPLETE` = acceptance evidence present · `IMPLEMENTATION COMPLETE / ACCEPTANCE PENDING` = code and
tests exist, independent inspection outstanding · `BLOCKED` = one precise external dependency ·
`DUPLICATE` = superseded by a canonical task · `NOT REQUIRED` = outside approved scope.

| ID | Task | Status | Evidence / reason |
|---|---|---|---|
| T-001 | Recovery audit | **COMPLETE** | `RECOVERY_AUDIT_20261209.md` `3e1b11ba…faa0` |
| T-002 | Verify every historical lead | **COMPLETE** | `TECHNICAL_AUDIT_20261209.md` §1, 14/14 leads measured |
| T-003 | Raw dataset identity | **COMPLETE** | `sha256 7556a810…34af`, 3,234,040 rows |
| T-004 | Corrected DB identity | **COMPLETE** | `sha256 2cb882e6…f2f6`, M1+M5 = 3,881,786, 0 duplicates. Timezone semantics deliberately excluded — that is T-006 |
| T-005 | Engine short-side + exit-index defects | **IMPLEMENTATION COMPLETE / ACCEPTANCE PENDING** | red/green proven on `5afffc2`; 62 backtest tests; not inspected, not merged |
| T-006 | Broker server time / DST | **BLOCKED** | owner must supply dated broker evidence; dataset metadata itself says `UNVERIFIED` |
| T-007 | Reference backtest on corrected DB | **BLOCKED** | depends on T-006; running it now would produce a precise-looking meaningless number |
| T-008 | Cost model (commission/swap/slippage) | **BLOCKED** | no commission schedule or swap table; engine has no swap term at all |
| T-009 | Pine v5 source | **BLOCKED** | exhaustive search: 0 `.pine` files, 0 hits in working tree, git history and all objects |
| T-010 | Task registry | **COMPLETE** | single ledger, no duplicates |
| T-011 | Independent inspection | **BLOCKED** | no eligible inspector engaged (B-01) |
| T-012 | Canonical reference selection | **COMPLETE** | D-061; engine byte-identical between #33 and #30; one test difference |
| T-013 | `main` governance drift | **BLOCKED** | failure text needs an authenticated token |
| T-014 | Project-state reconciliation | **COMPLETE** | D-062; every phase row cites a decision ID and the tree holding it |
| T-015 | Approval schema + validator | **COMPLETE** (implementation) | schema, validator, 12 tests; records remain non-conforming — that is B-05, not this task |
| T-016 | ML evaluation (PR #5) | **BLOCKED** | cannot precede an accepted validation foundation |
| T-017 | T-012 verification report | **COMPLETE** | `T012_ENGINE_VERIFICATION_20261209.md` |
| T-018 | Current-state pointer | **COMPLETE** | `RECOVERY_AUDIT_CURRENT.md` |
| T-019 | Mistake register | **COMPLETE** | `MISTAKE_REGISTER.md`, M-001…M-004 |
| T-020 | Intrabar ambiguity test | **COMPLETE** | mutation: target-first ordering fails the test |
| T-021 | Phase-table sub-deliverable | **DUPLICATE** → canonical **T-014** | same reconciliation, split administratively; closed here, evidence retained in T-014 |
| T-022 | Long-side BID symmetry | **COMPLETE** | mutation: spread-shifted long side → `END_OF_DATA` |
| T-023 | Position accounting | **COMPLETE** | 3 mutations, each caught |
| T-024 | Risk boundary defence-in-depth | **COMPLETE** | 9/10 guards killed; surviving guard exercised via forced recomputation |
| T-025 | Dataset integrity invariants | **COMPLETE** | 9 tests, 2 mutations, original DB hash unchanged |
| T-026 | Reproducible backtest harness (A6) | **IMPLEMENTATION COMPLETE / ACCEPTANCE PENDING** | required by G6/G10 reproducibility; 20 tests + 3 mutations; not inspected |

**Tally:** COMPLETE 16 · IMPLEMENTATION COMPLETE/ACCEPTANCE PENDING 2 · BLOCKED 7 · DUPLICATE 1 = 26.

## 3. Step 2 — is A6 (T-026) required?

Yes, and it is now done, not deferred: G6 requires "backtest assumptions and execution model valid,
reproducible, and evidence-backed" and G10 requires "artefacts, tests, documentation, hashes, and
reproduction instructions". A6 is the only existing mechanism that produces a reproducible hash for a
run and refuses to over-claim authority. It was implemented once, tested, and stopped there. **No
further framework work is authorised by any acceptance criterion.**

A5 (indicator scaffold) was considered and **not** built: with B-03 open there is no source to be
faithful to, so any interface would be an optional design invention — explicitly forbidden by this
directive. It stays behind B-03.

## 4. Step 4 — blocker register

| Blocker | Exact missing evidence | Why necessary | Can the repo resolve it alone? | External input required | Engineering completion possible while open? |
|---|---|---|---|---|---|
| **B-01** Independent inspection | an inspector distinct from the implementer, clean environment, exact commit, sealed verdict | no gate can be `ACCEPTED` on self-review | **No** — AutoClaw cannot be its own inspector | engage `GuardianInspector` or another qualified identity | **Yes** — all engineering is already written and tested; only acceptance is withheld |
| **B-02** Broker model | dated broker statement: server offset, DST rule, session calendar, commission schedule with effective dates, swap rates | every timestamp, cost and session assumption is currently `UNVERIFIED`/`UNKNOWN` | **No** — a local observation cannot prove a historical rule (the EU-DST model was already tested and rejected at 79.5 %) | one document set from Aron Markets | **Yes** — engineering is complete; the *authoritative backtest* is what is blocked, not the code |
| **B-03** Pine source | `DIY Custom Strategy Builder [ZP] - v1`, Pine v5 | G5 requires faithful conversion; formulas cannot be invented | **No** — proven absent from working tree, git history and all objects | owner places the `.pine` file at `ایجنت/xauusd-guardian/pine/` | **No for G5**, yes for every other gate |
| **B-04** CI log access | read-only token for Actions logs | `main` has 18/18 failing checks; the failure text is unreadable | **No** — requires credentials | read-only token | **Yes** — it blocks diagnosis of a governance gate, not the code |
| **B-05** Approval records | an authenticated, signed, expiring, revocable record per protected action | the six existing records prove only that their bodies are unedited | **No** — a hash chain is not an identity | owner re-issues approvals against the 12-field profile | **Yes** — nothing in this repository needs a protected action to be finished |
| **B-06** Risk policy | capital, risk %, daily/weekly loss limits | A7 requires tested limits; inventing them would be fabricating policy | **No** — owner policy decision | written risk policy | **Yes** — the fail-closed machinery is tested; only the numbers are missing |

## 5. Step 5 — two results, never conflated

### A. ENGINEERING COMPLETION

Criteria: every deliverable that can be produced inside the repository, with tests, without external
input.

| Engineering deliverable (locally solvable) | State |
|---|---|
| Repository/state traceability (T-014, D-062) | complete |
| Engine correctness fixes + regression tests (T-005, T-012, T-017, T-020, T-022, T-023) | complete, tested |
| Dataset integrity invariants (T-025) | complete, tested |
| Reproducible harness (T-026) | complete, tested |
| Approval schema + validator (T-015) | complete, tested |
| Risk-boundary safety tests (T-024) | complete, tested |
| Pine conversion (T-009) | **not producible — B-03** |

**Engineering completion: 6 of 7 = 86 %.** Denominator is the set of engineering deliverables named
in the gates that can be produced locally; it is not a task count.
**Test verification of those deliverables: 6 of 6 = 100 %** — every one of them has an executed,
green, mutation-checked suite (1,261 tests in the last full run).

### B. OPERATIONAL TRADING READINESS

| Precondition | State |
|---|---|
| Broker timezone/DST/session validated | **NOT ESTABLISHED** (B-02) |
| Cost model evidenced | **NOT ESTABLISHED** (B-02) |
| Pine source parity | **NOT ESTABLISHED** (B-03) |
| Scientific / out-of-sample validation | **NOT DONE** — cannot precede the two above |
| Risk policy values approved | **NOT ESTABLISHED** (B-06) |
| Independent acceptance | **NOT RUN** (B-01) |
| Trading authorization | **NONE** |

**Operational readiness: NOT ESTABLISHED (0 of 7 preconditions).** Engineering completion does not
imply readiness, and 86 % here says nothing about whether the strategy works.

## 6. Acceptance gates — final evaluation

| Gate | Status | Blocking reason |
|---|---|---|
| G1 Repository Integrity | **IN_PROGRESS** | traceability complete; acceptance withheld pending G9 (no self-approval) |
| G2 Engine Correctness | **IN_PROGRESS** | fixes tested; inspection outstanding |
| G3 Data Integrity | **BLOCKED** | structural integrity verified; timestamp validation needs B-02 |
| G4 Broker Model | **BLOCKED** | B-02 |
| G5 Pine Conversion | **BLOCKED** | B-03 |
| G6 Backtest Validity | **BLOCKED** | B-02 |
| G7 Scientific Validation | **BLOCKED** | depends on G6 |
| G8 Risk and Safety | **IN_PROGRESS** | fail-closed machinery tested; policy values B-06 |
| G9 Independent Inspection | **BLOCKED** | B-01 |
| G10 Final Delivery | **IN_PROGRESS** | artefacts exist; completeness depends on G2–G9 |

**Gates ACCEPTED: 0 of 10.** This is the correct number while G9 is blocked: no gate may be closed on
the implementer's own word.

## 7. Test evidence (last executed, this session chain)

| Command | Result |
|---|---|
| `pytest tests/unit` (dataset tests enabled) | **1261 passed**, 0 failed, 0 skipped, 98.48 s, exit 0 |
| `pytest tests/unit/test_repro_harness.py` | **20 passed**, 0.80 s, exit 0 |
| `pytest tests/unit/test_dataset_integrity.py` | **9 passed**, 34.48 s, exit 0 |
| `pytest tests/unit/test_firewall_risk.py test_firewall_risk_defence_in_depth.py test_risk_sizing.py` | **67 passed**, 0.95 s, exit 0 |

Python 3.11.8 · pytest 9.2.0 · SQLite 3.43.1.

## 8. PR / CI disposition (recommendation only — no action taken)

- 30 open PRs, 0 merged since `c667cdb` (2026-11-22).
- PR #33 canonical (D-061); PR #30 superseded duplicate; PR #35/#36 share one head commit.
- `main` is red on the governance drift sentinel (18/18). Merging the PR chain will not fix it: the
  failure is a documentation claim mismatch on `main`'s own files.
- Nothing was merged, closed, retargeted, rebased or pushed. All of that is owner-authorised work.

## 9. Owner actions (finite, complete)

1. **B-01** — name an independent inspector for `5afffc2`.
2. **B-02** — supply dated Aron Markets documents: server offset, DST rule, session calendar,
   commission schedule with effective dates, swap rates.
3. **B-03** — place the Pine v5 source at `ایجنت/xauusd-guardian/pine/`.
4. **B-04** — provide a read-only token so the drift-sentinel failure can be read.
5. **B-05** — re-issue approvals against the 12-field profile (schema and validator are ready:
   `python scripts/validate_approvals.py --strict-authorization` currently exits 1).
6. **B-06** — state the risk policy (capital basis, risk fraction, daily/weekly loss limits).
7. Merge/PR decisions, when ready to act.

## 10. What this ledger does not do

It does not claim the strategy works, the data is UTC-correct, the broker costs are known, the
project is ready to trade, or that any gate has passed. It closes the locally solvable work and names
the six things that only the owner can unblock.


## Addendum — 2026-12-10 (post-dating)

1. **An independent inspection attempt exists**: `docs/evidence/T012-INDEPENDENT-INSPECTION-5afffc2-20261209-R2.md`
   (`75045d02…3311`). Content verdict: **PASS on all nine criteria**. Task verdict:
   **`INDEPENDENCE_NOT_ESTABLISHED`** — same repository, same Windows account, same workstation, no
   fresh environment, no enforced read-only access. §5 of this ledger (G9 BLOCKED, 0/10 accepted)
   therefore stands unchanged; B-01 is narrower than it looked but still open.
2. **T-027 is a duplicate and is withdrawn.** The four T-012 coverage gaps were already closed by
   `docs/evidence/T012-GAP-TESTS-20261210.patch` (`19afad18…b8458`) before this session reproduced
   three of them. Registry tally is now 27 registered tasks: 17 PASS, 1 TESTED, 5 BLOCKED, 2 NOT_RUN,
   2 DUPLICATE.