"""Offline Phase 12 append-only exposure/event ledger contract.

Pure stdlib validation. No MT5, broker I/O, account-financial reads, network,
filesystem writes, or order operations.

The ledger is evidence: each event links to the previous event digest.
Reconciliation compares the ledger's closed-trade set with an independently
captured broker-history snapshot. Any missing, unexpected, duplicate, malformed,
out-of-order, or divergent evidence fails closed.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal
from typing import Iterable


GENESIS = "GENESIS"
VALID = "VALID"
DENY = "DENY"
RECONCILED = "RECONCILED"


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
    except ValueError:
        return None
    if parsed.tzinfo is None:
        return None
    return parsed.astimezone(timezone.utc)


def _valid_decimal(value: object, positive: bool = True) -> bool:
    return (
        isinstance(value, Decimal)
        and value.is_finite()
        and (value > 0 if positive else value >= 0)
    )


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


def verify_event_chain(\n    events: Iterable[TradeEvent], expected_head_sha256: str | None = None\n) -> tuple[bool, str]:
    ordered = tuple(events)
    previous = GENESIS
    seen: set[str] = set()
    for event in ordered:
        if not isinstance(event, TradeEvent):
            return False, "EVENT_INVALID"
        if not event.event_id or event.event_id in seen:
            return False, "EVENT_ID_DUPLICATE_OR_MISSING"
        if event.event_type not in {"OPENED", "CLOSED", "MODIFIED"}:
            return False, "EVENT_TYPE_INVALID"
        if not event.ticket or not event.symbol or event.side not in {"BUY", "SELL"}:
            return False, "EVENT_IDENTITY_INVALID"
        if not _valid_decimal(event.lots):
            return False, "EVENT_LOTS_INVALID"
        if _instant(event.occurred_at_utc) is None:
            return False, "EVENT_TIME_INVALID"
        if event.prev_sha256 != previous:
            return False, "EVENT_CHAIN_BROKEN"
        if event.event_sha256 != event_sha256(event):
            return False, "EVENT_DIGEST_MISMATCH"
        seen.add(event.event_id)
        previous = event.event_sha256
    return True, "VALID"


def canonical_history_payload(snapshot: BrokerHistorySnapshot) -> dict[str, object]:
    return {
        "snapshot_id": snapshot.snapshot_id,
        "captured_at_utc": snapshot.captured_at_utc,
        "source": snapshot.source,
        "trades": [
            {
                "ticket": t.ticket,
                "symbol": t.symbol,
                "side": t.side,
                "lots": str(t.lots),
                "closed_at_utc": t.closed_at_utc,
            }
            for t in snapshot.trades
        ],
    }


def history_snapshot_sha256(snapshot: BrokerHistorySnapshot) -> str:
    payload = json.dumps(
        canonical_history_payload(snapshot), sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def _history_index(
    trades: Iterable[HistoryTrade],
) -> tuple[dict[str, HistoryTrade] | None, str | None]:
    indexed: dict[str, HistoryTrade] = {}
    for trade in trades:
        if (
            not isinstance(trade, HistoryTrade)
            or not trade.ticket
            or not trade.symbol
            or trade.side not in {"BUY", "SELL"}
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
    ledger_events: tuple[TradeEvent, ...],
    broker_snapshot: BrokerHistorySnapshot,
    now_utc: str,
    max_age_seconds: int,
    expected_symbol: str,
) -> LedgerResult:
    """Reconcile closed ledger events against an independent broker history snapshot.

    The function returns evidence status only; it never authorizes execution.
    """
    if (
        isinstance(max_age_seconds, bool)
        or not isinstance(max_age_seconds, int)
        or max_age_seconds <= 0
    ):
        return LedgerResult(DENY, "MAX_AGE_INVALID")
    now = _instant(now_utc)
    captured = _instant(broker_snapshot.captured_at_utc)
    if now is None or captured is None or captured > now:
        return LedgerResult(DENY, "SNAPSHOT_TIME_INVALID")
    if (now - captured).total_seconds() > max_age_seconds:
        return LedgerResult(DENY, "SNAPSHOT_STALE")
    if broker_snapshot.source != "BROKER_CLOSED_HISTORY_SNAPSHOT":
        return LedgerResult(DENY, "SNAPSHOT_SOURCE_UNVERIFIED")
    if broker_snapshot.evidence_sha256 != history_snapshot_sha256(broker_snapshot):
        return LedgerResult(DENY, "SNAPSHOT_DIGEST_MISMATCH")

    chain_ok, chain_reason = verify_event_chain(ledger_events)
    if not chain_ok:
        return LedgerResult(DENY, chain_reason)

    closed = tuple(
        HistoryTrade(e.ticket, e.symbol, e.side, e.lots, e.occurred_at_utc)
        for e in ledger_events
        if e.event_type == "CLOSED"
    )
    expected, expected_problem = _history_index(closed)
    actual, actual_problem = _history_index(broker_snapshot.trades)
    if expected_problem:
        return LedgerResult(DENY, "LEDGER_" + expected_problem)
    if actual_problem:
        return LedgerResult(DENY, actual_problem)
    assert expected is not None and actual is not None

    for collection in (expected, actual):
        if any(t.symbol != expected_symbol for t in collection.values()):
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
