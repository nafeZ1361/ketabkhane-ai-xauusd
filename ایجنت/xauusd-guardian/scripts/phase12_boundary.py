"""Phase 12 execution-boundary contract (pure, non-executing).

This module freezes the conditions under which a DEMO execution request may be
considered admissible. It performs no I/O, imports no broker library, reads no
account field and constructs no order. It answers one question only:

    given a fully described request and its evidence, is execution permitted?

Every check is fail-closed and ordered: the first unmet condition denies, and an
unknown or malformed state denies. The contract is intentionally boring so that
it can be audited line by line and mutation-tested.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal
from enum import Enum

CONTRACT_VERSION = "phase12.execution_boundary.v1"


class BoundaryError(ValueError):
    """Raised when the contract is used with malformed values."""


class ExecutionMode(str, Enum):
    DEMO = "DEMO"
    LIVE = "LIVE"
    CONTEST = "CONTEST"
    SIMULATED = "SIMULATED"


class DataState(str, Enum):
    FRESH = "FRESH"
    STALE = "STALE"
    UNKNOWN = "UNKNOWN"


class ResponseClass(str, Enum):
    ACK_SUCCESS = "ACK_SUCCESS"
    ACK_FAILURE = "ACK_FAILURE"
    UNEXPECTED = "UNEXPECTED"
    NONE = "NONE"


def _utc(name: str, value: object) -> datetime:
    if not isinstance(value, datetime) or value.tzinfo is None:
        raise BoundaryError(f"{name} must be timezone-aware")
    return value.astimezone(timezone.utc)


def _decimal(name: str, value: object, *, minimum: Decimal | None = None) -> Decimal:
    if not isinstance(value, Decimal) or not value.is_finite():
        raise BoundaryError(f"{name} must be a finite Decimal")
    if minimum is not None and value < minimum:
        raise BoundaryError(f"{name} must be >= {minimum}")
    return value


@dataclass(frozen=True, slots=True)
class ExecutionWindow:
    start_utc: datetime
    end_utc: datetime

    def __post_init__(self) -> None:
        if _utc("start_utc", self.start_utc) >= _utc("end_utc", self.end_utc):
            raise BoundaryError("execution window must end after it starts")

    def contains(self, moment: datetime) -> bool:
        return self.start_utc <= _utc("moment", moment) <= self.end_utc


@dataclass(frozen=True, slots=True)
class AccountScope:
    mode: ExecutionMode
    symbol: str
    expected_symbol: str
    server_matches: bool


@dataclass(frozen=True, slots=True)
class AuthorizationEvidence:
    a09_present: bool
    a09_hash_valid: bool
    risk_data_authorized: bool
    demo_window_authorized: bool


@dataclass(frozen=True, slots=True)
class RiskLimits:
    requested_lots: Decimal
    max_lots: Decimal
    requested_risk_fraction: Decimal
    risk_fraction_cap: Decimal
    aggregate_exposure_lots: Decimal
    max_aggregate_exposure_lots: Decimal

    def __post_init__(self) -> None:
        zero = Decimal("0")
        for name in (
            "requested_lots",
            "max_lots",
            "requested_risk_fraction",
            "risk_fraction_cap",
            "aggregate_exposure_lots",
            "max_aggregate_exposure_lots",
        ):
            _decimal(name, getattr(self, name), minimum=zero)


@dataclass(frozen=True, slots=True)
class MarketConditions:
    data_state: DataState
    spread_points: int
    max_spread_points: int
    kill_switch_engaged: bool
    stop_loss_present: bool
    stop_loss_points: Decimal
    stop_loss_side_valid: bool


@dataclass(frozen=True, slots=True)
class ExecutionRequest:
    now_utc: datetime
    window: ExecutionWindow
    account: AccountScope
    authorization: AuthorizationEvidence
    risk: RiskLimits
    market: MarketConditions
    response: ResponseClass


@dataclass(frozen=True, slots=True)
class BoundaryDecision:
    allowed: bool
    reason: str

    @property
    def exit_code(self) -> int:
        return 0 if self.allowed else 2


def _deny(reason: str) -> BoundaryDecision:
    return BoundaryDecision(False, reason)


def validate_execution_request(request: ExecutionRequest) -> BoundaryDecision:
    """Return the single decision for a described request. Pure; no side effects."""

    if type(request) is not ExecutionRequest:
        return _deny("MALFORMED_REQUEST")

    account = request.account
    market = request.market
    risk = request.risk
    auth = request.authorization

    # 1. DEMO only. LIVE, CONTEST and SIMULATED are never admissible here.
    if type(account.mode) is not ExecutionMode or account.mode is not ExecutionMode.DEMO:
        return _deny("LIVE_MODE_FORBIDDEN")

    # 2. Exact instrument, no fallback, and the approved server.
    if type(account.symbol) is not str or type(account.expected_symbol) is not str:
        return _deny("SYMBOL_MISMATCH")
    if account.symbol != account.expected_symbol:
        return _deny("SYMBOL_MISMATCH")
    if account.server_matches is not True:
        return _deny("SERVER_MISMATCH")

    # 3. Inside the single authorized window, measured in UTC.
    now = _utc("now_utc", request.now_utc)
    if not request.window.contains(now):
        return _deny("OUTSIDE_WINDOW")
    if auth.demo_window_authorized is not True:
        return _deny("AUTHORIZATION_MISSING")

    # 4. Append-only approval must exist and verify; risk data must be authorized.
    if auth.a09_present is not True:
        return _deny("AUTHORIZATION_MISSING")
    if auth.a09_hash_valid is not True:
        return _deny("AUTHORIZATION_HASH_INVALID")
    if auth.risk_data_authorized is not True:
        return _deny("RISK_DATA_UNAUTHORIZED")

    # 5. No risk escalation: per-trade and aggregate exposure are hard caps.
    if risk.requested_lots > risk.max_lots:
        return _deny("RISK_ESCALATION")
    if risk.requested_risk_fraction > risk.risk_fraction_cap:
        return _deny("RISK_ESCALATION")
    if risk.aggregate_exposure_lots > risk.max_aggregate_exposure_lots:
        return _deny("RISK_ESCALATION")

    # 6. A protective stop is mandatory and must sit on the correct side.
    if market.stop_loss_present is not True:
        return _deny("STOP_LOSS_MISSING")
    if market.stop_loss_points <= Decimal("0"):
        return _deny("STOP_LOSS_MISSING")
    if market.stop_loss_side_valid is not True:
        return _deny("STOP_LOSS_INVALID_SIDE")

    # 7. Market state must be fresh, within spread, and the kill switch clear.
    if type(market.data_state) is not DataState or market.data_state is not DataState.FRESH:
        return _deny("STALE_DATA")
    if type(market.spread_points) is not int or type(market.max_spread_points) is not int:
        return _deny("SPREAD_BREACH")
    if market.spread_points < 0 or market.spread_points > market.max_spread_points:
        return _deny("SPREAD_BREACH")
    if market.kill_switch_engaged is not False:
        return _deny("KILL_SWITCH_ENGAGED")

    # 8. Only an explicit acknowledged success may be read as success.
    if type(request.response) is not ResponseClass or request.response is not ResponseClass.ACK_SUCCESS:
        return _deny("UNEXPECTED_RESPONSE")

    return BoundaryDecision(True, "ADMISSIBLE")
