"""F6 disabled execution-boundary tests."""

from __future__ import annotations

from datetime import datetime, timezone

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


def test_execution_boundary_does_not_construct_or_submit_orders():
    assert not hasattr(__import__("guardian.firewall.policy", fromlist=["authorize_request"]), "order_send")
    assert not hasattr(__import__("guardian.firewall.policy", fromlist=["authorize_request"]), "order_check")
