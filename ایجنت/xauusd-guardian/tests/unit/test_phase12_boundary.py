"""Positive/negative tests for the Phase 12 execution-boundary contract.

Every case describes a request; nothing is executed, imported from a broker, or
read from an account. The suite pins each denial reason so a removed guard is a
failing test rather than a silent behaviour change.

The authorization cases are the ones that matter most: the boundary must deny
unless the *records themselves* verify, link, match the phase and scope, sit
inside their own expiry and window, name their prerequisites, and have not been
consumed. Caller-supplied booleans no longer exist, so a test cannot \"assert\"
authorization into existence.
"""

from __future__ import annotations

import ast
import json
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path

import pytest
from phase12_support import (
    EXPIRES,
    NOW,
    SERVER,
    SYMBOL,
    WINDOW_END,
    WINDOW_START,
    approval,
    build_request,
    chain,
    digest,
    risk_record,
    scope,
    seal,
)

from scripts.phase12_boundary import (
    BoundaryDecision,
    ExecutionRequest,
    validate_execution_request,
)

ROOT = Path(__file__).resolve().parents[2]
MODULE = ROOT / "scripts" / "phase12_boundary.py"


def deny_reason(request: object) -> str:
    decision: BoundaryDecision = validate_execution_request(request)
    assert decision.allowed is False, "expected the contract to deny"
    assert decision.exit_code == 2
    return decision.reason


def test_hash_chain_without_owner_authenticator_is_not_admissible() -> None:
    decision = validate_execution_request(build_request(__import__("scripts.phase12_boundary", fromlist=["x"])))
    assert decision.allowed is False
    assert decision.reason == "OWNER_AUTHENTICITY_VERIFIER_NOT_CONFIGURED"
    assert decision.exit_code == 2


# --- mode, symbol, server -------------------------------------------------


def test_live_contest_and_simulated_modes_are_forbidden() -> None:
    import scripts.phase12_boundary as boundary

    for mode in (boundary.ExecutionMode.LIVE, boundary.ExecutionMode.CONTEST, boundary.ExecutionMode.SIMULATED):
        request = build_request(boundary, mode=mode)
        assert deny_reason(request) == "LIVE_MODE_FORBIDDEN"


def test_mode_given_as_plain_string_is_forbidden() -> None:
    import scripts.phase12_boundary as boundary

    assert deny_reason(build_request(boundary, mode="DEMO")) == "LIVE_MODE_FORBIDDEN"


def test_symbol_mismatch_is_forbidden() -> None:
    import scripts.phase12_boundary as boundary

    assert deny_reason(build_request(boundary, symbol="XAUUSD")) == "SYMBOL_MISMATCH"


def test_server_mismatch_is_forbidden() -> None:
    import scripts.phase12_boundary as boundary

    assert deny_reason(build_request(boundary, server="Other-Broker-Demo")) == "SERVER_MISMATCH"


# --- window ---------------------------------------------------------------


def test_execution_outside_the_window_is_forbidden() -> None:
    import scripts.phase12_boundary as boundary

    request = build_request(boundary, now=NOW + timedelta(hours=2))
    assert deny_reason(request) == "OUTSIDE_WINDOW"


# --- authorization: chain integrity --------------------------------------


def test_empty_chain_is_forbidden() -> None:
    import scripts.phase12_boundary as boundary

    request = build_request(boundary, records=(), risk=None)
    assert deny_reason(request) == "AUTHORIZATION_MISSING"


def test_tampered_record_digest_is_forbidden() -> None:
    import scripts.phase12_boundary as boundary

    records, risk = chain()
    tampered = dict(records[-1])
    tampered["scope"] = scope(symbol="XAUUSD")
    request = build_request(boundary, records=records[:-1] + (tampered,), risk=risk)
    assert deny_reason(request) == "AUTHORIZATION_HASH_INVALID"


def test_broken_chain_link_is_forbidden() -> None:
    import scripts.phase12_boundary as boundary

    records, risk = chain()
    unlinked = seal(dict({k: v for k, v in records[-1].items() if k != "record_sha256"},
                         prev_sha256="sha256:" + "0" * 64))
    request = build_request(boundary, records=(records[0], unlinked), risk=risk)
    assert deny_reason(request) == "AUTHORIZATION_HASH_INVALID"


def test_record_without_digest_is_forbidden() -> None:
    import scripts.phase12_boundary as boundary

    records, risk = chain()
    stripped = {k: v for k, v in records[-1].items() if k != "record_sha256"}
    request = build_request(boundary, records=records[:-1] + (stripped,), risk=risk)
    assert deny_reason(request) == "AUTHORIZATION_MISSING"


def test_duplicate_record_id_is_forbidden() -> None:
    import scripts.phase12_boundary as boundary

    records, risk = chain()
    duplicate = seal(dict({k: v for k, v in records[-1].items() if k != "record_sha256"}))
    request = build_request(boundary, records=(records[0], records[-1], duplicate), risk=risk)
    assert deny_reason(request) == "AUTHORIZATION_HASH_INVALID"


def test_chain_order_is_normalised_not_trusted() -> None:
    """Records are sorted by id, so a shuffled tuple is neither trusted nor fatal.

    The point is that ordering never *adds* authority: the same records in any
    order yield the same decision, and the last record is chosen by id.
    """

    import scripts.phase12_boundary as boundary

    records, risk = chain()
    forward = validate_execution_request(build_request(boundary, records=records, risk=risk))
    backward = validate_execution_request(
        build_request(boundary, records=tuple(reversed(records)), risk=risk)
    )
    assert forward == backward


def test_list_chain_is_forbidden() -> None:
    import scripts.phase12_boundary as boundary

    records, risk = chain()
    request = build_request(boundary, records=list(records), risk=risk)  # type: ignore[arg-type]
    assert deny_reason(request) == "AUTHORIZATION_MISSING"


# --- authorization: record semantics -------------------------------------


def test_wrong_phase_is_forbidden() -> None:
    import scripts.phase12_boundary as boundary

    records, risk = chain()
    wrong = seal(dict({k: v for k, v in records[-1].items() if k != "record_sha256"}, phase=11))
    request = build_request(boundary, records=records[:-1] + (wrong,), risk=risk)
    assert deny_reason(request) == "AUTHORIZATION_WRONG_PHASE"


def test_denied_decision_is_forbidden() -> None:
    import scripts.phase12_boundary as boundary

    records, risk = chain()
    denied = seal(dict({k: v for k, v in records[-1].items() if k != "record_sha256"}, decision="DENIED"))
    request = build_request(boundary, records=records[:-1] + (denied,), risk=risk)
    assert deny_reason(request) == "AUTHORIZATION_MISSING"


def test_risk_record_used_as_execution_authorization_is_forbidden() -> None:
    import scripts.phase12_boundary as boundary

    lone_risk = risk_record("A-01")
    request = build_request(boundary, records=(lone_risk,), risk=lone_risk)
    assert deny_reason(request) == "ACCOUNT_DATA_AUTHORIZATION_MISSING"


def test_authorization_scope_symbol_mismatch_is_forbidden() -> None:
    import scripts.phase12_boundary as boundary

    records, risk = chain(record_scope=scope(symbol="GOLD"))
    request = build_request(boundary, records=records, risk=risk)
    assert deny_reason(request) == "ACCOUNT_DATA_AUTHORIZATION_SCOPE_MISMATCH"


def test_authorization_scope_live_mode_is_forbidden() -> None:
    import scripts.phase12_boundary as boundary

    records, risk = chain(record_scope=scope(mode="LIVE"))
    request = build_request(boundary, records=records, risk=risk)
    assert deny_reason(request) == "ACCOUNT_DATA_AUTHORIZATION_SCOPE_MISMATCH"


def test_authorization_window_mismatch_is_forbidden() -> None:
    import scripts.phase12_boundary as boundary

    narrow = scope(start=(NOW - timedelta(minutes=30)).isoformat(), end=(NOW + timedelta(minutes=30)).isoformat())
    records, risk = chain(record_scope=narrow)
    request = build_request(boundary, records=records, risk=risk)
    assert deny_reason(request) == "ACCOUNT_DATA_AUTHORIZATION_WINDOW_MISMATCH"


def test_expired_authorization_is_forbidden() -> None:
    import scripts.phase12_boundary as boundary

    records, risk = chain(expires_utc="2026-12-02T00:00:00+00:00")
    request = build_request(boundary, records=records, risk=risk)
    assert deny_reason(request) == "AUTHORIZATION_EXPIRED"


def test_expiry_without_offset_is_forbidden() -> None:
    import scripts.phase12_boundary as boundary

    records, risk = chain(expires_utc="2026-12-10T00:00:00")
    request = build_request(boundary, records=records, risk=risk)
    assert deny_reason(request) == "AUTHORIZATION_MISSING"


def test_unmet_prerequisite_is_forbidden() -> None:
    import scripts.phase12_boundary as boundary

    orphan = approval("A-02", prerequisites=("A-04",))
    request = build_request(boundary, records=(orphan,), risk=None)
    assert deny_reason(request) == "ACCOUNT_DATA_AUTHORIZATION_MISSING"


def test_replayed_single_use_authorization_is_forbidden() -> None:
    import scripts.phase12_boundary as boundary

    records, risk = chain()
    consumed = frozenset({str(records[-1]["record_sha256"])})
    request = build_request(boundary, records=records, risk=risk, consumed=consumed)
    assert deny_reason(request) == "AUTHORIZATION_REPLAYED"


def test_consumed_non_single_use_authorization_still_requires_owner_authentication() -> None:
    import scripts.phase12_boundary as boundary

    records, risk = chain(single_use=False)
    consumed = frozenset({str(records[-1]["record_sha256"])})
    decision = validate_execution_request(
        build_request(boundary, records=records, risk=risk, consumed=consumed)
    )
    assert decision.allowed is False
    assert decision.reason == "OWNER_AUTHENTICITY_VERIFIER_NOT_CONFIGURED"


# --- risk data authorization ---------------------------------------------


def test_missing_risk_contract_is_forbidden() -> None:
    import scripts.phase12_boundary as boundary

    records, _risk = chain()
    request = build_request(boundary, records=records, risk=None)
    # A-04 is present and valid; the denial comes from the absent risk contract itself.
    decision = validate_execution_request(request)
    assert decision.allowed is False
    assert decision.reason in {"RISK_DATA_UNAUTHORIZED", "AUTHORIZATION_PREREQUISITE_UNMET"}


def test_risk_contract_not_named_in_prerequisites_is_forbidden() -> None:
    import scripts.phase12_boundary as boundary

    records, _risk = chain()
    loose = risk_record(
        "A-06", prev_sha256=str(records[0]["record_sha256"]),
        prerequisites=(), single_use=False, policy_id="different-policy",
    )
    request = build_request(boundary, records=records, risk=loose)
    assert deny_reason(request) == "RISK_DATA_UNAUTHORIZED"


def test_risk_contract_with_denied_decision_is_forbidden() -> None:
    import scripts.phase12_boundary as boundary

    records, _risk = chain()
    called_off = risk_record(
        "A-06", decision="DENIED",
        prev_sha256=str(records[0]["record_sha256"]),
        prerequisites=("A-04",), single_use=False,
    )
    request = build_request(boundary, records=records, risk=called_off)
    assert deny_reason(request) == "RISK_DATA_UNAUTHORIZED"


# --- risk caps ------------------------------------------------------------


def test_per_trade_lot_escalation_is_forbidden() -> None:
    import scripts.phase12_boundary as boundary

    assert deny_reason(build_request(boundary, requested_lots="0.51")) == "RISK_ESCALATION"


def test_risk_fraction_escalation_is_forbidden() -> None:
    import scripts.phase12_boundary as boundary

    assert deny_reason(build_request(boundary, risk_fraction="0.0026")) == "RISK_ESCALATION"


def test_aggregate_exposure_escalation_is_forbidden() -> None:
    import scripts.phase12_boundary as boundary

    assert deny_reason(build_request(boundary, aggregate="1.01")) == "RISK_ESCALATION"


# --- protective stop ------------------------------------------------------


def test_missing_stop_loss_is_forbidden() -> None:
    import scripts.phase12_boundary as boundary

    assert deny_reason(build_request(boundary, stop_present=False)) == "STOP_LOSS_MISSING"


def test_zero_stop_distance_is_forbidden() -> None:
    import scripts.phase12_boundary as boundary

    assert deny_reason(build_request(boundary, stop_points=Decimal("0"))) == "STOP_LOSS_MISSING"


def test_negative_stop_distance_is_forbidden() -> None:
    import scripts.phase12_boundary as boundary

    assert deny_reason(build_request(boundary, stop_points=Decimal("-5"))) == "STOP_LOSS_MISSING"


def test_stop_loss_on_wrong_side_is_forbidden() -> None:
    import scripts.phase12_boundary as boundary

    assert deny_reason(build_request(boundary, stop_side_valid=False)) == "STOP_LOSS_INVALID_SIDE"


# --- market state ---------------------------------------------------------


def test_stale_or_unknown_data_is_forbidden() -> None:
    import scripts.phase12_boundary as boundary

    for state in (boundary.DataState.STALE, boundary.DataState.UNKNOWN):
        assert deny_reason(build_request(boundary, data_state=state)) == "STALE_DATA"


def test_spread_breach_is_forbidden() -> None:
    import scripts.phase12_boundary as boundary

    assert deny_reason(build_request(boundary, spread=41)) == "SPREAD_BREACH"


def test_negative_spread_is_forbidden() -> None:
    import scripts.phase12_boundary as boundary

    assert deny_reason(build_request(boundary, spread=-1)) == "SPREAD_BREACH"


def test_non_integer_spread_is_forbidden() -> None:
    import scripts.phase12_boundary as boundary

    assert deny_reason(build_request(boundary, spread=20.5)) == "SPREAD_BREACH"  # type: ignore[arg-type]


def test_boolean_spread_is_forbidden() -> None:
    import scripts.phase12_boundary as boundary

    assert deny_reason(build_request(boundary, spread=True)) == "SPREAD_BREACH"  # type: ignore[arg-type]


def test_engaged_kill_switch_is_forbidden() -> None:
    import scripts.phase12_boundary as boundary

    assert deny_reason(build_request(boundary, kill_switch=True)) == "KILL_SWITCH_ENGAGED"


def test_kill_switch_given_as_truthy_string_is_forbidden() -> None:
    import scripts.phase12_boundary as boundary

    assert deny_reason(build_request(boundary, kill_switch="no")) == "KILL_SWITCH_ENGAGED"  # type: ignore[arg-type]


# --- response -------------------------------------------------------------


def test_unexpected_execution_responses_are_forbidden() -> None:
    import scripts.phase12_boundary as boundary

    for response in (
        boundary.ResponseClass.ACK_FAILURE,
        boundary.ResponseClass.UNEXPECTED,
        boundary.ResponseClass.NONE,
    ):
        assert deny_reason(build_request(boundary, response=response)) == "UNEXPECTED_RESPONSE"


# --- malformed input must deny, never raise -------------------------------


@pytest.mark.parametrize(
    "mutator",
    [
        lambda request: object(),
        lambda request: None,
        lambda request: {"now_utc": NOW},
        lambda request: replace(request, now_utc="2026-12-03T12:00:00+00:00"),
        lambda request: replace(request, now_utc=datetime(2026, 12, 3, 12, 0)),
        lambda request: replace(request, window="not-a-window"),
        lambda request: replace(request, account=None),
        lambda request: replace(request, market=None),
        lambda request: replace(request, risk=None),
        lambda request: replace(request, authorization=None),
        lambda request: replace(request, market=replace(request.market, stop_loss_points=float("inf"))),
        lambda request: replace(request, market=replace(request.market, stop_loss_points=Decimal("NaN"))),
        lambda request: replace(request, market=replace(request.market, stop_loss_points=Decimal("Infinity"))),
        lambda request: replace(request, market=replace(request.market, stop_loss_points="300")),
        lambda request: replace(request, market=replace(request.market, stop_loss_points=None)),
        lambda request: replace(request, market=replace(request.market, data_state="FRESH")),
        lambda request: replace(request, market=replace(request.market, stop_loss_present=1)),
        lambda request: replace(request, market=replace(request.market, stop_loss_side_valid="yes")),
        lambda request: replace(request, response="ACK_SUCCESS"),
        lambda request: replace(request, authorization=replace(request.authorization, chain=[], risk_contract=None)),
        lambda request: replace(request, authorization=replace(request.authorization, chain=(1, 2), risk_contract=None)),
        lambda request: replace(
            request,
            authorization=replace(request.authorization, consumed_digests=frozenset({"x"}), chain=(None,)),
        ),
    ],
    ids=[
        "object",
        "none",
        "mapping",
        "now-string",
        "now-naive",
        "window-string",
        "account-none",
        "market-none",
        "risk-none",
        "authorization-none",
        "stop-inf-float",
        "stop-nan",
        "stop-infinity",
        "stop-string",
        "stop-none",
        "data-state-string",
        "stop-present-int",
        "stop-side-string",
        "response-string",
        "chain-list-empty",
        "chain-non-mapping",
        "chain-none-entry",
    ],
)
def test_malformed_input_denies_without_raising(mutator) -> None:
    request = build_request(__import__("scripts.phase12_boundary", fromlist=["x"]))
    decision = validate_execution_request(mutator(request))
    assert isinstance(decision, BoundaryDecision)
    assert decision.allowed is False
    assert decision.reason.isupper(), decision.reason
    assert decision.exit_code == 2


# --- the real repository records are not usable as authorization ----------


def test_real_a09_record_is_not_usable_as_execution_authorization() -> None:
    """A-09 verifies as a record but carries no machine-checkable authorization.

    It was written before the schema existed (free-text ``expires``, prose
    ``phase``, no ``record_type``/``prerequisites``/``single_use``). Denying it is
    the honest outcome: its hash proves the record was not altered, never that
    execution is authorized.
    """

    import scripts.phase12_boundary as boundary
    from scripts.phase12_gate import load_chain

    ordered, ok, _reason = load_chain(ROOT / "approvals")
    assert ok is True, "the repository approval chain must verify at integrity level"
    request = build_request(boundary, records=tuple(ordered), risk=None)
    decision = validate_execution_request(request)
    assert decision.allowed is False
    assert decision.reason == "ACCOUNT_DATA_AUTHORIZATION_MISSING"


def test_real_a09_digest_still_verifies() -> None:
    from scripts.phase12_records import verify_integrity

    record = json.loads((ROOT / "approvals" / "A-09.json").read_text(encoding="utf-8"))
    assert verify_integrity(record) == (True, "VALID")


# --- module purity --------------------------------------------------------


def test_contract_module_has_no_broker_network_or_filesystem_surface() -> None:
    source = MODULE.read_text(encoding="utf-8")
    tree = ast.parse(source, filename=str(MODULE))
    imported: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imported.add(node.module.split(".")[0])
    forbidden = {
        "MetaTrader5",
        "socket",
        "http",
        "urllib",
        "requests",
        "sqlite3",
        "subprocess",
        "os",
        "pathlib",
        "shutil",
    }
    assert imported.isdisjoint(forbidden), f"forbidden imports: {sorted(imported & forbidden)}"
    for marker in ("order_send", "order_check", "order_calc", "account_info", "positions_get", "open("):
        assert marker not in source


def test_records_module_has_no_io_surface() -> None:
    source = (ROOT / "scripts" / "phase12_records.py").read_text(encoding="utf-8")
    tree = ast.parse(source)
    imported: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imported.add(node.module.split(".")[0])
    assert imported <= {"__future__", "hashlib", "json", "re", "datetime", "typing"}
    for marker in ("open(", "Path(", "order_send", "MetaTrader5"):
        assert marker not in source


def test_contract_module_is_declared_versioned() -> None:
    source = MODULE.read_text(encoding="utf-8")
    assert 'CONTRACT_VERSION = "phase12.execution_boundary.v2"' in source


def test_authorization_evidence_carries_no_boolean_verdicts() -> None:
    """Structural proof that the boolean evidence surface is gone."""

    import scripts.phase12_boundary as boundary
    import dataclasses

    fields = {field.name: field.type for field in dataclasses.fields(boundary.AuthorizationEvidence)}
    assert set(fields) == {"chain", "risk_contract", "consumed_digests"}


def test_admissible_chain_and_scope_are_the_only_path() -> None:
    """Two independent re-seals of the same scope are separate authorizations."""

    import scripts.phase12_boundary as boundary

    records, risk = chain()
    first = validate_execution_request(build_request(boundary, records=records, risk=risk))
    assert first.reason == "OWNER_AUTHENTICITY_VERIFIER_NOT_CONFIGURED"
    widened = scope(start=(WINDOW_START - timedelta(hours=1)).isoformat(), end=WINDOW_END.isoformat())
    other, other_risk = chain(record_scope=widened)
    request = build_request(boundary, records=other, risk=other_risk)
    second = validate_execution_request(request)
    assert second.reason == "OWNER_AUTHENTICITY_VERIFIER_NOT_CONFIGURED"
    assert digest(other[-1]) == other[-1]["record_sha256"]
    assert other[-1]["record_sha256"] != records[-1]["record_sha256"]


def test_execution_request_is_frozen() -> None:
    import scripts.phase12_boundary as boundary

    request: ExecutionRequest = build_request(boundary)
    with pytest.raises(Exception):
        request.now_utc = NOW  # type: ignore[misc]
