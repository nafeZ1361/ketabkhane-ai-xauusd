"""Positive/negative tests for the Phase 12 execution-boundary contract.

Every case describes a request; nothing is executed, imported from a broker, or
read from an account. The suite pins each denial reason so a removed guard is a
failing test rather than a silent behaviour change.
"""

from __future__ import annotations

import ast
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path

import pytest

from scripts.phase12_boundary import (
    AccountScope,
    AuthorizationEvidence,
    BoundaryDecision,
    DataState,
    ExecutionMode,
    ExecutionRequest,
    ExecutionWindow,
    MarketConditions,
    ResponseClass,
    RiskLimits,
    validate_execution_request,
)

MODULE = Path(__file__).resolve().parents[2] / "scripts" / "phase12_boundary.py"
NOW = datetime(2026, 12, 3, 12, 0, tzinfo=timezone.utc)


def admissible_request() -> ExecutionRequest:
    return ExecutionRequest(
        now_utc=NOW,
        window=ExecutionWindow(NOW - timedelta(hours=1), NOW + timedelta(hours=1)),
        account=AccountScope(
            mode=ExecutionMode.DEMO,
            symbol="XAUUSD.",
            expected_symbol="XAUUSD.",
            server_matches=True,
        ),
        authorization=AuthorizationEvidence(
            a09_present=True,
            a09_hash_valid=True,
            risk_data_authorized=True,
            demo_window_authorized=True,
        ),
        risk=RiskLimits(
            requested_lots=Decimal("0.10"),
            max_lots=Decimal("0.50"),
            requested_risk_fraction=Decimal("0.0025"),
            risk_fraction_cap=Decimal("0.0025"),
            aggregate_exposure_lots=Decimal("0.30"),
            max_aggregate_exposure_lots=Decimal("1.00"),
        ),
        market=MarketConditions(
            data_state=DataState.FRESH,
            spread_points=20,
            max_spread_points=40,
            kill_switch_engaged=False,
            stop_loss_present=True,
            stop_loss_points=Decimal("300"),
            stop_loss_side_valid=True,
        ),
        response=ResponseClass.ACK_SUCCESS,
    )


def deny_reason(request: ExecutionRequest) -> str:
    decision: BoundaryDecision = validate_execution_request(request)
    assert decision.allowed is False, "expected the contract to deny"
    assert decision.exit_code == 2
    return decision.reason


def test_admissible_request_is_allowed() -> None:
    decision = validate_execution_request(admissible_request())
    assert decision.allowed is True
    assert decision.reason == "ADMISSIBLE"
    assert decision.exit_code == 0


def test_live_mode_is_forbidden() -> None:
    request = admissible_request()
    request = replace(request, account=replace(request.account, mode=ExecutionMode.LIVE))
    assert deny_reason(request) == "LIVE_MODE_FORBIDDEN"


def test_contest_and_simulated_modes_are_forbidden() -> None:
    for mode in (ExecutionMode.CONTEST, ExecutionMode.SIMULATED):
        request = admissible_request()
        request = replace(request, account=replace(request.account, mode=mode))
        assert deny_reason(request) == "LIVE_MODE_FORBIDDEN"


def test_execution_outside_the_window_is_forbidden() -> None:
    request = admissible_request()
    request = replace(request, now_utc=NOW + timedelta(minutes=1))
    request = replace(request, window=ExecutionWindow(NOW - timedelta(hours=2), NOW))
    assert deny_reason(request) == "OUTSIDE_WINDOW"


def test_window_authorization_is_required() -> None:
    request = admissible_request()
    request = replace(request, authorization=replace(request.authorization, demo_window_authorized=False))
    assert deny_reason(request) == "AUTHORIZATION_MISSING"


def test_missing_approval_is_forbidden() -> None:
    request = admissible_request()
    request = replace(request, authorization=replace(request.authorization, a09_present=False))
    assert deny_reason(request) == "AUTHORIZATION_MISSING"


def test_invalid_approval_hash_is_forbidden() -> None:
    request = admissible_request()
    request = replace(request, authorization=replace(request.authorization, a09_hash_valid=False))
    assert deny_reason(request) == "AUTHORIZATION_HASH_INVALID"


def test_unauthorized_risk_data_is_forbidden() -> None:
    request = admissible_request()
    request = replace(request, authorization=replace(request.authorization, risk_data_authorized=False))
    assert deny_reason(request) == "RISK_DATA_UNAUTHORIZED"


def test_symbol_mismatch_is_forbidden() -> None:
    request = admissible_request()
    request = replace(request, account=replace(request.account, symbol="XAUUSD"))
    assert deny_reason(request) == "SYMBOL_MISMATCH"


def test_server_mismatch_is_forbidden() -> None:
    request = admissible_request()
    request = replace(request, account=replace(request.account, server_matches=False))
    assert deny_reason(request) == "SERVER_MISMATCH"


def test_per_trade_lot_escalation_is_forbidden() -> None:
    request = admissible_request()
    request = replace(request, risk=replace(request.risk, requested_lots=Decimal("0.51")))
    assert deny_reason(request) == "RISK_ESCALATION"


def test_risk_fraction_escalation_is_forbidden() -> None:
    request = admissible_request()
    request = replace(request, risk=replace(request.risk, requested_risk_fraction=Decimal("0.0026")))
    assert deny_reason(request) == "RISK_ESCALATION"


def test_aggregate_exposure_escalation_is_forbidden() -> None:
    request = admissible_request()
    request = replace(request, risk=replace(request.risk, aggregate_exposure_lots=Decimal("1.01")))
    assert deny_reason(request) == "RISK_ESCALATION"


def test_missing_stop_loss_is_forbidden() -> None:
    request = admissible_request()
    request = replace(request, market=replace(request.market, stop_loss_present=False))
    assert deny_reason(request) == "STOP_LOSS_MISSING"


def test_zero_stop_distance_is_forbidden() -> None:
    request = admissible_request()
    request = replace(request, market=replace(request.market, stop_loss_points=Decimal("0")))
    assert deny_reason(request) == "STOP_LOSS_MISSING"


def test_stop_loss_on_wrong_side_is_forbidden() -> None:
    request = admissible_request()
    request = replace(request, market=replace(request.market, stop_loss_side_valid=False))
    assert deny_reason(request) == "STOP_LOSS_INVALID_SIDE"


def test_stale_data_is_forbidden() -> None:
    for state in (DataState.STALE, DataState.UNKNOWN):
        request = admissible_request()
        request = replace(request, market=replace(request.market, data_state=state))
        assert deny_reason(request) == "STALE_DATA"


def test_spread_breach_is_forbidden() -> None:
    request = admissible_request()
    request = replace(request, market=replace(request.market, spread_points=41))
    assert deny_reason(request) == "SPREAD_BREACH"


def test_negative_spread_is_forbidden() -> None:
    request = admissible_request()
    request = replace(request, market=replace(request.market, spread_points=-1))
    assert deny_reason(request) == "SPREAD_BREACH"


def test_engaged_kill_switch_is_forbidden() -> None:
    request = admissible_request()
    request = replace(request, market=replace(request.market, kill_switch_engaged=True))
    assert deny_reason(request) == "KILL_SWITCH_ENGAGED"


def test_unexpected_execution_responses_are_forbidden() -> None:
    for response in (ResponseClass.ACK_FAILURE, ResponseClass.UNEXPECTED, ResponseClass.NONE):
        request = admissible_request()
        request = replace(request, response=response)
        assert deny_reason(request) == "UNEXPECTED_RESPONSE"


def test_malformed_request_is_denied() -> None:
    decision = validate_execution_request(object())  # type: ignore[arg-type]
    assert decision.allowed is False
    assert decision.reason == "MALFORMED_REQUEST"


def test_contract_module_has_no_broker_or_network_surface() -> None:
    source = MODULE.read_text(encoding="utf-8")
    tree = ast.parse(source, filename=str(MODULE))
    imported: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imported.add(node.module.split(".")[0])
    forbidden = {"MetaTrader5", "socket", "http", "urllib", "requests", "sqlite3", "subprocess", "os"}
    assert imported.isdisjoint(forbidden), f"forbidden imports: {sorted(imported & forbidden)}"
    for marker in ("order_send", "order_check", "order_calc", "account_info", "positions_get"):
        assert marker not in source


def test_contract_module_is_declared_versioned() -> None:
    source = MODULE.read_text(encoding="utf-8")
    assert 'CONTRACT_VERSION = "phase12.execution_boundary.v1"' in source
