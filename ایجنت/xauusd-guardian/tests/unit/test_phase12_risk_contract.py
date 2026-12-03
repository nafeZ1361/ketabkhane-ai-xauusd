from dataclasses import replace
from datetime import datetime, timezone
from decimal import Decimal as D
import hashlib
import pytest

from phase12_support import approval, account_data_scope
from scripts.phase12_account_snapshot_contract import (
    AccountSnapshot, ClosedDeal, OpenPosition, PendingOrder, SYNTHETIC_SOURCE,
    validate_account_snapshot,
)
from scripts import phase12_records


@pytest.fixture(autouse=True)
def enable_synthetic_owner_verifier(monkeypatch):
    """Use synthetic approval fixtures only; production stays fail-closed."""
    monkeypatch.setattr(phase12_records, "OWNER_AUTHENTICITY_VERIFIER_CONFIGURED", True)


from scripts.phase12_risk_contract import (
    RiskPolicy, SymbolEvidence, TradeRiskInput, evaluate_risk as _evaluate_risk,
)


def _account_data_record():
    return approval(
        "A-04",
        record_type="ACCOUNT_DATA_AUTHORIZATION",
        decision="GRANTED",
        prev_sha256="GENESIS",
        prerequisites=(),
        single_use=False,
        granted_utc="2026-12-03T09:00:00Z",
        expires_utc="2026-12-03T14:30:00Z",
        record_scope=account_data_scope(
            start="2026-12-03T09:00:00Z",
            end="2026-12-03T14:30:00Z",
        ),
    )


def _snapshot_result(policy, request, account_record):
    position_count = int(request.open_positions) if isinstance(request.open_positions, int) else 0
    pending_count = int(request.pending_orders) if isinstance(request.pending_orders, int) else 0
    total_count = position_count + pending_count
    risk_each = request.aggregate_reserved_risk / D(total_count) if total_count else D("0")
    positions = tuple(
        OpenPosition(f"p-{i}", policy.symbol, "BUY", D("0.01"), D("0"), risk_each)
        for i in range(position_count)
    )
    pending = tuple(
        PendingOrder(f"o-{i}", policy.symbol, "SELL", D("0.01"), risk_each)
        for i in range(pending_count)
    )
    equity = request.equity_snapshot
    day_start = equity - request.current_daily_pnl
    closed_deals = (
        (ClosedDeal(
            "window-loss-1", "2026-12-03T10:00:15Z",
            -request.current_window_loss, D("0"), D("0"), D("0"),
        ),)
        if request.current_window_loss > 0 else ()
    )
    snapshot = AccountSnapshot(
        account_id="demo-123", server=policy.server, mode="DEMO",
        currency=policy.account_currency, balance=equity, equity=equity,
        day_start_equity=day_start, day_peak_adjusted_equity=max(day_start, equity),
        non_trading_equity_adjustment=D("0"),
        day_start_non_trading_equity_adjustment=D("0"),
        captured_at_utc=request.equity_captured_at_utc,
        history_start_utc="2026-12-03T00:00:00Z",
        history_end_utc=request.equity_captured_at_utc,
        history_complete=True, source=SYNTHETIC_SOURCE,
        authorization_record_sha256=account_record["record_sha256"],
        open_positions=positions, pending_orders=pending,
        closed_deals=closed_deals, cash_flows=(),
    )
    return validate_account_snapshot(
        snapshot,
        now_utc=request.now_utc,
        day_start_utc="2026-12-03T00:00:00Z",
        max_age_seconds=policy.metadata_max_age_seconds,
        expected_account_id="demo-123",
        expected_server=policy.server,
        expected_symbol=policy.symbol,
        expected_currency=policy.account_currency,
        expected_authorization_record_sha256=account_record["record_sha256"],
    )


def evaluate_risk(policy, evidence, request, acceptance_record, approval_chain=None):
    if approval_chain is None:
        account_record = _account_data_record()
        approval_chain = (account_record,) if acceptance_record is None else (account_record, acceptance_record)
    else:
        account_record = next(
            (item for item in approval_chain
             if isinstance(item, dict) and item.get("approval_id") == "A-04"),
            _account_data_record(),
        )
    snapshot_result = _snapshot_result(policy, request, account_record)
    return _evaluate_risk(
        policy, evidence, request, acceptance_record,
        account_snapshot_result=snapshot_result,
        approval_chain=approval_chain,
    )


def fixtures():
    account_record = _account_data_record()
    policy = RiskPolicy(
        policy_id="owner-policy-p12-v1", phase=12, symbol="XAUUSD.",
        server="AronMarkets-Demo", account_currency="USD",
        max_lots=D("0.01"), max_stop_points=D("300"), max_gap_points=D("50"),
        max_slippage_points=D("20"), max_spread_points=D("30"),
        max_risk_fraction=D("0.01"), max_trade_loss=D("100"), max_window_loss=D("200"),
        max_daily_loss=D("50"), max_costs_per_trade=D("5"), max_open_positions=2,
        metadata_max_age_seconds=300,
        post_loss_risk_multiplier=D("0.5"),
        post_loss_min_signal_confidence=D("0.8"),
    )
    evidence = SymbolEvidence(
        symbol="XAUUSD.", server="AronMarkets-Demo", account_currency="USD",
        tick_size=D("0.01"), tick_value_per_lot=D("1"),
        point_size=D("0.01"), volume_min=D("0.01"), volume_max=D("10"),
        volume_step=D("0.01"), captured_at_utc="2026-12-03T10:00:00Z",
        source="BROKER_SYMBOL_SNAPSHOT", evidence_sha256="a" * 64,
        verification_status="VERIFIED", verifier_ref="evidence/symbol-snapshot.json",
    )
    request = TradeRiskInput(
        requested_lots=D("0.01"), stop_points=D("100"), spread_points=D("10"),
        gap_reserve_points=D("10"), slippage_reserve_points=D("10"),
        commission_and_swap_reserve=D("1"), cost_currency="USD",
        equity_snapshot=D("10000"), equity_currency="USD",
        equity_captured_at_utc="2026-12-03T10:00:30Z", equity_source="A04_AUTHORIZED_SINGLE_READ",
        account_data_authorization_sha256=account_record["record_sha256"],
        current_window_loss=D("0"), window_loss_currency="USD",
        aggregate_reserved_risk=D("0"), reserved_risk_currency="USD",
        current_daily_pnl=D("0"), daily_pnl_currency="USD",
        open_positions=0, pending_orders=0, signal_confidence=D("0.85"),
        now_utc="2026-12-03T10:01:00Z",
    )
    acceptance = {
        "approval_id": "A-10", "record_type": "RISK_AUTHORIZATION",
        "phase": 12, "decision": "ACCEPTED", "scope": {
            "symbol": policy.symbol, "server": policy.server, "mode": "DEMO",
            "window_start_utc": "2026-12-03T10:00:00Z",
            "window_end_utc": "2026-12-03T14:30:00Z",
        },
        "granted_utc": "2026-12-03T09:00:00Z",
        "expires_utc": "2026-12-03T14:30:00Z",
        "prerequisites": ["A-04"], "single_use": True,
        "policy_id": policy.policy_id, "policy_sha256": policy.canonical_sha256(),
        "prev_sha256": account_record["record_sha256"],
    }
    acceptance["record_sha256"] = phase12_records.record_digest(acceptance)
    return policy, evidence, request, acceptance


def evaluate(policy=None, evidence=None, request=None, acceptance=None):
    p, e, r, a = fixtures()
    return evaluate_risk(policy or p, evidence or e, request or r, a if acceptance is None else acceptance)


def test_valid_policy_only_returns_review_not_execution():
    result = evaluate()
    assert result.status == "REVIEW_ONLY"
    assert result.reason == "RISK_LIMITS_WITHIN_POLICY"
    assert result.planned_loss == D("2.30")


def test_missing_acceptance_denied():
    p, e, r, _ = fixtures()
    assert evaluate_risk(p, e, r, None).status == "DENY"


def test_tampered_policy_digest_denied():
    p, e, r, a = fixtures()
    a["policy_sha256"] = "0" * 64
    a["record_sha256"] = phase12_records.record_digest(a)
    assert evaluate_risk(p, e, r, a).reason == "RISK_POLICY_DIGEST_MISMATCH"


def test_tampered_acceptance_digest_denied():
    p, e, r, a = fixtures()
    a["record_sha256"] = "sha256:" + "0" * 64
    assert evaluate_risk(p, e, r, a).reason == "APPROVAL_CHAIN_INVALID"


def test_wrong_decision_denied():
    p, e, r, a = fixtures()
    a["decision"] = "GRANTED"
    a["record_sha256"] = phase12_records.record_digest(a)
    assert evaluate_risk(p, e, r, a).reason == "RISK_POLICY_NOT_ACCEPTED"


def test_wrong_symbol_denied():
    p, e, r, _ = fixtures()
    assert evaluate(evidence=replace(e, symbol="XAUUSD")).reason == "SYMBOL_EVIDENCE_SCOPE_MISMATCH"


def test_wrong_server_denied():
    p, e, r, _ = fixtures()
    assert evaluate(evidence=replace(e, server="Other-Demo")).reason == "SYMBOL_EVIDENCE_SCOPE_MISMATCH"


def test_currency_mismatch_denied():
    p, e, r, _ = fixtures()
    assert evaluate(evidence=replace(e, account_currency="EUR")).reason == "SYMBOL_EVIDENCE_SCOPE_MISMATCH"


def test_unverified_metadata_denied():
    p, e, r, _ = fixtures()
    assert evaluate(evidence=replace(e, verification_status="UNVERIFIED")).reason == "SYMBOL_EVIDENCE_UNVERIFIED"


def test_stale_metadata_denied():
    p, e, r, _ = fixtures()
    assert evaluate(evidence=replace(e, captured_at_utc="2026-12-03T09:00:00Z")).reason == "SYMBOL_EVIDENCE_STALE"


def test_future_metadata_denied():
    p, e, r, _ = fixtures()
    assert evaluate(evidence=replace(e, captured_at_utc="2026-12-03T11:00:00Z")).reason == "SYMBOL_EVIDENCE_TIME_INVALID"


def test_zero_tick_value_denied():
    p, e, r, _ = fixtures()
    assert evaluate(evidence=replace(e, tick_value_per_lot=D("0"))).reason == "SYMBOL_ECONOMICS_INVALID"


def test_volume_step_mismatch_denied():
    p, e, r, _ = fixtures()
    p = replace(p, max_lots=D("0.02"))
    a = fixtures()[3]
    a["policy_sha256"] = p.canonical_sha256()
    a["record_sha256"] = phase12_records.record_digest(a)
    assert evaluate_risk(p, e, replace(r, requested_lots=D("0.015")), a).reason == "BROKER_VOLUME_STEP_MISMATCH"


def test_max_lots_enforced():
    p, e, r, _ = fixtures()
    assert evaluate(request=replace(r, requested_lots=D("0.02"))).reason == "MAX_LOTS_EXCEEDED"


def test_stop_distance_cap_enforced():
    p, e, r, _ = fixtures()
    assert evaluate(request=replace(r, stop_points=D("301"))).reason == "STOP_DISTANCE_INVALID_OR_OVER_CAP"


def test_gap_reserve_cap_enforced():
    p, e, r, _ = fixtures()
    assert evaluate(request=replace(r, gap_reserve_points=D("51"))).reason == "GAP_RESERVE_INVALID_OR_OVER_CAP"


def test_slippage_reserve_cap_enforced():
    p, e, r, _ = fixtures()
    assert evaluate(request=replace(r, slippage_reserve_points=D("21"))).reason == "SLIPPAGE_RESERVE_INVALID_OR_OVER_CAP"


def test_trade_loss_cap_enforced():
    p, e, r, a = fixtures()
    tight = replace(p, max_trade_loss=D("1"))
    a["policy_sha256"] = tight.canonical_sha256()
    a["record_sha256"] = phase12_records.record_digest(a)
    assert evaluate_risk(tight, e, r, a).reason == "TRADE_LOSS_CAP_EXCEEDED"


def test_window_loss_cap_enforced():
    p, e, r, _ = fixtures()
    assert evaluate(request=replace(r, current_window_loss=D("199"))).reason == "WINDOW_LOSS_CAP_EXCEEDED"


def test_cost_cap_enforced():
    p, e, r, _ = fixtures()
    assert evaluate(request=replace(r, commission_and_swap_reserve=D("6"))).reason == "COST_RESERVE_OVER_CAP"


def test_concurrency_cap_enforced():
    p, e, r, _ = fixtures()
    assert evaluate(request=replace(r, open_positions=2)).reason == "CONCURRENCY_LIMIT_REACHED"


def test_boolean_is_not_accepted_as_position_count():
    p, e, r, _ = fixtures()
    assert evaluate(request=replace(r, open_positions=True)).reason == "OPEN_POSITION_COUNT_INVALID"


def test_float_is_not_accepted_for_decimal_fields():
    p, e, r, _ = fixtures()
    assert evaluate(request=replace(r, requested_lots=0.01)).reason == "REQUESTED_LOTS_INVALID"


def test_nan_denied():
    p, e, r, _ = fixtures()
    assert evaluate(request=replace(r, stop_points=D("NaN"))).reason == "STOP_DISTANCE_INVALID_OR_OVER_CAP"


def test_never_returns_execution_admission():
    assert evaluate().status != "PASS"
    assert evaluate().status != "ALLOW"

def test_expired_risk_acceptance_denied():
    p, e, r, a = fixtures()
    a["expires_utc"] = "2026-12-03T10:00:30Z"
    a["record_sha256"] = phase12_records.record_digest(a)
    assert evaluate_risk(p, e, r, a).reason == "RISK_POLICY_NOT_CURRENT"


def test_outside_accepted_window_denied():
    p, e, r, a = fixtures()
    a["scope"]["window_end_utc"] = "2026-12-03T10:00:30Z"
    a["record_sha256"] = phase12_records.record_digest(a)
    assert evaluate_risk(p, e, r, a).reason == "RISK_POLICY_NOT_CURRENT"


def test_reusable_policy_record_denied():
    p, e, r, a = fixtures()
    a["single_use"] = False
    a["record_sha256"] = phase12_records.record_digest(a)
    assert evaluate_risk(p, e, r, a).reason == "RISK_POLICY_NOT_SINGLE_USE"

def test_cost_currency_mismatch_denied():
    p, e, r, _ = fixtures()
    assert evaluate(request=replace(r, cost_currency="EUR")).reason == "COST_CURRENCY_MISMATCH"


def test_window_loss_currency_mismatch_denied():
    p, e, r, _ = fixtures()
    assert evaluate(request=replace(r, window_loss_currency="EUR")).reason == "WINDOW_LOSS_CURRENCY_MISMATCH"


def test_equity_relative_cap_enforced_when_lower_than_fixed_ceiling():
    p, e, r, a = fixtures()
    # Synthetic test-only values; not production policy or approved limits.
    result = evaluate_risk(p, e, replace(r, equity_snapshot=D("100")), a)
    assert result.reason == "EQUITY_RISK_CAP_EXCEEDED"
    assert result.planned_loss == D("2.30")


def test_fixed_monetary_ceiling_limits_larger_equity_relative_budget():
    p, e, r, a = fixtures()
    # Synthetic test-only values; effective cap is min(1% of 10000, 100) = 100.
    result = evaluate_risk(p, e, replace(r, equity_snapshot=D("20000")), a)
    assert result.status == "REVIEW_ONLY"


def test_equity_currency_mismatch_denied():
    p, e, r, _ = fixtures()
    assert evaluate(request=replace(r, equity_currency="EUR")).reason == "EQUITY_CURRENCY_MISMATCH"


def test_missing_or_nonpositive_equity_snapshot_denied():
    p, e, r, _ = fixtures()
    assert evaluate(request=replace(r, equity_snapshot=D("0"))).reason == "EQUITY_SNAPSHOT_INVALID"


def test_risk_fraction_at_or_above_one_denied():
    p, e, r, a = fixtures()
    invalid = replace(p, max_risk_fraction=D("1"))
    a["policy_sha256"] = invalid.canonical_sha256()
    a["record_sha256"] = phase12_records.record_digest(a)
    assert evaluate_risk(invalid, e, r, a).reason == "RISK_FRACTION_INVALID"


def test_stale_equity_snapshot_denied():
    p, e, r, a = fixtures()
    stale = replace(r, equity_captured_at_utc="2026-12-03T09:00:00Z")
    assert evaluate_risk(p, e, stale, a).reason == "ACCOUNT_SNAPSHOT_ACCOUNT_SNAPSHOT_STALE"


def test_future_equity_snapshot_denied():
    p, e, r, a = fixtures()
    future = replace(r, equity_captured_at_utc="2026-12-03T10:02:00Z")
    assert evaluate_risk(p, e, future, a).reason == "ACCOUNT_SNAPSHOT_TIMESTAMP_SCOPE_INVALID"


def test_unauthorized_equity_source_denied():
    p, e, r, a = fixtures()
    untrusted = replace(r, equity_source="CACHED_OR_UNVERIFIED")
    assert evaluate_risk(p, e, untrusted, a).reason == "EQUITY_SOURCE_UNAUTHORIZED"


def test_reserved_open_and_pending_risk_counts_toward_cumulative_ceiling():
    p, e, r, a = fixtures()
    result = evaluate_risk(
        p, e, replace(r, aggregate_reserved_risk=D("198"), open_positions=1), a
    )
    assert result.reason == "WINDOW_LOSS_CAP_EXCEEDED"


def test_daily_loss_stop_uses_cashflow_adjusted_daily_pnl():
    p, e, r, a = fixtures()
    result = evaluate_risk(p, e, replace(r, current_daily_pnl=D("-50")), a)
    assert result.reason == "DAILY_LOSS_STOP"


def test_daily_profit_does_not_increase_the_approved_daily_loss_limit_or_trade_cap():
    p, e, r, a = fixtures()
    # Positive P/L cannot enlarge either fixed monetary ceiling or the per-trade cap.
    baseline = evaluate_risk(p, e, r, a)
    profit = evaluate_risk(p, e, replace(r, current_daily_pnl=D("5000")), a)
    assert profit.status == "REVIEW_ONLY"
    assert p.max_daily_loss == D("50")
    assert profit.effective_trade_loss_cap == baseline.effective_trade_loss_cap == D("100")


def test_pending_orders_count_toward_concurrency_limit():
    p, e, r, a = fixtures()
    result = evaluate_risk(p, e, replace(r, pending_orders=2), a)
    assert result.reason == "CONCURRENCY_LIMIT_REACHED"


def test_negative_aggregate_reserved_risk_is_denied():
    p, e, r, a = fixtures()
    result = evaluate_risk(p, e, replace(r, aggregate_reserved_risk=D("-1")), a)
    assert result.reason == "AGGREGATE_RESERVED_RISK_INVALID"


def test_equity_marker_alone_cannot_replace_a04_record():
    p, e, r, a = fixtures()
    orphan = dict(a, prev_sha256="GENESIS")
    orphan["record_sha256"] = phase12_records.record_digest(orphan)
    result = _evaluate_risk(
        p, e, r, orphan,
        account_snapshot_result=_snapshot_result(p, r, _account_data_record()),
        approval_chain=(orphan,),
    )
    assert result.reason == "ACCOUNT_DATA_AUTHORIZATION_MISSING"


def test_equity_snapshot_must_bind_to_exact_a04_record_digest():
    p, e, r, a = fixtures()
    wrong = replace(r, account_data_authorization_sha256="0" * 64)
    result = evaluate_risk(p, e, wrong, a)
    assert result.reason == "ACCOUNT_DATA_PROVENANCE_MISMATCH"


def test_risk_acceptance_must_name_a04_prerequisite():
    p, e, r, a = fixtures()
    a["prerequisites"] = []
    a["record_sha256"] = phase12_records.record_digest(a)
    result = evaluate_risk(p, e, r, a)
    assert result.reason == "ACCOUNT_DATA_AUTHORIZATION_MISSING"


def test_after_loss_tightens_per_trade_risk_cap():
    p, e, r, a = fixtures()
    result = evaluate_risk(p, e, replace(r, current_daily_pnl=D("-1")), a)
    assert result.status == "REVIEW_ONLY"
    assert result.effective_trade_loss_cap == D("50")


def test_after_loss_rejects_signal_below_tightened_quality_threshold():
    p, e, r, a = fixtures()
    result = evaluate_risk(
        p, e, replace(r, current_daily_pnl=D("-1"), signal_confidence=D("0.79")), a
    )
    assert result.reason == "POST_LOSS_SIGNAL_QUALITY_TOO_LOW"


def test_after_loss_without_approved_tightening_policy_is_denied():
    p, e, r, a = fixtures()
    unset = replace(p, post_loss_risk_multiplier=None, post_loss_min_signal_confidence=None)
    a["policy_sha256"] = unset.canonical_sha256()
    a["record_sha256"] = phase12_records.record_digest(a)
    result = evaluate_risk(unset, e, replace(r, current_daily_pnl=D("-1")), a)
    assert result.reason == "POST_LOSS_POLICY_UNSET"


def test_after_loss_rejects_trade_above_reduced_cap():
    p, e, r, a = fixtures()
    tight = replace(p, max_trade_loss=D("4"))
    a["policy_sha256"] = tight.canonical_sha256()
    a["record_sha256"] = phase12_records.record_digest(a)
    result = evaluate_risk(tight, e, replace(r, current_daily_pnl=D("-1")), a)
    assert result.reason == "POST_LOSS_RISK_CAP_EXCEEDED"
    assert result.effective_trade_loss_cap == D("2")


def test_cumulative_exposure_exactly_at_ceiling_is_allowed():
    p, e, r, a = fixtures()
    result = evaluate_risk(p, e, replace(r, current_window_loss=D("197.70")), a)
    assert result.status == "REVIEW_ONLY"
    assert result.remaining_window_loss == D("0.00")


def test_cumulative_exposure_one_cent_over_ceiling_is_denied():
    p, e, r, a = fixtures()
    result = evaluate_risk(p, e, replace(r, current_window_loss=D("197.71")), a)
    assert result.reason == "WINDOW_LOSS_CAP_EXCEEDED"


def test_daily_loss_just_below_stop_remains_tightly_limited():
    p, e, r, a = fixtures()
    result = evaluate_risk(p, e, replace(r, current_daily_pnl=D("-49.99")), a)
    assert result.status == "REVIEW_ONLY"
    assert result.effective_trade_loss_cap == D("50")


def test_daily_loss_just_beyond_stop_is_denied():
    p, e, r, a = fixtures()
    result = evaluate_risk(p, e, replace(r, current_daily_pnl=D("-50.01")), a)
    assert result.reason == "DAILY_LOSS_STOP"


def test_fixed_trade_ceiling_exact_boundary_is_allowed():
    p, e, r, a = fixtures()
    tight = replace(p, max_trade_loss=D("2.30"))
    a["policy_sha256"] = tight.canonical_sha256()
    a["record_sha256"] = phase12_records.record_digest(a)
    result = evaluate_risk(tight, e, r, a)
    assert result.status == "REVIEW_ONLY"
    assert result.effective_trade_loss_cap == D("2.30")


def test_equity_relative_ceiling_exact_boundary_is_allowed():
    p, e, r, a = fixtures()
    result = evaluate_risk(p, e, replace(r, equity_snapshot=D("230")), a)
    assert result.status == "REVIEW_ONLY"
    assert result.effective_trade_loss_cap == D("2.30")


def test_snapshot_result_must_match_risk_request_exposure():
    p, e, r, a = fixtures()
    account = _account_data_record()
    chain = (account, a)
    snapshot_result = _snapshot_result(p, r, account)
    altered = replace(snapshot_result, aggregate_reserved_risk=D("1"))
    result = _evaluate_risk(
        p, e, r, a, account_snapshot_result=altered, approval_chain=chain
    )
    assert result.reason == "ACCOUNT_SNAPSHOT_RISK_MISMATCH"


def test_account_snapshot_history_must_stay_inside_a04_window():
    p, e, r, a = fixtures()
    account = _account_data_record()
    snapshot_result = _snapshot_result(p, r, account)
    outside = replace(snapshot_result, history_start_utc="2026-12-02T00:00:00Z")
    result = _evaluate_risk(
        p, e, r, a, account_snapshot_result=outside,
        approval_chain=(account, a),
    )
    assert result.reason == "ACCOUNT_DATA_HISTORY_WINDOW_MISMATCH"


def test_a04_record_requires_owner_authenticity_verifier(monkeypatch):
    p, e, r, a = fixtures()
    monkeypatch.setattr(phase12_records, "OWNER_AUTHENTICITY_VERIFIER_CONFIGURED", False)
    result = evaluate_risk(p, e, r, a)
    assert result.status == "DENY"
    assert result.reason == "OWNER_AUTHENTICITY_VERIFIER_NOT_CONFIGURED"


def test_window_loss_input_must_match_loss_sum_from_snapshot_history():
    p, e, r, a = fixtures()
    account = _account_data_record()
    chain = (account, a)
    snapshot_result = _snapshot_result(p, replace(r, current_window_loss=D("0")), account)
    altered_request = replace(r, current_window_loss=D("1"))
    result = _evaluate_risk(
        p, e, altered_request, a,
        account_snapshot_result=snapshot_result, approval_chain=chain,
    )
    assert result.status == "DENY"
    assert result.reason == "ACCOUNT_SNAPSHOT_WINDOW_LOSS_MISMATCH"
