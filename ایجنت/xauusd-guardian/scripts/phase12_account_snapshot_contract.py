"""Offline-only account snapshot and daily-performance contract.

Synthetic fixtures only. This module has no MT5, broker, network, filesystem,
account-read, or order access. A valid result is REVIEW_ONLY, never permission.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal
import re

DENY = "DENY"
REVIEW_ONLY = "REVIEW_ONLY"
SYNTHETIC_SOURCE = "SYNTHETIC_OFFLINE_FIXTURE"


@dataclass(frozen=True, slots=True)
class OpenPosition:
    position_id: str
    symbol: str
    side: str
    volume: Decimal
    floating_pnl: Decimal
    risk_to_stop: Decimal


@dataclass(frozen=True, slots=True)
class PendingOrder:
    order_id: str
    symbol: str
    side: str
    volume: Decimal
    risk_if_filled: Decimal


@dataclass(frozen=True, slots=True)
class ClosedDeal:
    deal_id: str
    closed_at_utc: str
    gross_pnl: Decimal
    commission: Decimal
    swap: Decimal
    fees: Decimal


@dataclass(frozen=True, slots=True)
class CashFlow:
    event_id: str
    occurred_at_utc: str
    kind: str
    amount: Decimal


@dataclass(frozen=True, slots=True)
class AccountSnapshot:
    account_id: str
    server: str
    mode: str
    currency: str
    balance: Decimal
    equity: Decimal
    day_start_equity: Decimal
    day_peak_adjusted_equity: Decimal
    non_trading_equity_adjustment: Decimal
    day_start_non_trading_equity_adjustment: Decimal
    captured_at_utc: str
    history_start_utc: str
    history_end_utc: str
    history_complete: bool
    source: str
    authorization_record_sha256: str
    open_positions: tuple[OpenPosition, ...]
    pending_orders: tuple[PendingOrder, ...]
    closed_deals: tuple[ClosedDeal, ...]
    cash_flows: tuple[CashFlow, ...]


@dataclass(frozen=True, slots=True)
class AccountSnapshotResult:
    status: str
    reason: str
    currency: str | None = None
    balance: Decimal | None = None
    equity: Decimal | None = None
    open_floating_pnl: Decimal | None = None
    closed_deal_net_pnl_today: Decimal | None = None
    realized_loss_in_window: Decimal | None = None
    net_daily_pnl_including_open: Decimal | None = None
    intraday_peak_to_current_drawdown: Decimal | None = None
    open_position_risk: Decimal | None = None
    pending_order_risk: Decimal | None = None
    aggregate_reserved_risk: Decimal | None = None
    deposit_total: Decimal | None = None
    withdrawal_total: Decimal | None = None
    open_position_count: int = 0
    pending_order_count: int = 0
    captured_at_utc: str | None = None
    history_start_utc: str | None = None
    history_end_utc: str | None = None
    authorization_record_sha256: str | None = None


def _instant(value: object) -> datetime | None:
    if not isinstance(value, str) or not value:
        return None
    try:
        normalized = value[:-1] + "+00:00" if value.endswith("Z") else value
        parsed = datetime.fromisoformat(normalized)
    except (TypeError, ValueError, OverflowError):
        return None
    if parsed.tzinfo is None:
        return None
    return parsed.astimezone(timezone.utc)


def _decimal(value: object, *, positive: bool = False, nonnegative: bool = False) -> bool:
    if not isinstance(value, Decimal) or not value.is_finite():
        return False
    if positive and value <= 0:
        return False
    if nonnegative and value < 0:
        return False
    return True


def _valid_position(item: object, symbol: str) -> bool:
    return (
        isinstance(item, OpenPosition)
        and isinstance(item.position_id, str) and bool(item.position_id.strip())
        and item.symbol == symbol
        and item.side in {"BUY", "SELL"}
        and _decimal(item.volume, positive=True)
        and _decimal(item.floating_pnl)
        and _decimal(item.risk_to_stop, nonnegative=True)
    )


def _valid_pending(item: object, symbol: str) -> bool:
    return (
        isinstance(item, PendingOrder)
        and isinstance(item.order_id, str) and bool(item.order_id.strip())
        and item.symbol == symbol
        and item.side in {"BUY", "SELL"}
        and _decimal(item.volume, positive=True)
        and _decimal(item.risk_if_filled, nonnegative=True)
    )


def validate_account_snapshot(
    snapshot: AccountSnapshot,
    *,
    now_utc: str,
    day_start_utc: str,
    max_age_seconds: int,
    expected_account_id: str,
    expected_server: str,
    expected_symbol: str,
    expected_currency: str,
    expected_authorization_record_sha256: str,
) -> AccountSnapshotResult:
    """Validate a synthetic DEMO snapshot and calculate auditable offline totals.

    Daily P/L = equity change since day_start, less net external cash flows and
    non-trading equity adjustments. Closed-deal net P/L and current floating
    P/L are separate diagnostics, not additive daily-attribution components.
    Deposits/withdrawals are reported separately. Open-position and pending-
    order risk are both included in reserved risk.
    """
    try:
        if not isinstance(snapshot, AccountSnapshot):
            return AccountSnapshotResult(DENY, "SNAPSHOT_INVALID")
        if snapshot.source != SYNTHETIC_SOURCE:
            return AccountSnapshotResult(DENY, "SOURCE_NOT_SYNTHETIC_FIXTURE")
        if (
            not isinstance(expected_authorization_record_sha256, str)
            or not re.fullmatch(r"sha256:[0-9a-f]{64}", expected_authorization_record_sha256)
            or snapshot.authorization_record_sha256 != expected_authorization_record_sha256
        ):
            return AccountSnapshotResult(DENY, "ACCOUNT_DATA_AUTHORIZATION_PROVENANCE_MISMATCH")
        if snapshot.mode != "DEMO":
            return AccountSnapshotResult(DENY, "ENVIRONMENT_NOT_DEMO")
        if (
            not expected_account_id or snapshot.account_id != expected_account_id
            or not expected_server or snapshot.server != expected_server
        ):
            return AccountSnapshotResult(DENY, "ACCOUNT_SCOPE_MISMATCH")
        if not expected_symbol or not expected_currency or snapshot.currency != expected_currency:
            return AccountSnapshotResult(DENY, "ACCOUNT_CURRENCY_OR_SYMBOL_SCOPE_MISMATCH")
        if not _decimal(snapshot.balance, nonnegative=True):
            return AccountSnapshotResult(DENY, "BALANCE_INVALID")
        if not _decimal(snapshot.equity, nonnegative=True):
            return AccountSnapshotResult(DENY, "EQUITY_INVALID")
        if not _decimal(snapshot.day_start_equity, nonnegative=True):
            return AccountSnapshotResult(DENY, "DAY_START_EQUITY_INVALID")
        if not _decimal(snapshot.day_peak_adjusted_equity, nonnegative=True):
            return AccountSnapshotResult(DENY, "DAY_PEAK_EQUITY_INVALID")
        if not _decimal(snapshot.non_trading_equity_adjustment):
            return AccountSnapshotResult(DENY, "EQUITY_ADJUSTMENT_INVALID")
        if not _decimal(snapshot.day_start_non_trading_equity_adjustment):
            return AccountSnapshotResult(DENY, "DAY_START_EQUITY_ADJUSTMENT_INVALID")
        if not isinstance(snapshot.history_complete, bool) or not snapshot.history_complete:
            return AccountSnapshotResult(DENY, "DEAL_HISTORY_INCOMPLETE")
        if not isinstance(max_age_seconds, int) or isinstance(max_age_seconds, bool) or max_age_seconds <= 0:
            return AccountSnapshotResult(DENY, "MAX_AGE_INVALID")

        now = _instant(now_utc)
        captured = _instant(snapshot.captured_at_utc)
        day_start = _instant(day_start_utc)
        history_start = _instant(snapshot.history_start_utc)
        history_end = _instant(snapshot.history_end_utc)
        if any(value is None for value in (now, captured, day_start, history_start, history_end)):
            return AccountSnapshotResult(DENY, "TIMESTAMP_INVALID")
        assert now is not None and captured is not None and day_start is not None
        assert history_start is not None and history_end is not None
        if captured > now or day_start > captured or history_start > day_start:
            return AccountSnapshotResult(DENY, "TIMESTAMP_SCOPE_INVALID")
        if (now - captured).total_seconds() > max_age_seconds:
            return AccountSnapshotResult(DENY, "ACCOUNT_SNAPSHOT_STALE")
        if history_end > captured or history_end != captured:
            return AccountSnapshotResult(DENY, "TIMESTAMP_SCOPE_INVALID")

        positions = snapshot.open_positions
        pending = snapshot.pending_orders
        deals = snapshot.closed_deals
        cash_flows = snapshot.cash_flows
        if not all(isinstance(items, (tuple, list)) for items in (positions, pending, deals, cash_flows)):
            return AccountSnapshotResult(DENY, "HISTORY_COLLECTION_INVALID")

        position_ids: set[str] = set()
        floating = Decimal("0")
        open_risk = Decimal("0")
        for item in positions:
            if not _valid_position(item, expected_symbol):
                return AccountSnapshotResult(DENY, "OPEN_POSITION_INVALID")
            if item.position_id in position_ids:
                return AccountSnapshotResult(DENY, "DUPLICATE_POSITION_ID")
            position_ids.add(item.position_id)
            floating += item.floating_pnl
            open_risk += item.risk_to_stop

        order_ids: set[str] = set()
        pending_risk = Decimal("0")
        for item in pending:
            if not _valid_pending(item, expected_symbol):
                return AccountSnapshotResult(DENY, "PENDING_ORDER_INVALID")
            if item.order_id in order_ids:
                return AccountSnapshotResult(DENY, "DUPLICATE_PENDING_ORDER_ID")
            order_ids.add(item.order_id)
            pending_risk += item.risk_if_filled

        # The supplied equity must reconcile to balance + floating P/L +
        # an explicit non-trading adjustment. No silent unexplained difference.
        expected_equity = snapshot.balance + floating + snapshot.non_trading_equity_adjustment
        if expected_equity != snapshot.equity:
            return AccountSnapshotResult(DENY, "BALANCE_EQUITY_RECONCILIATION_FAILED")

        closed_deal_net_today = Decimal("0")
        realized_loss_in_window = Decimal("0")
        deal_ids: set[str] = set()
        for deal in deals:
            if not isinstance(deal, ClosedDeal) or not isinstance(deal.deal_id, str) or not deal.deal_id.strip():
                return AccountSnapshotResult(DENY, "CLOSED_DEAL_INVALID")
            if deal.deal_id in deal_ids:
                return AccountSnapshotResult(DENY, "DUPLICATE_CLOSED_DEAL_ID")
            deal_ids.add(deal.deal_id)
            if not all(_decimal(value) for value in (deal.gross_pnl, deal.commission, deal.swap, deal.fees)):
                return AccountSnapshotResult(DENY, "CLOSED_DEAL_AMOUNT_INVALID")
            closed_at = _instant(deal.closed_at_utc)
            if closed_at is None or closed_at < history_start or closed_at > history_end:
                return AccountSnapshotResult(DENY, "CLOSED_DEAL_TIMESTAMP_INVALID")
            net_outcome = deal.gross_pnl + deal.commission + deal.swap + deal.fees
            if net_outcome < 0:
                # Losing deals accumulate independently; profitable deals never
                # erase prior losses or enlarge the approved cumulative ceiling.
                realized_loss_in_window += -net_outcome
            if day_start <= closed_at <= now:
                closed_deal_net_today += net_outcome

        deposits = Decimal("0")
        withdrawals = Decimal("0")
        cash_ids: set[str] = set()
        for flow in cash_flows:
            if not isinstance(flow, CashFlow) or not isinstance(flow.event_id, str) or not flow.event_id.strip():
                return AccountSnapshotResult(DENY, "CASH_FLOW_INVALID")
            if flow.event_id in cash_ids:
                return AccountSnapshotResult(DENY, "DUPLICATE_CASH_FLOW_ID")
            cash_ids.add(flow.event_id)
            if not _decimal(flow.amount, positive=True):
                return AccountSnapshotResult(DENY, "CASH_FLOW_AMOUNT_INVALID")
            occurred = _instant(flow.occurred_at_utc)
            if occurred is None or occurred < history_start or occurred > history_end:
                return AccountSnapshotResult(DENY, "CASH_FLOW_TIMESTAMP_INVALID")
            if occurred >= day_start:
                if flow.kind == "DEPOSIT":
                    deposits += flow.amount
                elif flow.kind == "WITHDRAWAL":
                    withdrawals += flow.amount
                else:
                    return AccountSnapshotResult(DENY, "CASH_FLOW_KIND_INVALID")
            elif flow.kind not in {"DEPOSIT", "WITHDRAWAL"}:
                return AccountSnapshotResult(DENY, "CASH_FLOW_KIND_INVALID")

        # Daily P/L is measured from day-start equity and adjusted for external
        # cash flows and non-trading equity adjustments. Closed-deal P/L and
        # current floating P/L remain separate diagnostic components. The
        # closed-deal metric is a deal-close outcome, not daily attribution.
        daily_non_trading_adjustment = (
            snapshot.non_trading_equity_adjustment
            - snapshot.day_start_non_trading_equity_adjustment
        )
        adjusted_current_equity = (
            snapshot.equity - deposits + withdrawals - daily_non_trading_adjustment
        )
        if (
            snapshot.day_peak_adjusted_equity < adjusted_current_equity
            or snapshot.day_peak_adjusted_equity < snapshot.day_start_equity
        ):
            return AccountSnapshotResult(DENY, "DAY_PEAK_EQUITY_INCONSISTENT")
        net_daily = adjusted_current_equity - snapshot.day_start_equity
        intraday_drawdown = snapshot.day_peak_adjusted_equity - adjusted_current_equity
        return AccountSnapshotResult(
            REVIEW_ONLY,
            "SYNTHETIC_SNAPSHOT_VALID_NO_ACCOUNT_ACCESS_OR_TRADE_AUTHORIZATION",
            currency=snapshot.currency,
            balance=snapshot.balance,
            equity=snapshot.equity,
            open_floating_pnl=floating,
            closed_deal_net_pnl_today=closed_deal_net_today,
            realized_loss_in_window=realized_loss_in_window,
            net_daily_pnl_including_open=net_daily,
            intraday_peak_to_current_drawdown=intraday_drawdown,
            open_position_risk=open_risk,
            pending_order_risk=pending_risk,
            aggregate_reserved_risk=open_risk + pending_risk,
            deposit_total=deposits,
            withdrawal_total=withdrawals,
            open_position_count=len(positions),
            pending_order_count=len(pending),
            captured_at_utc=snapshot.captured_at_utc,
            history_start_utc=snapshot.history_start_utc,
            history_end_utc=snapshot.history_end_utc,
            authorization_record_sha256=snapshot.authorization_record_sha256,
        )
    except (ArithmeticError, AttributeError, KeyError, TypeError, ValueError, OverflowError):
        return AccountSnapshotResult(DENY, "MALFORMED_OR_UNSAFE_SNAPSHOT")
