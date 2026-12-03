from dataclasses import asdict, replace
from decimal import Decimal as D

from scripts.phase12_event_ledger import (
    BrokerHistorySnapshot,
    HistoryTrade,
    TradeEvent,
    DENY,
    RECONCILED,
    event_sha256,
    history_snapshot_sha256,
    reconcile_closed_history,
    verify_event_chain,
)


def event(event_id, event_type, ticket="1001", prev="GENESIS"):
    e = TradeEvent(
        event_id, event_type, ticket, "XAUUSD.", "BUY", D("0.01"),
        "2026-12-03T10:00:00Z", prev, "",
    )
    return replace(e, event_sha256=event_sha256(e))


def history(trades):
    s = BrokerHistorySnapshot(
        "hist-1", "2026-12-03T10:01:00Z",
        "BROKER_CLOSED_HISTORY_SNAPSHOT", "AronMarkets-Demo", "DEMO", "USD",
        tuple(trades), "",
    )
    return replace(s, evidence_sha256=history_snapshot_sha256(s))


def test_valid_chain():
    a = event("e1", "OPENED")
    b = event("e2", "CLOSED", prev=a.event_sha256)
    assert verify_event_chain((a, b), b.event_sha256) == (True, "VALID")


def test_partial_fills_accumulate_and_reconcile_to_closed_volume():
    opened = event("e1", "OPENED")
    first_fill = replace(opened, event_id="e2", lots=D("0.02"), event_type="OPENED")
    first_fill = replace(first_fill, prev_sha256=opened.event_sha256)
    first_fill = replace(first_fill, event_sha256=event_sha256(first_fill))
    second_fill = replace(
        event("e3", "PARTIALLY_FILLED", prev=first_fill.event_sha256),
        lots=D("0.03"),
    )
    second_fill = replace(second_fill, event_sha256=event_sha256(second_fill))
    closed = replace(
        event("e4", "CLOSED", prev=second_fill.event_sha256),
        lots=D("0.05"),
    )
    closed = replace(closed, event_sha256=event_sha256(closed))
    broker = history((
        HistoryTrade("1001", "XAUUSD.", "BUY", D("0.05"), "2026-12-03T10:00:00Z"),
    ))
    result = reconcile_closed_history(
        ledger_events=(opened, first_fill, second_fill, closed),
        ledger_head_sha256=closed.event_sha256, broker_snapshot=broker,
        now_utc="2026-12-03T10:02:00Z", max_age_seconds=300,
        expected_symbol="XAUUSD.", expected_server="AronMarkets-Demo",
        expected_account_currency="USD",
    )
    assert result.status == RECONCILED


def test_partial_fill_without_open_ticket_is_denied():
    fill = event("e1", "PARTIALLY_FILLED")
    assert verify_event_chain((fill,), fill.event_sha256) == (False, "EVENT_TICKET_NOT_OPEN")


def test_chain_tamper_denied():
    a = event("e1", "OPENED")
    b = replace(event("e2", "CLOSED", prev=a.event_sha256), event_sha256="0" * 64)
    assert verify_event_chain((a, b)) == (False, "EVENT_DIGEST_MISMATCH")


def test_chain_link_mutation_denied():
    a = event("e1", "OPENED")
    b = event("e2", "CLOSED", prev="0" * 64)
    assert verify_event_chain((a, b), b.event_sha256)[1] == "EVENT_CHAIN_BROKEN"


def test_duplicate_event_id_denied():
    a = event("e1", "OPENED")
    b = event("e1", "CLOSED", prev=a.event_sha256)
    assert verify_event_chain((a, b), b.event_sha256)[1] == "EVENT_ID_DUPLICATE_OR_MISSING"


def test_invalid_event_time_denied():
    a = replace(event("e1", "OPENED"), occurred_at_utc="bad")
    a = replace(a, event_sha256=event_sha256(a))
    assert verify_event_chain((a,), a.event_sha256)[1] == "EVENT_TIME_INVALID"


def test_matching_closed_history_reconciles():
    a = event("e1", "OPENED")
    b = event("e2", "CLOSED", prev=a.event_sha256)
    h = history((HistoryTrade("1001", "XAUUSD.", "BUY", D("0.01"), "2026-12-03T10:00:00Z"),))
    result = reconcile_closed_history(
        ledger_events=(a, b), ledger_head_sha256=b.event_sha256, broker_snapshot=h,
        now_utc="2026-12-03T10:02:00Z", max_age_seconds=300,
        expected_symbol="XAUUSD.", expected_server="AronMarkets-Demo",
        expected_account_currency="USD",
    )
    assert result.status == RECONCILED


def test_stale_history_denied():
    a = event("e1", "OPENED")
    b = event("e2", "CLOSED", prev=a.event_sha256)
    h = history((HistoryTrade("1001", "XAUUSD.", "BUY", D("0.01"), "2026-12-03T10:00:00Z"),))
    assert reconcile_closed_history(
        ledger_events=(a, b), ledger_head_sha256=b.event_sha256, broker_snapshot=h,
        now_utc="2026-12-03T10:06:01Z", max_age_seconds=300,
        expected_symbol="XAUUSD.", expected_server="AronMarkets-Demo",
        expected_account_currency="USD",
    ).reason == "SNAPSHOT_STALE"


def test_history_digest_tamper_denied():
    h = history(())
    assert reconcile_closed_history(
        ledger_events=(), ledger_head_sha256="GENESIS", broker_snapshot=replace(h, evidence_sha256="0"*64),
        now_utc="2026-12-03T10:02:00Z", max_age_seconds=300,
        expected_symbol="XAUUSD.", expected_server="AronMarkets-Demo",
        expected_account_currency="USD",
    ).reason == "SNAPSHOT_DIGEST_MISMATCH"


def test_wrong_history_source_denied():
    h = history(())
    assert reconcile_closed_history(
        ledger_events=(), ledger_head_sha256="GENESIS", broker_snapshot=replace(h, source="INTERNAL_LEDGER"),
        now_utc="2026-12-03T10:02:00Z", max_age_seconds=300,
        expected_symbol="XAUUSD.", expected_server="AronMarkets-Demo",
        expected_account_currency="USD",
    ).reason == "SNAPSHOT_SOURCE_UNVERIFIED"


def test_missing_closed_ticket_denied():
    a = event("e1", "OPENED")
    b = event("e2", "CLOSED", prev=a.event_sha256)
    h = history(())
    result = reconcile_closed_history(
        ledger_events=(a, b), ledger_head_sha256=b.event_sha256, broker_snapshot=h,
        now_utc="2026-12-03T10:02:00Z", max_age_seconds=300,
        expected_symbol="XAUUSD.", expected_server="AronMarkets-Demo",
        expected_account_currency="USD",
    )
    assert result.reason == "CLOSED_HISTORY_DIVERGENCE"
    assert result.missing_tickets == ("1001",)


def test_unexpected_closed_ticket_denied():
    a = event("e1", "OPENED")
    b = event("e2", "CLOSED", ticket="1001", prev=a.event_sha256)
    q = HistoryTrade("1002", "XAUUSD.", "SELL", D("0.01"), "2026-12-03T10:00:00Z")
    h = history((q,))
    result = reconcile_closed_history(
        ledger_events=(a, b), ledger_head_sha256=b.event_sha256, broker_snapshot=h,
        now_utc="2026-12-03T10:02:00Z", max_age_seconds=300,
        expected_symbol="XAUUSD.", expected_server="AronMarkets-Demo",
        expected_account_currency="USD",
    )
    assert result.unexpected_tickets == ("1002",)


def test_closed_trade_mutation_denied():
    a = event("e1", "OPENED")
    b = event("e2", "CLOSED", prev=a.event_sha256)
    q = HistoryTrade("1001", "XAUUSD.", "BUY", D("0.02"), "2026-12-03T10:00:00Z")
    h = history((q,))
    result = reconcile_closed_history(
        ledger_events=(a, b), ledger_head_sha256=b.event_sha256, broker_snapshot=h,
        now_utc="2026-12-03T10:02:00Z", max_age_seconds=300,
        expected_symbol="XAUUSD.", expected_server="AronMarkets-Demo",
        expected_account_currency="USD",
    )
    assert result.mismatched_tickets == ("1001",)


def test_invalid_history_trade_denied():
    h = history((HistoryTrade("1001", "XAUUSD.", "BUY", D("0"), "2026-12-03T10:00:00Z"),))
    assert reconcile_closed_history(
        ledger_events=(), ledger_head_sha256="GENESIS", broker_snapshot=h,
        now_utc="2026-12-03T10:02:00Z", max_age_seconds=300,
        expected_symbol="XAUUSD.", expected_server="AronMarkets-Demo",
        expected_account_currency="USD",
    ).reason == "HISTORY_TRADE_INVALID"


def test_wrong_symbol_denied():
    q = HistoryTrade("1001", "XAGUSD.", "BUY", D("0.01"), "2026-12-03T10:00:00Z")
    h = history((q,))
    assert reconcile_closed_history(
        ledger_events=(), ledger_head_sha256="GENESIS", broker_snapshot=h,
        now_utc="2026-12-03T10:02:00Z", max_age_seconds=300,
        expected_symbol="XAUUSD.", expected_server="AronMarkets-Demo",
        expected_account_currency="USD",
    ).reason == "SYMBOL_MISMATCH"


def test_closed_trade_after_snapshot_denied():
    a = event("e1", "OPENED")
    closed = replace(
        event("e2", "CLOSED", prev=a.event_sha256),
        occurred_at_utc="2026-12-03T10:03:00Z",
    )
    closed = replace(closed, event_sha256=event_sha256(closed))
    q = HistoryTrade("1001", "XAUUSD.", "BUY", D("0.01"), "2026-12-03T10:03:00Z")
    h = history((q,))
    result = reconcile_closed_history(
        ledger_events=(a, closed), ledger_head_sha256=closed.event_sha256,
        broker_snapshot=h, now_utc="2026-12-03T10:04:00Z",
        max_age_seconds=300, expected_symbol="XAUUSD.",
        expected_server="AronMarkets-Demo", expected_account_currency="USD",
    )
    assert result.status == DENY
    assert result.reason == "CLOSED_TRADE_AFTER_SNAPSHOT"


def test_future_snapshot_denied():
    h = replace(history(()), captured_at_utc="2026-12-03T10:03:00Z")
    h = replace(h, evidence_sha256=history_snapshot_sha256(h))
    assert reconcile_closed_history(
        ledger_events=(), ledger_head_sha256="GENESIS", broker_snapshot=h,
        now_utc="2026-12-03T10:02:00Z", max_age_seconds=300,
        expected_symbol="XAUUSD.", expected_server="AronMarkets-Demo",
        expected_account_currency="USD",
    ).reason == "SNAPSHOT_TIME_INVALID"


def test_result_never_admits_execution():
    assert reconcile_closed_history(
        ledger_events=(), ledger_head_sha256="GENESIS", broker_snapshot=history(()),
        now_utc="2026-12-03T10:02:00Z", max_age_seconds=300,
        expected_symbol="XAUUSD.", expected_server="AronMarkets-Demo",
        expected_account_currency="USD",
    ).status not in {"PASS", "ALLOW", "EXECUTE"}


def test_missing_head_anchor_denied():
    a = event("e1", "OPENED")
    b = event("e2", "CLOSED", prev=a.event_sha256)
    h = history(())
    assert reconcile_closed_history(
        ledger_events=(a, b), ledger_head_sha256="GENESIS",
        broker_snapshot=h, now_utc="2026-12-03T10:02:00Z",
        max_age_seconds=300, expected_symbol="XAUUSD.", expected_server="AronMarkets-Demo",
        expected_account_currency="USD",
    ).reason == "LEDGER_HEAD_MISMATCH"


def test_head_anchor_mutation_denied():
    a = event("e1", "OPENED")
    b = event("e2", "CLOSED", prev=a.event_sha256)
    h = history((HistoryTrade("1001", "XAUUSD.", "BUY", D("0.01"), "2026-12-03T10:00:00Z"),))
    assert reconcile_closed_history(
        ledger_events=(a, b), ledger_head_sha256=a.event_sha256,
        broker_snapshot=h, now_utc="2026-12-03T10:02:00Z",
        max_age_seconds=300, expected_symbol="XAUUSD.", expected_server="AronMarkets-Demo",
        expected_account_currency="USD",
    ).reason == "LEDGER_HEAD_MISMATCH"

def test_wrong_history_server_denied():
    h = replace(history(()), server="Other-Demo")
    h = replace(h, evidence_sha256=history_snapshot_sha256(h))
    assert reconcile_closed_history(
        ledger_events=(), ledger_head_sha256="GENESIS", broker_snapshot=h,
        now_utc="2026-12-03T10:02:00Z", max_age_seconds=300,
        expected_symbol="XAUUSD.", expected_server="AronMarkets-Demo",
        expected_account_currency="USD",
    ).reason == "SNAPSHOT_SCOPE_MISMATCH"


def test_wrong_history_mode_denied():
    h = replace(history(()), mode="LIVE")
    h = replace(h, evidence_sha256=history_snapshot_sha256(h))
    assert reconcile_closed_history(
        ledger_events=(), ledger_head_sha256="GENESIS", broker_snapshot=h,
        now_utc="2026-12-03T10:02:00Z", max_age_seconds=300,
        expected_symbol="XAUUSD.", expected_server="AronMarkets-Demo",
        expected_account_currency="USD",
    ).reason == "SNAPSHOT_SCOPE_MISMATCH"


def test_malformed_snapshot_denied():
    assert reconcile_closed_history(
        ledger_events=(), ledger_head_sha256="GENESIS", broker_snapshot=None,
        now_utc="2026-12-03T10:02:00Z", max_age_seconds=300,
        expected_symbol="XAUUSD.", expected_server="AronMarkets-Demo",
        expected_account_currency="USD",
    ).reason == "SNAPSHOT_MALFORMED"


def test_malformed_event_sequence_denied():
    assert verify_event_chain(None) == (False, "EVENT_SEQUENCE_INVALID")


def test_unhashable_event_side_denied_without_exception():
    a = replace(event("e1", "OPENED"), side=[])
    a = replace(a, event_sha256="0" * 64)
    assert verify_event_chain((a,)) == (False, "EVENT_IDENTITY_INVALID")


def test_non_monotonic_event_time_denied():
    a = event("e1", "OPENED")
    b = replace(event("e2", "CLOSED", prev=a.event_sha256), occurred_at_utc="2026-12-03T09:59:00Z")
    b = replace(b, event_sha256=event_sha256(b))
    assert verify_event_chain((a, b), b.event_sha256) == (False, "EVENT_ORDER_INVALID")


def test_missing_expected_head_is_denied_even_for_consistent_chain():
    a = event("e1", "OPENED")
    assert verify_event_chain((a,), None) == (False, "EVENT_HEAD_MISSING")
    assert verify_event_chain((), None) == (False, "EVENT_HEAD_MISSING")


def test_persisted_event_chain_survives_restart_round_trip():
    a = event("e1", "OPENED")
    b = event("e2", "CLOSED", prev=a.event_sha256)
    # Simulate writing the event rows and checkpoint, then loading them in a new process.
    persisted_rows = [asdict(a), asdict(b)]
    restored = tuple(TradeEvent(**row) for row in persisted_rows)
    restored_head = restored[-1].event_sha256
    assert verify_event_chain(restored, restored_head) == (True, "VALID")
