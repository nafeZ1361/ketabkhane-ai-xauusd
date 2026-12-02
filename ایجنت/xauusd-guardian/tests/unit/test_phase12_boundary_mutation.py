"""Mutation probes for the Phase 12 boundary contract.

For each guard, the contract source is copied to a temporary module with exactly
one guard neutralised. The corresponding denial case must then become allowed —
proof that the guard, and only that guard, holds the property in place.

The custody copy of the contract is never modified.
"""

from __future__ import annotations

import importlib.util
import sys
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path

import pytest

MODULE_PATH = Path(__file__).resolve().parents[2] / "scripts" / "phase12_boundary.py"
NOW = datetime(2026, 12, 3, 12, 0, tzinfo=timezone.utc)


def load_mutant(tmp_path: Path, index: int, source: str):
    path = tmp_path / f"mutant_{index}.py"
    path.write_text(source, encoding="utf-8")
    name = f"phase12_boundary_mutant_{index}"
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)  # type: ignore[union-attr]
    return module


def admissible(module):
    return module.ExecutionRequest(
        now_utc=NOW,
        window=module.ExecutionWindow(NOW - timedelta(hours=1), NOW + timedelta(hours=1)),
        account=module.AccountScope(
            mode=module.ExecutionMode.DEMO,
            symbol="XAUUSD.",
            expected_symbol="XAUUSD.",
            server_matches=True,
        ),
        authorization=module.AuthorizationEvidence(
            a09_present=True,
            a09_hash_valid=True,
            risk_data_authorized=True,
            demo_window_authorized=True,
        ),
        risk=module.RiskLimits(
            requested_lots=Decimal("0.10"),
            max_lots=Decimal("0.50"),
            requested_risk_fraction=Decimal("0.0025"),
            risk_fraction_cap=Decimal("0.0025"),
            aggregate_exposure_lots=Decimal("0.30"),
            max_aggregate_exposure_lots=Decimal("1.00"),
        ),
        market=module.MarketConditions(
            data_state=module.DataState.FRESH,
            spread_points=20,
            max_spread_points=40,
            kill_switch_engaged=False,
            stop_loss_present=True,
            stop_loss_points=Decimal("300"),
            stop_loss_side_valid=True,
        ),
        response=module.ResponseClass.ACK_SUCCESS,
    )


def violations(module):
    request = admissible(module)
    cases = {}
    cases["LIVE_MODE_FORBIDDEN"] = replace(
        request, account=replace(request.account, mode=module.ExecutionMode.LIVE)
    )
    cases["SYMBOL_MISMATCH"] = replace(
        request, account=replace(request.account, symbol="XAUUSD")
    )
    cases["OUTSIDE_WINDOW"] = replace(
        request, now_utc=NOW + timedelta(minutes=1),
        window=module.ExecutionWindow(NOW - timedelta(hours=2), NOW),
    )
    cases["AUTHORIZATION_HASH_INVALID"] = replace(
        request, authorization=replace(request.authorization, a09_hash_valid=False)
    )
    cases["RISK_ESCALATION"] = replace(
        request, risk=replace(request.risk, requested_lots=Decimal("0.51"))
    )
    cases["STOP_LOSS_MISSING"] = replace(
        request, market=replace(request.market, stop_loss_present=False)
    )
    cases["STALE_DATA"] = replace(
        request, market=replace(request.market, data_state=module.DataState.STALE)
    )
    cases["SPREAD_BREACH"] = replace(
        request, market=replace(request.market, spread_points=41)
    )
    cases["KILL_SWITCH_ENGAGED"] = replace(
        request, market=replace(request.market, kill_switch_engaged=True)
    )
    cases["UNEXPECTED_RESPONSE"] = replace(
        request, response=module.ResponseClass.UNEXPECTED
    )
    return cases


MUTATIONS = [
    (
        "live_mode_guard",
        "    if type(account.mode) is not ExecutionMode or account.mode is not ExecutionMode.DEMO:",
        "    if False:  # mutant",
        "LIVE_MODE_FORBIDDEN",
    ),
    (
        "symbol_guard",
        "    if account.symbol != account.expected_symbol:",
        "    if False:  # mutant",
        "SYMBOL_MISMATCH",
    ),
    (
        "window_guard",
        "    if not request.window.contains(now):",
        "    if False:  # mutant",
        "OUTSIDE_WINDOW",
    ),
    (
        "approval_hash_guard",
        "    if auth.a09_hash_valid is not True:",
        "    if False:  # mutant",
        "AUTHORIZATION_HASH_INVALID",
    ),
    (
        "risk_cap_guard",
        "    if risk.requested_lots > risk.max_lots:",
        "    if False:  # mutant",
        "RISK_ESCALATION",
    ),
    (
        "stop_loss_guard",
        "    if market.stop_loss_present is not True:",
        "    if False:  # mutant",
        "STOP_LOSS_MISSING",
    ),
    (
        "freshness_guard",
        "    if type(market.data_state) is not DataState or market.data_state is not DataState.FRESH:",
        "    if False:  # mutant",
        "STALE_DATA",
    ),
    (
        "spread_guard",
        "    if market.spread_points < 0 or market.spread_points > market.max_spread_points:",
        "    if False:  # mutant",
        "SPREAD_BREACH",
    ),
    (
        "kill_switch_guard",
        "    if market.kill_switch_engaged is not False:",
        "    if False:  # mutant",
        "KILL_SWITCH_ENGAGED",
    ),
    (
        "response_guard",
        "    if type(request.response) is not ResponseClass or request.response is not ResponseClass.ACK_SUCCESS:",
        "    if False:  # mutant",
        "UNEXPECTED_RESPONSE",
    ),
]


def test_every_mutation_anchor_exists_exactly_once() -> None:
    source = MODULE_PATH.read_text(encoding="utf-8")
    for name, old, _new, _reason in MUTATIONS:
        assert source.count(old) == 1, f"{name}: anchor count {source.count(old)}"


@pytest.mark.parametrize("name,old,new,reason", MUTATIONS, ids=[m[0] for m in MUTATIONS])
def test_guard_is_load_bearing(tmp_path, name, old, new, reason) -> None:
    source = MODULE_PATH.read_text(encoding="utf-8")
    mutant_source = source.replace(old, new, 1)
    mutant = load_mutant(tmp_path, abs(hash(name)) % 10_000, mutant_source)

    # The same violation is denied by the pristine contract ...
    pristine_decision = _pristine_decision(reason)
    assert pristine_decision.allowed is False
    assert pristine_decision.reason == reason

    # ... and allowed once this guard is removed.
    case = violations(mutant)[reason]
    decision = mutant.validate_execution_request(case)
    assert decision.allowed is True, f"{name}: mutant did not neutralise {reason}"


def _pristine_decision(reason: str):
    import scripts.phase12_boundary as pristine

    case = violations(pristine)[reason]
    return pristine.validate_execution_request(case)
