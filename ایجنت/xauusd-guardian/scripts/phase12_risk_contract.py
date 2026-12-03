"""Offline Phase 12 risk-contract validator.

Pure calculation only: no MT5 import, filesystem/network access, account fields,
order construction or execution. All policy limits must be supplied by an
accepted Phase 12 RISK_AUTHORIZATION record. Missing or unverifiable evidence
is a denial. Hash integrity is tamper evidence, not proof of human identity.
"""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from decimal import Decimal
from typing import Any, Iterable, Mapping

try:
    from scripts import phase12_records as records
    from scripts.phase12_account_snapshot_contract import AccountSnapshotResult, REVIEW_ONLY
except ImportError:  # pragma: no cover
    import phase12_records as records  # type: ignore[no-redef]
    from phase12_account_snapshot_contract import AccountSnapshotResult, REVIEW_ONLY  # type: ignore[no-redef]

CONTRACT_ID = "phase12.risk.hybrid_equity_fixed_cap.v1"
_SHA256 = re.compile(r"^[0-9a-f]{64}$")
DENY = "DENY"


@dataclass(frozen=True, slots=True)
class RiskPolicy:
    policy_id: str
    phase: int
    symbol: str
    server: str
    account_currency: str
    max_lots: Decimal
    max_stop_points: Decimal
    max_gap_points: Decimal
    max_slippage_points: Decimal
    max_spread_points: Decimal
    max_risk_fraction: Decimal
    max_trade_loss: Decimal
    max_window_loss: Decimal
    max_daily_loss: Decimal
    max_costs_per_trade: Decimal
    max_open_positions: int
    metadata_max_age_seconds: int
    post_loss_risk_multiplier: Decimal | None = None
    post_loss_min_signal_confidence: Decimal | None = None

    def canonical_sha256(self) -> str:
        payload = asdict(self)
        for key, value in payload.items():
            if isinstance(value, Decimal):
                payload[key] = str(value)
        encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
        return hashlib.sha256(encoded).hexdigest()


@dataclass(frozen=True, slots=True)
class SymbolEvidence:
    symbol: str
    server: str
    account_currency: str
    tick_size: Decimal
    tick_value_per_lot: Decimal
    point_size: Decimal
    volume_min: Decimal
    volume_max: Decimal
    volume_step: Decimal
    captured_at_utc: str
    source: str
    evidence_sha256: str
    verification_status: str
    verifier_ref: str


@dataclass(frozen=True, slots=True)
class TradeRiskInput:
    requested_lots: Decimal
    stop_points: Decimal
    spread_points: Decimal
    gap_reserve_points: Decimal
    slippage_reserve_points: Decimal
    commission_and_swap_reserve: Decimal
    cost_currency: str
    equity_snapshot: Decimal
    equity_currency: str
    equity_captured_at_utc: str
    equity_source: str
    account_data_authorization_sha256: str
    current_window_loss: Decimal
    window_loss_currency: str
    aggregate_reserved_risk: Decimal
    reserved_risk_currency: str
    current_daily_pnl: Decimal
    daily_pnl_currency: str
    open_positions: int
    pending_orders: int
    signal_confidence: Decimal
    now_utc: str


@dataclass(frozen=True, slots=True)
class RiskDecision:
    status: str
    reason: str
    planned_loss: Decimal | None = None
    remaining_window_loss: Decimal | None = None
    value_per_point_per_lot: Decimal | None = None
    effective_trade_loss_cap: Decimal | None = None


def _positive_decimal(value: object) -> bool:
    return isinstance(value, Decimal) and value.is_finite() and value > 0


def _nonnegative_decimal(value: object) -> bool:
    return isinstance(value, Decimal) and value.is_finite() and value >= 0


def _instant(value: object) -> datetime | None:
    if not isinstance(value, str) or not value:
        return None
    try:
        parsed = datetime.fromisoformat(value[:-1] + "+00:00" if value.endswith("Z") else value)
    except ValueError:
        return None
    if parsed.tzinfo is None:
        return None
    return parsed.astimezone(timezone.utc)


def _acceptance_problem(policy: RiskPolicy, acceptance: object, now_utc: object) -> str | None:
    problem = records.use_metadata_problem(
        acceptance, record_type="RISK_AUTHORIZATION", phase=12
    )
    if problem is not None:
        return "RISK_POLICY_NOT_ACCEPTED"
    if not isinstance(acceptance, Mapping):
        return "RISK_POLICY_NOT_ACCEPTED"
    scope = acceptance.get("scope")
    if not isinstance(scope, Mapping):
        return "RISK_POLICY_SCOPE_INVALID"
    if scope.get("mode") != "DEMO" or scope.get("symbol") != policy.symbol:
        return "RISK_POLICY_SCOPE_MISMATCH"
    if scope.get("server") != policy.server:
        return "RISK_POLICY_SCOPE_MISMATCH"
    now = _instant(now_utc)
    granted = _instant(acceptance.get("granted_utc"))
    expires = _instant(acceptance.get("expires_utc"))
    window_start = _instant(scope.get("window_start_utc"))
    window_end = _instant(scope.get("window_end_utc"))
    if None in (now, granted, expires, window_start, window_end):
        return "RISK_POLICY_TIME_INVALID"
    if now < granted or now >= expires or now < window_start or now > window_end:
        return "RISK_POLICY_NOT_CURRENT"
    if acceptance.get("single_use") is not True:
        return "RISK_POLICY_NOT_SINGLE_USE"
    prerequisites = acceptance.get("prerequisites")
    if not isinstance(prerequisites, (list, tuple)) or "A-04" not in prerequisites:
        return "ACCOUNT_DATA_AUTHORIZATION_MISSING"
    if acceptance.get("policy_id") != policy.policy_id:
        return "RISK_POLICY_ID_MISMATCH"
    if acceptance.get("policy_sha256") != policy.canonical_sha256():
        return "RISK_POLICY_DIGEST_MISMATCH"
    return None


def _account_data_authorization_problem(
    policy: RiskPolicy,
    request: TradeRiskInput,
    acceptance_record: object,
    approval_chain: Iterable[object] | None,
    account_snapshot_result: object,
) -> str | None:
    if approval_chain is None:
        return "APPROVAL_CHAIN_MISSING"
    try:
        ordered = tuple(records.sort_records(approval_chain))
    except (TypeError, ValueError):
        return "APPROVAL_CHAIN_INVALID"
    chain_ok, _chain_reason = records.verify_chain(ordered)
    if not chain_ok:
        return "APPROVAL_CHAIN_INVALID"

    account_records = [
        item for item in ordered
        if isinstance(item, Mapping)
        and item.get("record_type") == "ACCOUNT_DATA_AUTHORIZATION"
    ]
    if len(account_records) != 1:
        return "ACCOUNT_DATA_AUTHORIZATION_MISSING"
    account_record = account_records[0]
    if not records.OWNER_AUTHENTICITY_VERIFIER_CONFIGURED:
        return "OWNER_AUTHENTICITY_VERIFIER_NOT_CONFIGURED"
    if account_record.get("approval_id") != "A-04":
        return "ACCOUNT_DATA_AUTHORIZATION_MISSING"

    if not isinstance(acceptance_record, Mapping):
        return "RISK_POLICY_NOT_ACCEPTED"
    acceptance_id = acceptance_record.get("approval_id")
    risk_records = [
        item for item in ordered
        if isinstance(item, Mapping) and item.get("approval_id") == acceptance_id
    ]
    if len(risk_records) != 1:
        return "RISK_POLICY_NOT_ACCEPTED"
    if records.canonical_body(risk_records[0]) != records.canonical_body(acceptance_record):
        return "RISK_POLICY_NOT_ACCEPTED"

    problem = records.use_metadata_problem(
        account_record, record_type="ACCOUNT_DATA_AUTHORIZATION", phase=12
    )
    if problem is not None:
        return "ACCOUNT_DATA_AUTHORIZATION_MISSING"
    if request.account_data_authorization_sha256 != account_record.get("record_sha256"):
        return "ACCOUNT_DATA_PROVENANCE_MISMATCH"
    if not isinstance(account_snapshot_result, AccountSnapshotResult):
        return "ACCOUNT_SNAPSHOT_INVALID"
    if account_snapshot_result.status != REVIEW_ONLY:
        return "ACCOUNT_SNAPSHOT_" + account_snapshot_result.reason
    if account_snapshot_result.authorization_record_sha256 != account_record.get("record_sha256"):
        return "ACCOUNT_SNAPSHOT_AUTHORIZATION_MISMATCH"
    if account_snapshot_result.currency != policy.account_currency:
        return "ACCOUNT_SNAPSHOT_CURRENCY_MISMATCH"
    account_scope = account_record.get("scope")
    if not isinstance(account_scope, Mapping):
        return "ACCOUNT_DATA_SCOPE_INVALID"
    a04_max_age = account_scope.get("max_snapshot_age_seconds")
    if isinstance(a04_max_age, bool) or not isinstance(a04_max_age, int) or a04_max_age <= 0:
        return "ACCOUNT_DATA_FRESHNESS_UNSET"
    snapshot_captured = _instant(account_snapshot_result.captured_at_utc)
    snapshot_now = _instant(request.now_utc)
    if snapshot_captured is None or snapshot_now is None or snapshot_captured > snapshot_now:
        return "ACCOUNT_DATA_SNAPSHOT_TIME_INVALID"
    if (snapshot_now - snapshot_captured).total_seconds() > min(a04_max_age, policy.metadata_max_age_seconds):
        return "ACCOUNT_DATA_SNAPSHOT_STALE"
    approved_history_start = _instant(
        account_scope.get("history_window_start_utc") if isinstance(account_scope, Mapping) else None
    )
    approved_history_end = _instant(
        account_scope.get("history_window_end_utc") if isinstance(account_scope, Mapping) else None
    )
    snapshot_history_start = _instant(account_snapshot_result.history_start_utc)
    snapshot_history_end = _instant(account_snapshot_result.history_end_utc)
    if None in (approved_history_start, approved_history_end, snapshot_history_start, snapshot_history_end):
        return "ACCOUNT_DATA_HISTORY_WINDOW_INVALID"
    if snapshot_history_start < approved_history_start or snapshot_history_end > approved_history_end:
        return "ACCOUNT_DATA_HISTORY_WINDOW_MISMATCH"
    if (
        account_snapshot_result.equity != request.equity_snapshot
        or account_snapshot_result.captured_at_utc != request.equity_captured_at_utc
    ):
        return "EQUITY_SNAPSHOT_PROVENANCE_MISMATCH"
    if (
        account_snapshot_result.aggregate_reserved_risk != request.aggregate_reserved_risk
        or account_snapshot_result.net_daily_pnl_including_open != request.current_daily_pnl
        or account_snapshot_result.open_position_count != request.open_positions
        or account_snapshot_result.pending_order_count != request.pending_orders
    ):
        return "ACCOUNT_SNAPSHOT_RISK_MISMATCH"
    if account_snapshot_result.realized_loss_in_window != request.current_window_loss:
        return "ACCOUNT_SNAPSHOT_WINDOW_LOSS_MISMATCH"

    now = _instant(request.now_utc)
    if now is None:
        return "ACCOUNT_DATA_AUTHORIZATION_TIME_INVALID"
    ok, reason = records.authorize_for_use(
        account_record,
        record_type="ACCOUNT_DATA_AUTHORIZATION",
        phase=12,
        now_utc=now,
        window_start_utc=now,
        window_end_utc=now,
        symbol=policy.symbol,
        server=policy.server,
        chain_ids=records.chain_ids(ordered),
        consumed_digests=frozenset(),
    )
    if not ok:
        return "ACCOUNT_DATA_" + reason
    return None

def evaluate_risk(
    policy: RiskPolicy,
    evidence: SymbolEvidence,
    request: TradeRiskInput,
    acceptance_record: object,
    account_snapshot_result: object | None = None,
    approval_chain: Iterable[object] | None = None,
) -> RiskDecision:
    """Return a fail-closed calculation result; never creates or submits an order."""
    try:
        if not isinstance(policy, RiskPolicy) or not isinstance(evidence, SymbolEvidence):
            return RiskDecision(DENY, "MALFORMED_POLICY_OR_EVIDENCE")
        if not isinstance(request, TradeRiskInput):
            return RiskDecision(DENY, "MALFORMED_REQUEST")
        if not _nonnegative_decimal(request.aggregate_reserved_risk):
            return RiskDecision(DENY, "AGGREGATE_RESERVED_RISK_INVALID")
        if (isinstance(request.open_positions, bool) or not isinstance(request.open_positions, int)
                or request.open_positions < 0):
            return RiskDecision(DENY, "OPEN_POSITION_COUNT_INVALID")
        if (isinstance(request.pending_orders, bool) or not isinstance(request.pending_orders, int)
                or request.pending_orders < 0):
            return RiskDecision(DENY, "PENDING_ORDER_COUNT_INVALID")

        account_problem = _account_data_authorization_problem(
            policy, request, acceptance_record, approval_chain, account_snapshot_result
        )
        if account_problem:
            return RiskDecision(DENY, account_problem)

        acceptance_problem = _acceptance_problem(policy, acceptance_record, request.now_utc)
        if acceptance_problem:
            return RiskDecision(DENY, acceptance_problem)

        if policy.phase != 12 or not policy.policy_id or not policy.symbol or not policy.server:
            return RiskDecision(DENY, "POLICY_IDENTITY_INVALID")
        positive_policy = (
            policy.max_lots, policy.max_stop_points, policy.max_risk_fraction,
            policy.max_trade_loss, policy.max_window_loss, policy.max_daily_loss, policy.max_costs_per_trade,
        )
        nonnegative_policy = (
            policy.max_gap_points, policy.max_slippage_points, policy.max_spread_points,
        )
        if not all(_positive_decimal(x) for x in positive_policy):
            return RiskDecision(DENY, "POLICY_LIMIT_INVALID")
        if not all(_nonnegative_decimal(x) for x in nonnegative_policy):
            return RiskDecision(DENY, "POLICY_LIMIT_INVALID")
        if (isinstance(policy.max_open_positions, bool) or not isinstance(policy.max_open_positions, int)
                or policy.max_open_positions < 1 or isinstance(policy.metadata_max_age_seconds, bool)
                or not isinstance(policy.metadata_max_age_seconds, int) or policy.metadata_max_age_seconds <= 0):
            return RiskDecision(DENY, "POLICY_COUNT_OR_AGE_INVALID")
        if not policy.account_currency:
            return RiskDecision(DENY, "POLICY_CURRENCY_MISSING")
        if policy.max_risk_fraction >= 1:
            return RiskDecision(DENY, "RISK_FRACTION_INVALID")
        if policy.post_loss_risk_multiplier is not None and (
            not _positive_decimal(policy.post_loss_risk_multiplier)
            or policy.post_loss_risk_multiplier > 1
        ):
            return RiskDecision(DENY, "POST_LOSS_POLICY_INVALID")
        if policy.post_loss_min_signal_confidence is not None and (
            not isinstance(policy.post_loss_min_signal_confidence, Decimal)
            or not policy.post_loss_min_signal_confidence.is_finite()
            or policy.post_loss_min_signal_confidence < 0
            or policy.post_loss_min_signal_confidence > 1
        ):
            return RiskDecision(DENY, "POST_LOSS_POLICY_INVALID")

        if evidence.verification_status != "VERIFIED" or evidence.source != "BROKER_SYMBOL_SNAPSHOT":
            return RiskDecision(DENY, "SYMBOL_EVIDENCE_UNVERIFIED")
        if not _SHA256.fullmatch(evidence.evidence_sha256 or "") or not evidence.verifier_ref:
            return RiskDecision(DENY, "SYMBOL_EVIDENCE_PROVENANCE_MISSING")
        if (evidence.symbol != policy.symbol or evidence.server != policy.server
                or evidence.account_currency != policy.account_currency):
            return RiskDecision(DENY, "SYMBOL_EVIDENCE_SCOPE_MISMATCH")
        if not all(_positive_decimal(x) for x in (
            evidence.tick_size, evidence.tick_value_per_lot, evidence.point_size,
            evidence.volume_min, evidence.volume_max, evidence.volume_step,
        )):
            return RiskDecision(DENY, "SYMBOL_ECONOMICS_INVALID")
        if evidence.volume_max < evidence.volume_min:
            return RiskDecision(DENY, "SYMBOL_VOLUME_RANGE_INVALID")

        now = _instant(request.now_utc)
        captured = _instant(evidence.captured_at_utc)
        if now is None or captured is None or captured > now:
            return RiskDecision(DENY, "SYMBOL_EVIDENCE_TIME_INVALID")
        age = (now - captured).total_seconds()
        if age > policy.metadata_max_age_seconds:
            return RiskDecision(DENY, "SYMBOL_EVIDENCE_STALE")

        if not _positive_decimal(request.requested_lots):
            return RiskDecision(DENY, "REQUESTED_LOTS_INVALID")
        if request.requested_lots < evidence.volume_min or request.requested_lots > evidence.volume_max:
            return RiskDecision(DENY, "BROKER_VOLUME_RANGE_BREACH")
        if request.requested_lots % evidence.volume_step != 0:
            return RiskDecision(DENY, "BROKER_VOLUME_STEP_MISMATCH")
        if request.requested_lots > policy.max_lots:
            return RiskDecision(DENY, "MAX_LOTS_EXCEEDED")
        if not _positive_decimal(request.stop_points) or request.stop_points > policy.max_stop_points:
            return RiskDecision(DENY, "STOP_DISTANCE_INVALID_OR_OVER_CAP")
        if not _nonnegative_decimal(request.spread_points) or request.spread_points > policy.max_spread_points:
            return RiskDecision(DENY, "SPREAD_INVALID_OR_OVER_CAP")
        if not _nonnegative_decimal(request.gap_reserve_points) or request.gap_reserve_points > policy.max_gap_points:
            return RiskDecision(DENY, "GAP_RESERVE_INVALID_OR_OVER_CAP")
        if not _nonnegative_decimal(request.slippage_reserve_points) or request.slippage_reserve_points > policy.max_slippage_points:
            return RiskDecision(DENY, "SLIPPAGE_RESERVE_INVALID_OR_OVER_CAP")
        if request.cost_currency != policy.account_currency:
            return RiskDecision(DENY, "COST_CURRENCY_MISMATCH")
        if not _nonnegative_decimal(request.commission_and_swap_reserve):
            return RiskDecision(DENY, "COST_RESERVE_INVALID")
        if request.commission_and_swap_reserve > policy.max_costs_per_trade:
            return RiskDecision(DENY, "COST_RESERVE_OVER_CAP")
        if request.equity_currency != policy.account_currency:
            return RiskDecision(DENY, "EQUITY_CURRENCY_MISMATCH")
        if not _positive_decimal(request.equity_snapshot):
            return RiskDecision(DENY, "EQUITY_SNAPSHOT_INVALID")
        if request.equity_source != "A04_AUTHORIZED_SINGLE_READ":
            return RiskDecision(DENY, "EQUITY_SOURCE_UNAUTHORIZED")
        equity_captured = _instant(request.equity_captured_at_utc)
        if equity_captured is None or now is None or equity_captured > now:
            return RiskDecision(DENY, "EQUITY_SNAPSHOT_TIME_INVALID")
        if (now - equity_captured).total_seconds() > policy.metadata_max_age_seconds:
            return RiskDecision(DENY, "EQUITY_SNAPSHOT_STALE")
        if request.window_loss_currency != policy.account_currency:
            return RiskDecision(DENY, "WINDOW_LOSS_CURRENCY_MISMATCH")
        if not _nonnegative_decimal(request.current_window_loss):
            return RiskDecision(DENY, "WINDOW_LOSS_INVALID")
        if request.reserved_risk_currency != policy.account_currency:
            return RiskDecision(DENY, "RESERVED_RISK_CURRENCY_MISMATCH")
        if not _nonnegative_decimal(request.aggregate_reserved_risk):
            return RiskDecision(DENY, "AGGREGATE_RESERVED_RISK_INVALID")
        if request.daily_pnl_currency != policy.account_currency:
            return RiskDecision(DENY, "DAILY_PNL_CURRENCY_MISMATCH")
        if not isinstance(request.current_daily_pnl, Decimal) or not request.current_daily_pnl.is_finite():
            return RiskDecision(DENY, "DAILY_PNL_INVALID")
        if (
            not isinstance(request.signal_confidence, Decimal)
            or not request.signal_confidence.is_finite()
            or request.signal_confidence < 0
            or request.signal_confidence > 1
        ):
            return RiskDecision(DENY, "SIGNAL_CONFIDENCE_INVALID")
        if request.current_daily_pnl <= -policy.max_daily_loss:
            return RiskDecision(DENY, "DAILY_LOSS_STOP")
        if (isinstance(request.open_positions, bool) or not isinstance(request.open_positions, int)
                or request.open_positions < 0):
            return RiskDecision(DENY, "OPEN_POSITION_COUNT_INVALID")
        if (isinstance(request.pending_orders, bool) or not isinstance(request.pending_orders, int)
                or request.pending_orders < 0):
            return RiskDecision(DENY, "PENDING_ORDER_COUNT_INVALID")
        if request.open_positions + request.pending_orders >= policy.max_open_positions:
            return RiskDecision(DENY, "CONCURRENCY_LIMIT_REACHED")

        value_per_point = evidence.tick_value_per_lot * evidence.point_size / evidence.tick_size
        stressed_points = (request.stop_points + request.spread_points + request.gap_reserve_points + request.slippage_reserve_points)
        planned_loss = request.requested_lots * stressed_points * value_per_point + request.commission_and_swap_reserve
        if not planned_loss.is_finite() or planned_loss <= 0:
            return RiskDecision(DENY, "PLANNED_LOSS_INVALID")
        equity_relative_cap = request.equity_snapshot * policy.max_risk_fraction
        effective_trade_cap = min(equity_relative_cap, policy.max_trade_loss)
        if request.current_daily_pnl < 0:
            if (
                policy.post_loss_risk_multiplier is None
                or policy.post_loss_min_signal_confidence is None
            ):
                return RiskDecision(DENY, "POST_LOSS_POLICY_UNSET")
            if request.signal_confidence < policy.post_loss_min_signal_confidence:
                return RiskDecision(DENY, "POST_LOSS_SIGNAL_QUALITY_TOO_LOW")
            effective_trade_cap *= policy.post_loss_risk_multiplier
        if planned_loss > effective_trade_cap:
            if request.current_daily_pnl < 0:
                reason = "POST_LOSS_RISK_CAP_EXCEEDED"
            else:
                reason = "TRADE_LOSS_CAP_EXCEEDED" if effective_trade_cap == policy.max_trade_loss else "EQUITY_RISK_CAP_EXCEEDED"
            return RiskDecision(DENY, reason, planned_loss=planned_loss, effective_trade_loss_cap=effective_trade_cap)
        projected_window_loss = request.current_window_loss + request.aggregate_reserved_risk + planned_loss
        if projected_window_loss > policy.max_window_loss:
            return RiskDecision(DENY, "WINDOW_LOSS_CAP_EXCEEDED", planned_loss=planned_loss)
        return RiskDecision(
            "REVIEW_ONLY", "RISK_LIMITS_WITHIN_POLICY",
            planned_loss=planned_loss,
            remaining_window_loss=policy.max_window_loss - projected_window_loss,
            value_per_point_per_lot=value_per_point,
            effective_trade_loss_cap=effective_trade_cap,
        )
    except (ArithmeticError, TypeError, ValueError, OverflowError):
        return RiskDecision(DENY, "MALFORMED_OR_UNSAFE_INPUT")
