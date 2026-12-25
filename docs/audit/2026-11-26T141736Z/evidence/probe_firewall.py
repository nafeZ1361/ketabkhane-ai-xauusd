"""Independent adversarial probes for the F1 firewall contracts (inspection instrument).

Runs against a pristine checkout of 58878fd. Read-only: constructs contracts, prints
outcomes, writes nothing.
"""

from __future__ import annotations

import sys
from datetime import datetime, timedelta, timezone, tzinfo

from guardian.contracts.firewall import (
    FIREWALL_PROTOCOL,
    FIREWALL_SCHEMA_VERSION,
    FirewallContractError,
    FirewallRequest,
    FirewallResponse,
)

T = datetime(2026, 11, 24, 12, 0, tzinfo=timezone.utc)
results: list[tuple[str, str, str]] = []


def probe(name: str, fn, expect_raise: bool) -> None:
    try:
        value = fn()
        outcome = "ACCEPTED"
        detail = repr(value)[:60]
    except FirewallContractError as exc:
        outcome = "REJECTED(FirewallContractError)"
        detail = str(exc)[:70]
    except Exception as exc:  # noqa: BLE001
        outcome = f"RAISED({type(exc).__name__})"
        detail = str(exc)[:70]
    ok = ("REJECTED" in outcome) if expect_raise else (outcome == "ACCEPTED")
    results.append(("OK " if ok else "GAP", name, f"{outcome} :: {detail}"))


def req(**over):
    data = {
        "schema_version": FIREWALL_SCHEMA_VERSION,
        "protocol": FIREWALL_PROTOCOL,
        "request_id": "req-1",
        "message_type": "TEST",
        "issued_at_utc": "2026-11-24T12:00:00Z",
        "payload": {"k": "v"},
    }
    data.update(over)
    return FirewallRequest.from_dict(data)


print(f"schema_version={FIREWALL_SCHEMA_VERSION} protocol={FIREWALL_PROTOCOL}")

# 1. non-UTC offset through the parser
probe("A1 from_dict +02:00 offset", lambda: req(issued_at_utc="2026-11-24T12:00:00+02:00"), True)
probe("A2 from_dict +00:00 offset", lambda: req(issued_at_utc="2026-11-24T12:00:00+00:00"), False)
# 2. direct constructor with a non-UTC aware datetime
probe(
    "A3 direct +02:00 aware datetime",
    lambda: FirewallRequest("r", "T", datetime(2026, 11, 24, 12, 0, tzinfo=timezone(timedelta(hours=2))), {}),
    True,
)
# 3. payload that is not an object
probe("A4 payload is a list", lambda: FirewallRequest("r", "T", T, [1, 2]), True)
probe("A5 from_dict payload is a list", lambda: req(payload=[1, 2]), True)
# 4. non-finite floats
probe("A6 payload NaN", lambda: FirewallRequest("r", "T", T, {"x": float("nan")}), True)
probe("A7 payload +inf", lambda: FirewallRequest("r", "T", T, {"x": float("inf")}), True)
# 5. object keys
probe("A8 empty-string object key", lambda: FirewallRequest("r", "T", T, {"": 1}), True)
probe("A9 int object key", lambda: FirewallRequest("r", "T", T, {1: 2}), True)
# 6. nesting boundary (depth counts dict nesting; 65 rejected, 64 accepted)
def deep(n: int) -> dict:
    root: dict = {}
    cur = root
    for _ in range(n):
        nxt: dict = {}
        cur["n"] = nxt
        cur = nxt
    return root

probe("A10 nesting depth 64", lambda: FirewallRequest("r", "T", T, deep(64)), False)
probe("A11 nesting depth 65", lambda: FirewallRequest("r", "T", T, deep(65)), True)
# 7. container subclasses
class StrangeDict(dict):
    pass

class StrangeList(list):
    pass

probe("A12 dict subclass payload", lambda: FirewallRequest("r", "T", T, StrangeDict({"a": 1})), None or False)
probe("A13 list subclass in payload", lambda: FirewallRequest("r", "T", T, {"a": StrangeList([1])}), True)
# 8. bool/float schema version
probe("A14 schema_version True", lambda: FirewallRequest("r", "T", T, {}, schema_version=True), True)
probe("A15 schema_version 1.0", lambda: FirewallRequest("r", "T", T, {}, schema_version=1.0), True)
# 9. unbounded string sizes (no length cap expected -> documents DoS surface)
big = "x" * 1_000_000
probe("A16 1 MB request_id accepted?", lambda: FirewallRequest(big, "T", T, {}), None or False)
probe("A17 1 MB payload value", lambda: FirewallRequest("r", "T", T, {"k": big}), False)
# 10. response surface
probe("A18 response empty status", lambda: FirewallResponse("r", "", "C", T), True)
probe("A19 response round trip", lambda: FirewallResponse.from_dict(FirewallResponse("r", "REJECTED", "C", T).to_dict()), False)

failures = [r for r in results if r[0] == "GAP"]
for status, name, detail in results:
    print(f"{status} | {name} | {detail}")
print(f"SUMMARY ok={len(results) - len(failures)} gap={len(failures)} total={len(results)}")
sys.exit(0)
