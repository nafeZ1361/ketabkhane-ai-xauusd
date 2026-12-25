# A7 — RISK BOUNDARY: MUTATION SWEEP AND THE ONE SURVIVING GUARD

Date: 2026-12-09 · canonical `5afffc2` · HEAD `fa642b7` unchanged · no commit, push, merge or branch change.
Method: instead of inventing a defect, every fail-closed guard in `guardian/firewall/risk.py` was
deleted one at a time and the existing 13-test suite was run against each mutant.

## 1. The sweep

Command per mutant: `pytest tests/unit/test_firewall_risk.py -q --tb=no -p no:cacheprovider`
(Python 3.11.8, pytest 9.2.0). A mutant is *killed* when the suite fails.

| # | Guard removed / changed | Killed by | Verdict |
|---|---|---|---|
| 1 | `type(spec) is not RiskSpec` | `test_wrong_spec_type_is_denied` | killed |
| 2 | input `_exact_decimal` check | `test_invalid_proposed_lots_are_denied` | killed |
| 3 | spec-field `_exact_decimal` check | `test_low_level_mutation_of_frozen_spec_is_denied` | killed |
| 4 | `max_lot % lot_step != 0` | `test_non_step_aligned_broker_cap_is_denied` | killed |
| 5 | `proposed_lots <= 0` | `test_unsafe_proposed_sizes_are_denied` | killed |
| 6 | `proposed_lots < min_lot` | `test_unsafe_proposed_sizes_are_denied` | killed |
| 7 | `proposed_lots > max_lot or proposed_lots > maximum` | `test_unsafe_proposed_sizes_are_denied` | killed |
| 8 | `proposed_lots % lot_step != 0` | `test_unsafe_proposed_sizes_are_denied` | killed |
| 9 | **`proposed_risk > risk_budget`** | **nothing — 13/13 still green** | **SURVIVED** |
| 10 | `except Exception` narrowed to `except ZeroDivisionError` | `test_decimal_context_failure_fails_closed` | killed |

Nine of ten guards are genuinely discriminating. One is not.

## 2. Why guard 9 survived — and why it still matters

The check is **unreachable through the public API**: `position_size` returns a value floored to
`lot_step` such that `lots × stop_points × value_per_point_lot ≤ equity × risk_fraction`. The
preceding check `proposed_lots > maximum` therefore already guarantees the budget cannot be
exceeded. Probed over 16 (equity, stop) combinations: every ratio stayed ≤ 1.0; the guard never fired.

That makes it a **defence-in-depth backstop, not dead code**: it exists to catch a *future regression
in the recomputation* (for example if the rounding direction were changed). No input can reach it
today, so no input can prove it works — the only way to exercise it is to simulate that regression.

## 3. What was added

`tests/unit/test_firewall_risk_defence_in_depth.py` — 3 tests, patch
`reports/patches/T024-firewall-defence-in-depth-tests.patch`
(`sha256 1f6975efbc5114ca6635d6495238df33861bb5d7c7d6b56fb87b903c84cef97c`, verified to apply
cleanly and reproduce the file byte-identically).

| Test | What it pins |
|---|---|
| `test_budget_backstop_denies_a_recomputation_that_returns_too_much` | replaces `position_size` with one that returns 1.50 lots where the budget allows 1.00; every earlier check passes, so only the backstop can deny → `PROPOSED_RISK_EXCEEDS_BUDGET` |
| `test_a_passing_decision_cannot_be_read_as_an_authorization` | the decision's field set is exactly `{within_risk_limit, reason_code, recomputed_max_lots}`, carries no `authorized`/`permission`/`order`/`volume`/`price` surface, and the module imports no `MetaTrader5` and contains no `order_send`/`order_check`/`positions_get`/`account_info` |
| `test_the_backstop_is_reachable_only_through_an_oversized_recomputation` | with the real engine the same inputs stay inside the budget — keeps the first test from becoming vacuous |

## 4. Mutation proofs for the new tests

| Mutation | Result |
|---|---|
| delete `if proposed_risk > risk_budget:` | `AssertionError: assert True is False` — the decision wrongly reports `RISK_WITHIN_LIMIT`, exit 1 |
| add `authorized: bool = True` to `RiskBoundaryDecision` | `AssertionError: assert {'authorized', …} == {'reason_code', …}`, exit 1 |

Engine and dataclass restored and verified byte-identical after each mutant.

## 5. Results

| Run | Result |
|---|---|
| `test_firewall_risk_defence_in_depth.py` | **3 passed**, 0.33 s, exit 0 |
| `test_firewall_risk.py` + new file + `test_risk_sizing.py` | **67 passed**, 0.95 s, exit 0 |

## 6. What this does and does not establish

**Does:** the risk boundary's arithmetic guards are individually necessary and individually tested;
the two properties the module only asserted in prose ("a PASS is not an execution authorization",
and the budget backstop) are now executable assertions.

**Does not:** prove any risk *policy*. `risk_fraction`, `max_lot`, `min_lot` and `lot_step` remain
caller-supplied; no capital figure, loss limit, daily/weekly cap or exposure aggregation exists or was
invented. Those are owner policy values (A7 §"Do not invent"), and `G8` stays `IN_PROGRESS`.

Trading authorization remains `NONE`.

## 7. Blockers

```
B-01 inspector      | no eligible independent inspector | acceptance | all engineering | owner assigns | on assignment
B-06 risk policy    | owner has not supplied capital, risk %, loss limits | daily/weekly limits, exposure aggregation | engine + data work | owner defines policy | on decision
B-02 broker evidence| DST/commission/swap | T-006–T-008 |  | owner supplies | on receipt
B-03 pine source    | file absent | conversion |  | owner places file | on receipt
B-04 main CI        | red, logs unreadable without token | T-013 |  | read-only token | when available
```
