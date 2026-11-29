"""F6 disabled execution-boundary tests."""

from __future__ import annotations

import ast
from datetime import datetime, timezone
from pathlib import Path

import pytest

from guardian.contracts.firewall import FirewallRequest
from guardian.firewall.policy import PolicyContext, authorize_request


CONTEXT = PolicyContext(phase=5, account_mode="DEMO")
NOW = datetime(2026, 11, 29, 12, 0, tzinfo=timezone.utc)


def _request(operation: str) -> FirewallRequest:
    return FirewallRequest(
        request_id="f6-test",
        message_type=operation,
        issued_at_utc=NOW,
        payload={},
    )


@pytest.mark.parametrize(
    "operation",
    [
        "DEMO_EXECUTION",
        "ORDER_CHECK",
        "ORDER_SEND",
        "ORDER_MODIFY",
        "ORDER_CLOSE",
        "LIVE_EXECUTION",
        "LIVE_ORDER_SEND",
    ],
)
def test_all_execution_operations_are_disabled(operation: str):
    decision = authorize_request(_request(operation), context=CONTEXT)
    assert decision.allowed is False
    assert decision.reason_code in {"DEMO_EXECUTION_DISABLED_IN_PHASE_5", "LIVE_MODE_PROHIBITED"}


def test_execution_boundary_does_not_construct_or_submit_orders():
    policy = __import__("guardian.firewall.policy", fromlist=["authorize_request"])
    assert not hasattr(policy, "order_send")
    assert not hasattr(policy, "order_check")


def test_guardian_source_has_no_order_api_calls():
    root = Path(__file__).resolve().parents[2] / "src" / "guardian"
    forbidden_calls = {"order_send", "order_check", "order_modify", "order_close"}
    violations: list[str] = []
    for path in root.rglob("*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
                if node.func.attr in forbidden_calls:
                    violations.append(f"{path}:{node.lineno}:{node.func.attr}")
    assert violations == []

# Evidence workflow trigger: artifact naming corrected before acceptance.
