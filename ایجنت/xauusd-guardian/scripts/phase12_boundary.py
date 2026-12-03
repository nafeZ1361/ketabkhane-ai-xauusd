"""Phase 12 execution-boundary contract (pure, non-executing).

This module freezes the conditions under which a DEMO execution request may be
considered admissible. It performs no I/O, imports no broker library, reads no
account field and constructs no order. It answers one question only:

    given a fully described request and its evidence, is execution permitted?

Every check is fail-closed and ordered: the first unmet condition denies, and an
unknown or malformed state denies. The contract is intentionally boring so that
it can be audited line by line and mutation-tested.

Version 2 changes one thing that matters: authorization is no longer a set of
caller-supplied booleans. The request must carry the append-only approval
records themselves; the boundary recomputes their digests, verifies the whole
chain, and checks record type, phase, scope, window, expiry, prerequisites and
replay against the request. A caller can still fabricate a record, but it can no
longer *assert* authorization — and hash validity is tamper evidence, never
proof of human identity.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal
from enum import Enum

try:  # package import (pytest from the guardian root)
    from scripts import phase12_records as records
except ImportError:  # pragma: no cover - direct script execution
    import phase12_records as records  # type: ignore[no-redef]

CONTRACT_VERSION = "phase12.execution_boundary.v2"
AUTHORIZED_PHASE = 12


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
    if type(value) is not datetime or value.tzinfo is None:
        raise BoundaryError(f"{name} must be a timezone-aware datetime")
    return value.astimezone(timezone.utc)


def _decimal(name: str, value: object, *, minimum: Decimal | None = None) -> Decimal:
    if type(value) is not Decimal or not value.is_finite():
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
        start = _utc("start_utc", self.start_utc)
        end = _utc("end_utc", self.end_utc)
        return start <= _utc("moment", moment) <= end


@dataclass(frozen=True, slots=True)
class AccountScope:
    mode: ExecutionMode
    symbol: str
    expected_symbol: str
    server: str
    expected_server: str


@dataclass(frozen=True, slots=True)
class AuthorizationEvidence:
    """Evidence as data, not as a verdict.

    ``chain`` holds every present append-only approval record in ascending id
    order; the last entry is the authorization being relied on. ``risk_contract``
    is the accepted fixed-volume risk record, which must be named in the
    authorization's ``prerequisites``. ``consumed_digests`` is the single-use
    ledger: a digest listed there may not be used again.
    """

    chain: tuple[object, ...]
    risk_contract: object | None
    consumed_digests: frozenset[str]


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


_AUTHORIZATION_REASONS = {
    records.EMPTY_CHAIN: "AUTHORIZATION_MISSING",
    records.MALFORMED: "AUTHORIZATION_MISSING",
    records.NOT_GRANTED: "AUTHORIZATION_MISSING",
    records.NO_DIGEST: "AUTHORIZATION_HASH_INVALID",
    records.DIGEST_MISMATCH: "AUTHORIZATION_HASH_INVALID",
    records.CHAIN_BROKEN: "AUTHORIZATION_HASH_INVALID",
    records.ORDER: "AUTHORIZATION_HASH_INVALID",
    records.WRONG_TYPE: "AUTHORIZATION_SCOPE_MISMATCH",
    records.WRONG_PHASE: "AUTHORIZATION_WRONG_PHASE",
    records.SCOPE_INVALID: "AUTHORIZATION_SCOPE_MISMATCH",
    records.SCOPE_MISMATCH: "AUTHORIZATION_SCOPE_MISMATCH",
    records.WINDOW_MISMATCH: "AUTHORIZATION_WINDOW_MISMATCH",
    records.EXPIRED: "AUTHORIZATION_EXPIRED",
    records.PREREQUISITE_UNMET: "AUTHORIZATION_PREREQUISITE_UNMET",
    records.NOT_YET_GRANTED: "AUTHORIZATION_NOT_YET_GRANTED",
    records.REPLAY: "AUTHORIZATION_REPLAYED",
}


def _authorization_reason(reason: str) -> str:
    return _AUTHORIZATION_REASONS.get(reason, "AUTHORIZATION_MISSING")


def _structural_problem(request: object) -> str | None:
    """Type-shape validation. Runs before any field is read."""

    if type(request) is not ExecutionRequest:
        return "MALFORMED_REQUEST"
    if type(request.window) is not ExecutionWindow:
        return "MALFORMED_REQUEST"
    if type(request.account) is not AccountScope:
        return "MALFORMED_REQUEST"
    if type(request.authorization) is not AuthorizationEvidence:
        return "MALFORMED_REQUEST"
    if type(request.risk) is not RiskLimits:
        return "MALFORMED_REQUEST"
    if type(request.market) is not MarketConditions:
        return "MALFORMED_REQUEST"
    if type(request.response) is not ResponseClass:
        return "UNEXPECTED_RESPONSE"
    if type(request.now_utc) is not datetime or request.now_utc.tzinfo is None:
        return "MALFORMED_REQUEST"

    market = request.market
    if type(market.data_state) is not DataState:
        return "STALE_DATA"
    if type(market.spread_points) is not int or type(market.max_spread_points) is not int:
        return "SPREAD_BREACH"
    if type(market.stop_loss_points) is not Decimal or not market.stop_loss_points.is_finite():
        return "STOP_LOSS_MISSING"
    if type(market.kill_switch_engaged) is not bool:
        return "KILL_SWITCH_ENGAGED"
    if type(market.stop_loss_present) is not bool:
        return "STOP_LOSS_MISSING"
    if type(market.stop_loss_side_valid) is not bool:
        return "STOP_LOSS_INVALID_SIDE"

    if type(request.authorization.consumed_digests) is not frozenset:
        return "AUTHORIZATION_MISSING"
    if type(request.authorization.chain) is not tuple:
        return "AUTHORIZATION_MISSING"
    return None


def _check_authorization(request: ExecutionRequest) -> str | None:
    """Chain integrity, then record semantics, then the risk-authorization link."""

    evidence = request.authorization
    ordered = tuple(records.sort_records(evidence.chain))

    ok, reason = records.verify_chain(ordered)
    if not ok:
        return _authorization_reason(reason)

    authorization = ordered[-1]
    ids = records.chain_ids(ordered)
    account_records = [
        item for item in ordered
        if isinstance(item, dict) and item.get("record_type") == "ACCOUNT_DATA_AUTHORIZATION"
    ]
    if len(account_records) != 1:
        return "ACCOUNT_DATA_AUTHORIZATION_MISSING"
    account_record = account_records[0]
    ok, reason = records.authorize_for_use(
        account_record,
        record_type="ACCOUNT_DATA_AUTHORIZATION",
        phase=AUTHORIZED_PHASE,
        now_utc=request.now_utc,
        window_start_utc=request.window.start_utc,
        window_end_utc=request.window.end_utc,
        symbol=request.account.symbol,
        server=request.account.server,
        chain_ids=ids,
        consumed_digests=frozenset(),
    )
    if not ok:
        return "ACCOUNT_DATA_" + _authorization_reason(reason)

    ok, reason = records.authorize_for_use(
        authorization,
        record_type="EXECUTION_AUTHORIZATION",
        phase=AUTHORIZED_PHASE,
        now_utc=request.now_utc,
        window_start_utc=request.window.start_utc,
        window_end_utc=request.window.end_utc,
        symbol=request.account.symbol,
        server=request.account.server,
        chain_ids=ids,
        consumed_digests=evidence.consumed_digests,
    )
    if not ok:
        return _authorization_reason(reason)

    contract = evidence.risk_contract
    ok, reason = records.authorize_for_use(
        contract,
        record_type="RISK_AUTHORIZATION",
        phase=AUTHORIZED_PHASE,
        now_utc=request.now_utc,
        window_start_utc=request.window.start_utc,
        window_end_utc=request.window.end_utc,
        symbol=request.account.symbol,
        server=request.account.server,
        chain_ids=ids,
        consumed_digests=evidence.consumed_digests,
    )
    if not ok:
        return "RISK_DATA_UNAUTHORIZED"
    if not isinstance(contract, dict):
        return "RISK_DATA_UNAUTHORIZED"

    contract_id = contract.get("approval_id")
    chain_contracts = [
        item for item in ordered
        if isinstance(item, dict) and item.get("approval_id") == contract_id
    ]
    if len(chain_contracts) != 1 or records.canonical_body(chain_contracts[0]) != records.canonical_body(contract):
        return "RISK_DATA_UNAUTHORIZED"

    risk_prerequisites = contract.get("prerequisites")
    execution_prerequisites = authorization.get("prerequisites") if isinstance(authorization, dict) else None
    if not isinstance(risk_prerequisites, (list, tuple)) or "A-04" not in risk_prerequisites:
        return "RISK_DATA_UNAUTHORIZED"
    if not isinstance(execution_prerequisites, (list, tuple)):
        return "RISK_DATA_UNAUTHORIZED"
    if "A-04" not in execution_prerequisites or contract_id not in execution_prerequisites:
        return "RISK_DATA_UNAUTHORIZED"
    return None


def _decide(request: object) -> BoundaryDecision:
    problem = _structural_problem(request)
    if problem is not None:
        return _deny(problem)
    assert isinstance(request, ExecutionRequest)  # narrowed by _structural_problem

    account = request.account
    market = request.market
    risk = request.risk

    # 1. DEMO only. LIVE, CONTEST and SIMULATED are never admissible here.
    if type(account.mode) is not ExecutionMode or account.mode is not ExecutionMode.DEMO:
        return _deny("LIVE_MODE_FORBIDDEN")

    # 2. Exact instrument, no fallback, and the approved server.
    if type(account.symbol) is not str or type(account.expected_symbol) is not str:
        return _deny("SYMBOL_MISMATCH")
    if account.symbol != account.expected_symbol:
        return _deny("SYMBOL_MISMATCH")
    if type(account.server) is not str or type(account.expected_server) is not str:
        return _deny("SERVER_MISMATCH")
    if account.server != account.expected_server:
        return _deny("SERVER_MISMATCH")

    # 3. Inside the single authorized window, measured in UTC.
    now = _utc("now_utc", request.now_utc)
    if not request.window.contains(now):
        return _deny("OUTSIDE_WINDOW")

    # 4. Authorization is recomputed from record bytes, never asserted.
    authorization_problem = _check_authorization(request)
    if authorization_problem is not None:
        return _deny(authorization_problem)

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
    if market.data_state is not DataState.FRESH:
        return _deny("STALE_DATA")
    if market.spread_points < 0 or market.spread_points > market.max_spread_points:
        return _deny("SPREAD_BREACH")
    if market.kill_switch_engaged is not False:
        return _deny("KILL_SWITCH_ENGAGED")

    # 8. Only an explicit acknowledged success may be read as success.
    if request.response is not ResponseClass.ACK_SUCCESS:
        return _deny("UNEXPECTED_RESPONSE")

    if not records.OWNER_AUTHENTICITY_VERIFIER_CONFIGURED:
        return _deny("OWNER_AUTHENTICITY_VERIFIER_NOT_CONFIGURED")
    return BoundaryDecision(True, "ADMISSIBLE")


def validate_execution_request(request: object) -> BoundaryDecision:
    """Return the single decision for a described request. Pure; no side effects.

    The contract must never raise: an exception would leave the caller without a
    decision and could be read as "not denied". Any error raised by a comparison,
    an attribute lookup or a datetime conversion is therefore converted into a
    deterministic denial.
    """

    try:
        return _decide(request)
    except BoundaryError:
        return _deny("MALFORMED_REQUEST")
    except (TypeError, ValueError, AttributeError, KeyError, ArithmeticError):
        return _deny("MALFORMED_REQUEST")
