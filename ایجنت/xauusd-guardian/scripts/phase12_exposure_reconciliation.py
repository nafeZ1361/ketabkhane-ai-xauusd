"""Offline structural exposure reconciliation contract.

Pure data validation only. No MT5 import, broker I/O, filesystem, network,
account-financial fields, or order operations.

A caller-supplied source marker and SHA-256 are tamper-evidence fields only:
they do not authenticate the broker or prove who captured the snapshot. A
separate trusted evidence verifier must establish provenance before any future
execution-boundary integration. This module returns structural reconciliation
only, never execution permission.
"""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal
from typing import object as _object  # type-only marker; no runtime behavior

DENY = "DENY"
RECONCILED = "STRUCTURALLY_RECONCILED"
_SHA256 = re.compile(r"^[0-9a-f]{64}$")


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
    server: str
    mode: str
    account_currency: str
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
    except (TypeError, ValueError, OverflowError):
        return None
    if parsed.tzinfo is None:
        return None
    return parsed.astimezone(timezone.utc)


def _valid_position(position: object) -> bool:
    if not isinstance(position, PositionRef):
        return False
    if not isinstance(position.ticket, str) or not position.ticket.strip():
        return False
    if not isinstance(position.symbol, str) or not position.symbol:
        return False
    if not isinstance(position.side, str) or position.side not in {"BUY", "SELL"}:
        return False
    return (
        isinstance(position.lots, Decimal)
        and position.lots.is_finite()
        and position.lots > 0
    )


def _index(positions: object) -> tuple[dict[str, PositionRef] | None, str | None]:
    if not isinstance(positions, (tuple, list)):
        return None, "POSITION_SET_INVALID"
    result: dict[str, PositionRef] = {}
    for position in positions:
        if not _valid_position(position):
            return None, "BROKER_POSITION_INVALID"
        if position.ticket in result:
            return None, "DUPLICATE_TICKET"
        result[position.ticket] = position
    return result, None


def canonical_snapshot_payload(snapshot: BrokerPositionSnapshot) -> dict[str, object]:
    """Canonical payload for a structurally valid snapshot; excludes its digest."""
    ordered = sorted(snapshot.positions, key=lambda position: position.ticket)
    return {
        "snapshot_id": snapshot.snapshot_id,
        "captured_at_utc": snapshot.captured_at_utc,
        "source": snapshot.source,
        "server": snapshot.server,
        "mode": snapshot.mode,
        "account_currency": snapshot.account_currency,
        "positions": [
            {
                "ticket": position.ticket,
                "symbol": position.symbol,
                "side": position.side,
                "lots": str(position.lots),
            }
            for position in ordered
        ],
    }


def snapshot_sha256(snapshot: BrokerPositionSnapshot) -> str:
    payload = json.dumps(
        canonical_snapshot_payload(snapshot),
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def reconcile_exposure(
    *,
    expected_positions: tuple[PositionRef, ...],
    broker_snapshot: BrokerPositionSnapshot,
    now_utc: str,
    max_age_seconds: int,
    expected_symbol: str,
    expected_server: str,
    expected_mode: str = "DEMO",
    expected_account_currency: str,
) -> ReconciliationResult:
    """Compare expected positions with a supplied snapshot; any uncertainty denies."""
    try:
        if not isinstance(max_age_seconds, int) or isinstance(max_age_seconds, bool) or max_age_seconds <= 0:
            return ReconciliationResult(DENY, "MAX_AGE_INVALID")
        if not isinstance(expected_symbol, str) or not expected_symbol:
            return ReconciliationResult(DENY, "EXPECTED_SYMBOL_INVALID")
        if not isinstance(expected_server, str) or not expected_server:
            return ReconciliationResult(DENY, "EXPECTED_SERVER_INVALID")
        if expected_mode != "DEMO":
            return ReconciliationResult(DENY, "EXPECTED_MODE_NOT_DEMO")
        if not isinstance(expected_account_currency, str) or not expected_account_currency:
            return ReconciliationResult(DENY, "EXPECTED_CURRENCY_INVALID")
        if not isinstance(broker_snapshot, BrokerPositionSnapshot):
            return ReconciliationResult(DENY, "SNAPSHOT_MALFORMED")
        if not isinstance(broker_snapshot.snapshot_id, str) or not broker_snapshot.snapshot_id.strip():
            return ReconciliationResult(DENY, "SNAPSHOT_ID_MISSING")
        if broker_snapshot.source != "BROKER_POSITION_SNAPSHOT":
            return ReconciliationResult(DENY, "SNAPSHOT_SOURCE_UNVERIFIED")
        if (
            broker_snapshot.server != expected_server
            or broker_snapshot.mode != expected_mode
            or broker_snapshot.account_currency != expected_account_currency
        ):
            return ReconciliationResult(DENY, "SNAPSHOT_SCOPE_MISMATCH")

        expected, expected_problem = _index(expected_positions)
        actual, actual_problem = _index(broker_snapshot.positions)
        if expected_problem:
            return ReconciliationResult(DENY, "EXPECTED_" + expected_problem)
        if actual_problem:
            return ReconciliationResult(DENY, actual_problem)
        assert expected is not None and actual is not None

        for collection in (expected, actual):
            for position in collection.values():
                if position.symbol != expected_symbol:
                    return ReconciliationResult(DENY, "SYMBOL_MISMATCH")

        now = _instant(now_utc)
        captured = _instant(broker_snapshot.captured_at_utc)
        if now is None or captured is None or captured > now:
            return ReconciliationResult(DENY, "SNAPSHOT_TIME_INVALID")
        if (now - captured).total_seconds() > max_age_seconds:
            return ReconciliationResult(DENY, "SNAPSHOT_STALE")

        if not isinstance(broker_snapshot.evidence_sha256, str) or not _SHA256.fullmatch(
            broker_snapshot.evidence_sha256
        ):
            return ReconciliationResult(DENY, "SNAPSHOT_DIGEST_INVALID")
        if broker_snapshot.evidence_sha256 != snapshot_sha256(broker_snapshot):
            return ReconciliationResult(DENY, "SNAPSHOT_DIGEST_MISMATCH")

        missing = tuple(sorted(set(expected) - set(actual)))
        unexpected = tuple(sorted(set(actual) - set(expected)))
        mismatched = tuple(
            sorted(
                ticket
                for ticket in set(expected) & set(actual)
                if expected[ticket] != actual[ticket]
            )
        )
        if missing or unexpected or mismatched:
            return ReconciliationResult(
                DENY,
                "EXPOSURE_DIVERGENCE",
                missing_tickets=missing,
                unexpected_tickets=unexpected,
                mismatched_tickets=mismatched,
            )
        return ReconciliationResult(RECONCILED, "EXPOSURE_MATCH")
    except (ArithmeticError, AttributeError, KeyError, TypeError, ValueError, OverflowError):
        return ReconciliationResult(DENY, "MALFORMED_OR_UNSAFE_INPUT")
