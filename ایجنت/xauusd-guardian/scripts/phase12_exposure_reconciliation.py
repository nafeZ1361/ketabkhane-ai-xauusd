"""Offline Phase 12 exposure reconciliation contract.

Pure data validation only. No MT5 import, broker I/O, filesystem, network,
account-financial fields, or order operations.

The purpose is to make the missing broker-reconciliation requirement explicit:
a Guardian-side expected exposure is never trusted by itself. A future execution
path must compare it with an independently captured broker position snapshot
and fail closed on stale, malformed, missing, unexpected, or divergent state.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal
from typing import Iterable


DENY = "DENY"
RECONCILED = "RECONCILED"


@dataclass(frozen=True, slots=True)
class PositionRef:
    ticket: str
    symbol: str
    side: str
    lots: Decimal


@dataclass(frozen=True, slots=True)
class BrokerPositionSnapshot:
    snapshot_id: str
    captured_at_utc: str
    source: str
    positions: tuple[PositionRef, ...]
    evidence_sha256: str


@dataclass(frozen=True, slots=True)
class ReconciliationResult:
    status: str
    reason: str
    missing_tickets: tuple[str, ...] = ()
    unexpected_tickets: tuple[str, ...] = ()
    mismatched_tickets: tuple[str, ...] = ()


def _instant(value: object) -> datetime | None:
    if not isinstance(value, str) or not value:
        return None
    try:
        text = value[:-1] + "+00:00" if value.endswith("Z") else value
        parsed = datetime.fromisoformat(text)
    except ValueError:
        return None
    if parsed.tzinfo is None:
        return None
    return parsed.astimezone(timezone.utc)


def canonical_snapshot_payload(snapshot: BrokerPositionSnapshot) -> dict[str, object]:
    return {
        "snapshot_id": snapshot.snapshot_id,
        "captured_at_utc": snapshot.captured_at_utc,
        "source": snapshot.source,
        "positions": [
            {
                "ticket": p.ticket,
                "symbol": p.symbol,
                "side": p.side,
                "lots": str(p.lots),
            }
            for p in snapshot.positions
        ],
    }


def snapshot_sha256(snapshot: BrokerPositionSnapshot) -> str:
    payload = json.dumps(
        canonical_snapshot_payload(snapshot),
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def _valid_position(p: object) -> bool:
    if not isinstance(p, PositionRef):
        return False
    if not isinstance(p.ticket, str) or not p.ticket:
        return False
    if not isinstance(p.symbol, str) or not p.symbol:
        return False
    if p.side not in {"BUY", "SELL"}:
        return False
    return isinstance(p.lots, Decimal) and p.lots.is_finite() and p.lots > 0


def _index(
    positions: Iterable[PositionRef],
) -> tuple[dict[str, PositionRef] | None, str | None]:
    result: dict[str, PositionRef] = {}
    for position in positions:
        if not _valid_position(position):
            return None, "BROKER_POSITION_INVALID"
        if position.ticket in result:
            return None, "DUPLICATE_TICKET"
        result[position.ticket] = position
    return result, None


def reconcile_exposure(
    *,
    expected_positions: tuple[PositionRef, ...],
    broker_snapshot: BrokerPositionSnapshot,
    now_utc: str,
    max_age_seconds: int,
    expected_symbol: str,
) -> ReconciliationResult:
    """Compare Guardian expected exposure with an independently captured snapshot.

    This function never authorizes an order. Any uncertainty is DENY.
    """
    if not isinstance(max_age_seconds, int) or isinstance(max_age_seconds, bool) or max_age_seconds <= 0:
        return ReconciliationResult(DENY, "MAX_AGE_INVALID")
    now = _instant(now_utc)
    captured = _instant(broker_snapshot.captured_at_utc)
    if now is None or captured is None or captured > now:
        return ReconciliationResult(DENY, "SNAPSHOT_TIME_INVALID")
    if (now - captured).total_seconds() > max_age_seconds:
        return ReconciliationResult(DENY, "SNAPSHOT_STALE")
    if broker_snapshot.source != "BROKER_POSITION_SNAPSHOT":
        return ReconciliationResult(DENY, "SNAPSHOT_SOURCE_UNVERIFIED")
    if broker_snapshot.evidence_sha256 != snapshot_sha256(broker_snapshot):
        return ReconciliationResult(DENY, "SNAPSHOT_DIGEST_MISMATCH")
    if not broker_snapshot.snapshot_id:
        return ReconciliationResult(DENY, "SNAPSHOT_ID_MISSING")

    expected, expected_problem = _index(expected_positions)
    actual, actual_problem = _index(broker_snapshot.positions)
    if expected_problem:
        return ReconciliationResult(DENY, "EXPECTED_" + expected_problem)
    if actual_problem:
        return ReconciliationResult(DENY, actual_problem)
    assert expected is not None and actual is not None

    for collection in (expected, actual):
        for ticket, position in collection.items():
            if position.symbol != expected_symbol:
                return ReconciliationResult(DENY, "SYMBOL_MISMATCH")

    missing = tuple(sorted(set(expected) - set(actual)))
    unexpected = tuple(sorted(set(actual) - set(expected)))
    mismatched = tuple(sorted(
        ticket for ticket in set(expected) & set(actual)
        if expected[ticket] != actual[ticket]
    ))
    if missing or unexpected or mismatched:
        return ReconciliationResult(
            DENY,
            "EXPOSURE_DIVERGENCE",
            missing_tickets=missing,
            unexpected_tickets=unexpected,
            mismatched_tickets=mismatched,
        )
    return ReconciliationResult(RECONCILED, "EXPOSURE_MATCH")
