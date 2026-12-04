"""Offline Phase 12 append-only event ledger and closed-history contract.

Pure data validation only. No MT5 import, broker I/O, filesystem/network access,
account-financial-field reads, credentials, or order operations.

The source marker and SHA-256 are caller-supplied tamper-evidence fields. They do
not authenticate a broker or prove snapshot provenance. A separate trusted
evidence verifier is required before any future execution-boundary integration.
This module returns structural reconciliation only, never execution permission.
"""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal

GENESIS = "GENESIS"
VALID = "VALID"
DENY = "DENY"
RECONCILED = "STRUCTURALLY_RECONCILED"
_SHA256 = re.compile(r"^[0-9a-f]{64}$")


@dataclass(frozen=True, slots=True)
class TradeEvent:
    event_id: str
    event_type: str
    ticket: str
    symbol: str
    side: str
    lots: Decimal
    occurred_at_utc: str
    prev_sha256: str
    event_sha256: str


@dataclass(frozen=True, slots=True)
class HistoryTrade:
    ticket: str
    symbol: str
    side: str
    lots: Decimal
    closed_at_utc: str


@dataclass(frozen=True, slots=True)
class BrokerHistorySnapshot:
    snapshot_id: str
    captured_at_utc: str
    source: str
    server: str
    mode: str
    account_currency: str
    trades: tuple[HistoryTrade, ...]
    evidence_sha256: str


@dataclass(frozen=True, slots=True)
class LedgerResult:
    status: str
    reason: str
    missing_tickets: tuple[str, ...] = ()
    unexpected_tickets: tuple[str, ...] = ()
    mismatched_tickets: tuple[str, ...] = ()


def _instant(value: object) -> datetime | None:
    if not isinstance(value, str) or not value:
        return None
    try:
        parsed = datetime.fromisoformat(value[:-1] + "+00:00" if value.endswith("Z") else value)
    except (TypeError, ValueError, OverflowError):
        return None
    if parsed.tzinfo is None:
        return None
    return parsed.astimezone(timezone.utc)


def _valid_decimal(value: object) -> bool:
    return isinstance(value, Decimal) and value.is_finite() and value > 0


def canonical_event_payload(event: TradeEvent) -> dict[str, object]:
    return {
        "event_id": event.event_id,
        "event_type": event.event_type,
        "ticket": event.ticket,
        "symbol": event.symbol,
        "side": event.side,
        "lots": str(event.lots),
        "occurred_at_utc": event.occurred_at_utc,
        "prev_sha256": event.prev_sha256,
    }


def event_sha256(event: TradeEvent) -> str:
    payload = json.dumps(
        canonical_event_payload(event), sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def verify_event_chain(
    events: object, expected_head_sha256: str | None = None
) -> tuple[bool, str]:
    """Verify digest links, chronological order, and basic ticket lifecycle."""
    try:
        if not isinstance(events, (tuple, list)):
            return False, "EVENT_SEQUENCE_INVALID"
        previous = GENESIS
        previous_time: datetime | None = None
        seen_ids: set[str] = set()
        open_tickets: dict[str, tuple[str, str, Decimal]] = {}

        for event in events:
            if not isinstance(event, TradeEvent):
                return False, "EVENT_INVALID"
            if (
                not isinstance(event.event_id, str)
                or not event.event_id
                or event.event_id in seen_ids
            ):
                return False, "EVENT_ID_DUPLICATE_OR_MISSING"
            if not isinstance(event.event_type, str) or event.event_type not in {
                "OPENED", "PARTIALLY_FILLED", "CLOSED", "MODIFIED"
            }:
                return False, "EVENT_TYPE_INVALID"
            if (
                not isinstance(event.ticket, str) or not event.ticket
                or not isinstance(event.symbol, str) or not event.symbol
                or not isinstance(event.side, str) or event.side not in {"BUY", "SELL"}
            ):
                return False, "EVENT_IDENTITY_INVALID"
            if not _valid_decimal(event.lots):
                return False, "EVENT_LOTS_INVALID"
            occurred = _instant(event.occurred_at_utc)
            if occurred is None:
                return False, "EVENT_TIME_INVALID"
            if previous_time is not None and occurred < previous_time:
                return False, "EVENT_ORDER_INVALID"
            if not isinstance(event.prev_sha256, str) or event.prev_sha256 != previous:
                return False, "EVENT_CHAIN_BROKEN"
            if not isinstance(event.event_sha256, str) or not _SHA256.fullmatch(
                event.event_sha256
            ):
                return False, "EVENT_DIGEST_INVALID"
            if event.event_sha256 != event_sha256(event):
                return False, "EVENT_DIGEST_MISMATCH"

            current = open_tickets.get(event.ticket)
            if event.event_type == "OPENED":
                if current is not None:
                    return False, "EVENT_TICKET_ALREADY_OPEN"
                open_tickets[event.ticket] = (event.symbol, event.side, event.lots)
            elif event.event_type == "PARTIALLY_FILLED":
                if current is None:
                    return False, "EVENT_TICKET_NOT_OPEN"
                if current[:2] != (event.symbol, event.side):
                    return False, "EVENT_IDENTITY_MUTATION"
                # PARTIALLY_FILLED.lots is the incremental fill, not the new total.
                open_tickets[event.ticket] = (event.symbol, event.side, current[2] + event.lots)
            elif event.event_type == "MODIFIED":
                if current is None:
                    return False, "EVENT_TICKET_NOT_OPEN"
                if current[:2] != (event.symbol, event.side):
                    return False, "EVENT_IDENTITY_MUTATION"
                open_tickets[event.ticket] = (event.symbol, event.side, event.lots)
            else:  # CLOSED
                if current is None:
                    return False, "EVENT_TICKET_NOT_OPEN"
                if current[:2] != (event.symbol, event.side):
                    return False, "EVENT_IDENTITY_MUTATION"
                if current[2] != event.lots:
                    return False, "EVENT_CLOSE_VOLUME_MISMATCH"
                del open_tickets[event.ticket]

            seen_ids.add(event.event_id)
            previous = event.event_sha256
            previous_time = occurred

        if expected_head_sha256 is None:
            return False, "EVENT_HEAD_MISSING"
        if not isinstance(expected_head_sha256, str) or expected_head_sha256 != previous:
            return False, "EVENT_HEAD_MISMATCH"
        return True, VALID
    except (ArithmeticError, AttributeError, KeyError, TypeError, ValueError, OverflowError):
        return False, "EVENT_MALFORMED_OR_UNSAFE"


def canonical_history_payload(snapshot: BrokerHistorySnapshot) -> dict[str, object]:
    return {
        "snapshot_id": snapshot.snapshot_id,
        "captured_at_utc": snapshot.captured_at_utc,
        "source": snapshot.source,
        "server": snapshot.server,
        "mode": snapshot.mode,
        "account_currency": snapshot.account_currency,
        "trades": [
            {
                "ticket": trade.ticket,
                "symbol": trade.symbol,
                "side": trade.side,
                "lots": str(trade.lots),
                "closed_at_utc": trade.closed_at_utc,
            }
            for trade in sorted(snapshot.trades, key=lambda item: item.ticket)
        ],
    }


def history_snapshot_sha256(snapshot: BrokerHistorySnapshot) -> str:
    payload = json.dumps(
        canonical_history_payload(snapshot), sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def _history_index(trades: object) -> tuple[dict[str, HistoryTrade] | None, str | None]:
    if not isinstance(trades, (tuple, list)):
        return None, "HISTORY_TRADE_INVALID"
    indexed: dict[str, HistoryTrade] = {}
    for trade in trades:
        if (
            not isinstance(trade, HistoryTrade)
            or not isinstance(trade.ticket, str) or not trade.ticket
            or not isinstance(trade.symbol, str) or not trade.symbol
            or not isinstance(trade.side, str) or trade.side not in {"BUY", "SELL"}
            or not _valid_decimal(trade.lots)
            or _instant(trade.closed_at_utc) is None
        ):
            return None, "HISTORY_TRADE_INVALID"
        if trade.ticket in indexed:
            return None, "DUPLICATE_TICKET"
        indexed[trade.ticket] = trade
    return indexed, None


def reconcile_closed_history(
    *,
    ledger_events: object,
    ledger_head_sha256: str,
    broker_snapshot: object,
    now_utc: str,
    max_age_seconds: int,
    expected_symbol: str,
    expected_server: str,
    expected_account_currency: str,
    expected_mode: str = "DEMO",
) -> LedgerResult:
    """Compare closed history to a fully anchored ledger; never authorizes execution."""
    try:
        if (
            isinstance(max_age_seconds, bool)
            or not isinstance(max_age_seconds, int)
            or max_age_seconds <= 0
        ):
            return LedgerResult(DENY, "MAX_AGE_INVALID")
        if not isinstance(expected_symbol, str) or not expected_symbol:
            return LedgerResult(DENY, "EXPECTED_SYMBOL_INVALID")
        if not isinstance(expected_server, str) or not expected_server:
            return LedgerResult(DENY, "EXPECTED_SERVER_INVALID")
        if expected_mode != "DEMO":
            return LedgerResult(DENY, "EXPECTED_MODE_NOT_DEMO")
        if not isinstance(expected_account_currency, str) or not expected_account_currency:
            return LedgerResult(DENY, "EXPECTED_CURRENCY_INVALID")
        if not isinstance(broker_snapshot, BrokerHistorySnapshot):
            return LedgerResult(DENY, "SNAPSHOT_MALFORMED")
        if not isinstance(broker_snapshot.snapshot_id, str) or not broker_snapshot.snapshot_id:
            return LedgerResult(DENY, "SNAPSHOT_ID_MISSING")
        if broker_snapshot.source != "BROKER_CLOSED_HISTORY_SNAPSHOT":
            return LedgerResult(DENY, "SNAPSHOT_SOURCE_UNVERIFIED")
        if (
            broker_snapshot.server != expected_server
            or broker_snapshot.mode != expected_mode
            or broker_snapshot.account_currency != expected_account_currency
        ):
            return LedgerResult(DENY, "SNAPSHOT_SCOPE_MISMATCH")

        now = _instant(now_utc)
        captured = _instant(broker_snapshot.captured_at_utc)
        if now is None or captured is None or captured > now:
            return LedgerResult(DENY, "SNAPSHOT_TIME_INVALID")
        if (now - captured).total_seconds() > max_age_seconds:
            return LedgerResult(DENY, "SNAPSHOT_STALE")

        actual, actual_problem = _history_index(broker_snapshot.trades)
        if actual_problem:
            return LedgerResult(DENY, actual_problem)
        if not isinstance(broker_snapshot.evidence_sha256, str) or not _SHA256.fullmatch(
            broker_snapshot.evidence_sha256
        ):
            return LedgerResult(DENY, "SNAPSHOT_DIGEST_INVALID")
        if broker_snapshot.evidence_sha256 != history_snapshot_sha256(broker_snapshot):
            return LedgerResult(DENY, "SNAPSHOT_DIGEST_MISMATCH")

        chain_ok, chain_reason = verify_event_chain(
            ledger_events, expected_head_sha256=ledger_head_sha256
        )
        if not chain_ok:
            if chain_reason == "EVENT_HEAD_MISMATCH":
                return LedgerResult(DENY, "LEDGER_HEAD_MISMATCH")
            return LedgerResult(DENY, chain_reason)

        closed = tuple(
            HistoryTrade(event.ticket, event.symbol, event.side, event.lots, event.occurred_at_utc)
            for event in ledger_events
            if event.event_type == "CLOSED"
        )
        expected, expected_problem = _history_index(closed)
        if expected_problem:
            return LedgerResult(DENY, "LEDGER_" + expected_problem)
        assert expected is not None and actual is not None

        # A broker snapshot cannot contain a close that happened after the
        # snapshot was captured, even if the close is still before now_utc.
        # Apply the same bound to the ledger side so matching future-dated
        # events cannot reconcile into a false success.
        for collection in (expected, actual):
            for trade in collection.values():
                closed_at = _instant(trade.closed_at_utc)
                if closed_at is None or closed_at > captured or closed_at > now:
                    return LedgerResult(DENY, "CLOSED_TRADE_AFTER_SNAPSHOT")
            if any(trade.symbol != expected_symbol for trade in collection.values()):
                return LedgerResult(DENY, "SYMBOL_MISMATCH")

        missing = tuple(sorted(set(expected) - set(actual)))
        unexpected = tuple(sorted(set(actual) - set(expected)))
        mismatched = tuple(
            sorted(ticket for ticket in set(expected) & set(actual) if expected[ticket] != actual[ticket])
        )
        if missing or unexpected or mismatched:
            return LedgerResult(
                DENY,
                "CLOSED_HISTORY_DIVERGENCE",
                missing_tickets=missing,
                unexpected_tickets=unexpected,
                mismatched_tickets=mismatched,
            )
        return LedgerResult(RECONCILED, "CLOSED_HISTORY_MATCH")
    except (ArithmeticError, AttributeError, KeyError, TypeError, ValueError, OverflowError):
        return LedgerResult(DENY, "MALFORMED_OR_UNSAFE_INPUT")
