# Phase 5 F6 — Disabled Execution Boundary

Status: **PRE-REGISTERED — 0/15**

## Mission

Prove that Phase 5 contains no execution capability. F6 is a negative capability gate:
the firewall may validate policy/risk/safety state, but it must not construct, check, submit,
modify, or close broker orders.

## Frozen constraints

- No `MetaTrader5.order_send`, `order_check`, or equivalent broker order API.
- No order-request construction or broker execution adapter.
- No LIVE execution path.
- No DEMO activation or order submission.
- No account balance/equity/margin/profit access.
- F2 remains deny-by-default for execution operations.
- F4 worker remains execution-incapable.
- F5 kill switch remains safety-state only.

## Acceptance

1. Focused F6 tests cover all known execution operation names and fail-closed policy decisions.
2. Static source scan independently finds zero forbidden order/execution APIs in Guardian production code.
3. Full suite and compileall pass.
4. Mutation/negative-control evidence demonstrates the execution boundary is actually tested.
5. Exact frozen source is inspected by a separately pinned independent Inspector.
6. No unrelated safety or execution scope is added.

No F6 points until independent PASS.


## CI corroboration

Guardian CI run `46278432364` completed SUCCESS on the F6 branch; the full suite completed with **544 passed** and compileall exit 0. This is regression evidence only and does not substitute for independent acceptance.
