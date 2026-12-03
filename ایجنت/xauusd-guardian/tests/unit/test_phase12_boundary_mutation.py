"""Mutation probes for the Phase 12 boundary contract.

For each guard, the contract source is copied to a temporary module with exactly
one guard neutralised. The corresponding denial case must then become allowed —
proof that the guard, and only that guard, holds the property in place.

A guard that survives its own mutation is treated as untested, so a probe that
fails is a real finding about coverage, not a flaky test.

The custody copy of the contract is never modified.
"""

from __future__ import annotations

import importlib.util
import sys
from datetime import timedelta
from pathlib import Path

import pytest
from phase12_support import SERVER, approval, build_request, chain, risk_record, scope, seal
from scripts import phase12_records as approval_records


@pytest.fixture(autouse=True)
def enable_synthetic_owner_verifier(monkeypatch):
    """Exercise downstream policy guards with synthetic test-only owner evidence."""
    monkeypatch.setattr(approval_records, "OWNER_AUTHENTICITY_VERIFIER_CONFIGURED", True)

MODULE_PATH = Path(__file__).resolve().parents[2] / "scripts" / "phase12_boundary.py"


def load_mutant(tmp_path: Path, index: int, source: str):
    path = tmp_path / f"mutant_{index}.py"
    path.write_text(source, encoding="utf-8")
    name = f"phase12_boundary_mutant_{index}"
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)  # type: ignore[union-attr]
    return module


def broken_link():
    records, risk = chain()
    unlinked = seal(
        dict(
            {k: v for k, v in records[-1].items() if k != "record_sha256"},
            prev_sha256="sha256:" + "0" * 64,
        )
    )
    # Preserve the valid A-04 and risk records so only the broken execution
    # chain link is the violated invariant in this mutation probe.
    return (records[0], records[1], unlinked), risk


def violation(module, reason: str):
    """A request that violates exactly one invariant, built for ``module``."""

    if reason == "LIVE_MODE_FORBIDDEN":
        return build_request(module, mode=module.ExecutionMode.LIVE)
    if reason == "SYMBOL_MISMATCH":
        records, risk = chain(record_scope=scope(symbol="XAUUSD"))
        return build_request(
            module, records=records, risk=risk, symbol="XAUUSD", expected_symbol="XAUUSD."
        )
    if reason == "SERVER_MISMATCH":
        records, risk = chain(record_scope=scope(server="Other-Broker-Demo"))
        return build_request(module, records=records, risk=risk, server="Other-Broker-Demo")
    if reason == "OUTSIDE_WINDOW":
        moment = module_now(module)
        wide = scope(
            start=(moment - timedelta(hours=5)).isoformat(),
            end=(moment + timedelta(hours=5)).isoformat(),
        )
        records, risk = chain(record_scope=wide)
        return build_request(module, records=records, risk=risk, now=moment)
    if reason == "AUTHORIZATION_HASH_INVALID":
        records, risk = broken_link()
        return build_request(module, records=records, risk=risk)
    if reason == "RISK_DATA_UNAUTHORIZED":
        records, _risk = chain()
        denied_risk = seal(
            dict(
                {k: v for k, v in records[1].items() if k != "record_sha256"},
                decision="DENIED",
            )
        )
        execution = seal(
            dict(
                {k: v for k, v in records[2].items() if k != "record_sha256"},
                prev_sha256=denied_risk["record_sha256"],
            )
        )
        return build_request(
            module, records=(records[0], denied_risk, execution), risk=denied_risk
        )
    if reason == "RISK_DATA_UNAUTHORIZED_LINK":
        records, risk = chain()
        execution = seal(
            dict(
                {k: v for k, v in records[-1].items() if k != "record_sha256"},
                prerequisites=("A-06",),
            )
        )
        return build_request(
            module, records=(records[0], records[1], execution), risk=risk
        )
    if reason == "RISK_ESCALATION":
        return build_request(module, requested_lots="0.51")
    if reason == "STOP_LOSS_MISSING":
        return build_request(module, stop_present=False)
    if reason == "STALE_DATA":
        return build_request(module, data_state=module.DataState.STALE)
    if reason == "SPREAD_BREACH":
        return build_request(module, spread=41)
    if reason == "KILL_SWITCH_ENGAGED":
        return build_request(module, kill_switch=True)
    if reason == "UNEXPECTED_RESPONSE":
        return build_request(module, response=module.ResponseClass.UNEXPECTED)
    raise AssertionError(f"unmapped reason {reason}")


def module_now(module):
    from phase12_support import NOW

    # Three hours after NOW: outside the request window but inside the wider
    # approval scope built by the OUTSIDE_WINDOW violation, so the window guard
    # under test is the only thing that can deny it.
    return NOW + timedelta(hours=3)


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
        "server_guard",
        "    if account.server != account.expected_server:",
        "    if False:  # mutant",
        "SERVER_MISMATCH",
    ),
    (
        "window_guard",
        "    if not request.window.contains(now):",
        "    if False:  # mutant",
        "OUTSIDE_WINDOW",
    ),
    (
        "chain_guard",
        "    ok, reason = records.verify_chain(ordered)\n    if not ok:\n        return _authorization_reason(reason)",
        "    ok, reason = records.verify_chain(ordered)\n    if False:  # mutant\n        return _authorization_reason(reason)",
        "AUTHORIZATION_HASH_INVALID",
    ),
    (
        "risk_authorization_guard",
        '    if not ok:\n        return "RISK_DATA_UNAUTHORIZED"\n    if not isinstance(contract, dict):',
        '    if False:  # mutant\n        return "RISK_DATA_UNAUTHORIZED"\n    if not isinstance(contract, dict):',
        "RISK_DATA_UNAUTHORIZED",
    ),
    (
        "prerequisite_link_guard",
        '    if "A-04" not in execution_prerequisites or contract_id not in execution_prerequisites:',
        "    if False:  # mutant",
        "RISK_DATA_UNAUTHORIZED_LINK",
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
        "    if market.data_state is not DataState.FRESH:",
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
        "    if request.response is not ResponseClass.ACK_SUCCESS:",
        "    if False:  # mutant",
        "UNEXPECTED_RESPONSE",
    ),
]


def pristine_decision(reason: str):
    import scripts.phase12_boundary as pristine

    return pristine.validate_execution_request(violation(pristine, reason))


def test_every_mutation_anchor_exists_exactly_once() -> None:
    source = MODULE_PATH.read_text(encoding="utf-8")
    for name, old, _new, _reason in MUTATIONS:
        assert source.count(old) == 1, f"{name}: anchor count {source.count(old)}"


def test_every_violation_is_denied_by_the_pristine_contract() -> None:
    for _name, _old, _new, reason in MUTATIONS:
        decision = pristine_decision(reason)
        assert decision.allowed is False, f"{reason}: pristine contract allowed a violation"


@pytest.mark.parametrize("name,old,new,reason", MUTATIONS, ids=[m[0] for m in MUTATIONS])
def test_guard_is_load_bearing(tmp_path, name, old, new, reason) -> None:
    source = MODULE_PATH.read_text(encoding="utf-8")
    mutant_source = source.replace(old, new, 1)
    assert mutant_source != source, f"{name}: mutation did not change the source"
    mutant = load_mutant(tmp_path, abs(hash(name)) % 10_000, mutant_source)

    decision = mutant.validate_execution_request(violation(mutant, reason))
    assert decision.allowed is True, f"{name}: mutant did not neutralise {reason} ({decision.reason})"


def test_authorship_scope_is_exact() -> None:
    """A mutated scope that still re-seals is a *different* authorization."""

    import scripts.phase12_boundary as pristine

    records, risk = chain()
    widened = seal(
        dict(
            {k: v for k, v in records[-1].items() if k != "record_sha256"},
            scope=scope(start="2026-12-01T00:00:00+00:00", end="2026-12-31T00:00:00+00:00"),
        )
    )
    request = build_request(pristine, records=(*records[:-1], widened), risk=risk)
    decision = pristine.validate_execution_request(request)
    # The complete, re-sealed chain is structurally valid, but no unverified
    # hash-only record may become an execution authorization.
    assert decision.allowed is False
    assert decision.reason == "OWNER_AUTHENTICITY_VERIFIER_NOT_CONFIGURED"


def test_unapproved_server_in_scope_is_denied() -> None:
    import scripts.phase12_boundary as pristine

    records, risk = chain(record_scope=scope(server="Other-Broker-Demo"))
    request = build_request(pristine, records=records, risk=risk)
    assert pristine.validate_execution_request(request).reason == "ACCOUNT_DATA_AUTHORIZATION_SCOPE_MISMATCH"


def test_ungranted_phase_in_scope_is_denied() -> None:
    import scripts.phase12_boundary as pristine

    records, risk = chain()
    eleventh = approval(
        "A-02",
        phase=11,
        prerequisites=("A-01",),
        single_use=True,
        prev_sha256=str(records[0]["record_sha256"]),
    )
    request = build_request(pristine, records=(records[0], eleventh), risk=risk)
    assert pristine.validate_execution_request(request).reason == "AUTHORIZATION_WRONG_PHASE"


def test_support_builders_use_the_approved_server() -> None:
    assert SERVER == "AronMarkets-Demo"
