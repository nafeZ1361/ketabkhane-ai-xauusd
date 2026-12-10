"""Offline-only capital allocation calculator.

This module accepts synthetic fixtures only. It has no broker, MT5, account,
filesystem, network, or order access and never grants execution permission.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal


DENY = "DENY"
REVIEW_ONLY = "REVIEW_ONLY"
SYNTHETIC_SOURCE = "SYNTHETIC_OFFLINE_FIXTURE"


@dataclass(frozen=True, slots=True)
class CapitalSnapshot:
    """Synthetic account-balance fixture; not a broker/account data adapter."""

    balance: Decimal
    currency: str
    captured_at_utc: str
    source: str = SYNTHETIC_SOURCE


@dataclass(frozen=True, slots=True)
class CapitalAllocation:
    """Owner-proposed Guardian budget for offline validation only."""

    allocation: Decimal
    currency: str
    reserved: Decimal
    policy_id: str


@dataclass(frozen=True, slots=True)
class CapitalResult:
    status: str
    reason: str
    currency: str | None = None
    reference_balance: Decimal | None = None
    owner_allocation: Decimal | None = None
    effective_budget: Decimal | None = None
    reserved: Decimal | None = None
    available_allocation: Decimal | None = None


def _positive_decimal(value: object) -> bool:
    return isinstance(value, Decimal) and value.is_finite() and value > 0


def _nonnegative_decimal(value: object) -> bool:
    return isinstance(value, Decimal) and value.is_finite() and value >= 0


def _utc_instant(value: object) -> datetime | None:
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


def calculate_capital_budget(
    snapshot: CapitalSnapshot,
    allocation: CapitalAllocation,
    *,
    now_utc: str,
    max_age_seconds: int,
) -> CapitalResult:
    """Return a conservative offline budget; valid results remain REVIEW_ONLY.

    The smaller of the synthetic account-balance reference and owner allocation
    is the effective budget. Reserved allocation is then deducted. This is a
    budget calculation, not a loss allowance, free-margin calculation, or
    permission to trade. Account equity and cash-flow accounting are purposely
    outside this initial offline contract.
    """
    try:
        if not isinstance(snapshot, CapitalSnapshot):
            return CapitalResult(DENY, "CAPITAL_SNAPSHOT_INVALID")
        if not isinstance(allocation, CapitalAllocation):
            return CapitalResult(DENY, "CAPITAL_ALLOCATION_INVALID")
        if snapshot.source != SYNTHETIC_SOURCE:
            return CapitalResult(DENY, "CAPITAL_SOURCE_NOT_OFFLINE_FIXTURE")
        if not _positive_decimal(snapshot.balance):
            return CapitalResult(DENY, "ACCOUNT_BALANCE_INVALID")
        if not _positive_decimal(allocation.allocation):
            return CapitalResult(DENY, "OWNER_ALLOCATION_INVALID")
        if not _nonnegative_decimal(allocation.reserved):
            return CapitalResult(DENY, "RESERVED_ALLOCATION_INVALID")
        if allocation.reserved > allocation.allocation:
            return CapitalResult(DENY, "RESERVED_EXCEEDS_OWNER_ALLOCATION")
        if not isinstance(snapshot.currency, str) or not snapshot.currency.strip():
            return CapitalResult(DENY, "ACCOUNT_CURRENCY_MISSING")
        if not isinstance(allocation.currency, str) or not allocation.currency.strip():
            return CapitalResult(DENY, "POLICY_CURRENCY_MISSING")
        if snapshot.currency != allocation.currency:
            return CapitalResult(DENY, "CAPITAL_CURRENCY_MISMATCH")
        if not isinstance(allocation.policy_id, str) or not allocation.policy_id.strip():
            return CapitalResult(DENY, "CAPITAL_POLICY_ID_MISSING")
        if (
            not isinstance(max_age_seconds, int)
            or isinstance(max_age_seconds, bool)
            or max_age_seconds <= 0
        ):
            return CapitalResult(DENY, "CAPITAL_MAX_AGE_INVALID")

        now = _utc_instant(now_utc)
        captured = _utc_instant(snapshot.captured_at_utc)
        if now is None or captured is None or captured > now:
            return CapitalResult(DENY, "CAPITAL_SNAPSHOT_TIME_INVALID")
        if (now - captured).total_seconds() > max_age_seconds:
            return CapitalResult(DENY, "CAPITAL_SNAPSHOT_STALE")

        effective = min(snapshot.balance, allocation.allocation)
        available = effective - allocation.reserved
        if available < 0:
            return CapitalResult(DENY, "RESERVED_EXCEEDS_EFFECTIVE_BUDGET")
        return CapitalResult(
            REVIEW_ONLY,
            "OFFLINE_CAPITAL_BUDGET_VALID_NOT_EXECUTION_AUTHORIZATION",
            currency=snapshot.currency,
            reference_balance=snapshot.balance,
            owner_allocation=allocation.allocation,
            effective_budget=effective,
            reserved=allocation.reserved,
            available_allocation=available,
        )
    except (ArithmeticError, AttributeError, TypeError, ValueError, OverflowError):
        return CapitalResult(DENY, "CAPITAL_INPUT_MALFORMED")
