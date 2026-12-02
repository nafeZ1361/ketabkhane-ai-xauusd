from dataclasses import replace
from decimal import Decimal as D

from scripts.phase12_exposure_reconciliation import (
    BrokerPositionSnapshot,
    PositionRef,
    RECONCILED,
    DENY,
    reconcile_exposure,
    snapshot_sha256,
)


def fixtures():
    p = PositionRef("1001", "XAUUSD.", "BUY", D("0.01"))
    s = BrokerPositionSnapshot(
        "snap-1", "2026-12-03T10:00:00Z", "BROKER_POSITION_SNAPSHOT",
        (p,), "",
    )
    s = replace(s, evidence_sha256=snapshot_sha256(s))
    return p, s


def test_matching_snapshot_reconciles():
    p, s = fixtures()
    assert reconcile_exposure(
        expected_positions=(p,), broker_snapshot=s,
        now_utc="2026-12-03T10:01:00Z", max_age_seconds=300,
        expected_symbol="XAUUSD.",
    ).status == RECONCILED


def test_stale_snapshot_denied():
    p, s = fixtures()
    assert reconcile_exposure(
        expected_positions=(p,), broker_snapshot=s,
        now_utc="2026-12-03T10:06:01Z", max_age_seconds=300,
        expected_symbol="XAUUSD.",
    ).reason == "SNAPSHOT_STALE"


def test_digest_tamper_denied():
    p, s = fixtures()
    assert reconcile_exposure(
        expected_positions=(p,), broker_snapshot=replace(s, evidence_sha256="0"*64),
        now_utc="2026-12-03T10:01:00Z", max_age_seconds=300,
        expected_symbol="XAUUSD.",
    ).reason == "SNAPSHOT_DIGEST_MISMATCH"


def test_wrong_source_denied():
    p, s = fixtures()
    assert reconcile_exposure(
        expected_positions=(p,), broker_snapshot=replace(s, source="INTERNAL_LEDGER"),
        now_utc="2026-12-03T10:01:00Z", max_age_seconds=300,
        expected_symbol="XAUUSD.",
    ).reason == "SNAPSHOT_SOURCE_UNVERIFIED"


def test_missing_ticket_denied():
    p, s = fixtures()
    actual = replace(s, positions=())
    actual = replace(actual, evidence_sha256=snapshot_sha256(actual))
    result = reconcile_exposure(
        expected_positions=(p,), broker_snapshot=actual,
        now_utc="2026-12-03T10:01:00Z", max_age_seconds=300,
        expected_symbol="XAUUSD.",
    )
    assert result.reason == "EXPOSURE_DIVERGENCE"
    assert result.missing_tickets == ("1001",)


def test_unexpected_ticket_denied():
    p, s = fixtures()
    q = PositionRef("1002", "XAUUSD.", "SELL", D("0.01"))
    actual = replace(s, positions=(p, q))
    actual = replace(actual, evidence_sha256=snapshot_sha256(actual))
    result = reconcile_exposure(
        expected_positions=(p,), broker_snapshot=actual,
        now_utc="2026-12-03T10:01:00Z", max_age_seconds=300,
        expected_symbol="XAUUSD.",
    )
    assert result.reason == "EXPOSURE_DIVERGENCE"
    assert result.unexpected_tickets == ("1002",)


def test_position_mutation_denied():
    p, s = fixtures()
    actual = replace(s, positions=(replace(p, lots=D("0.02")),))
    actual = replace(actual, evidence_sha256=snapshot_sha256(actual))
    result = reconcile_exposure(
        expected_positions=(p,), broker_snapshot=actual,
        now_utc="2026-12-03T10:01:00Z", max_age_seconds=300,
        expected_symbol="XAUUSD.",
    )
    assert result.reason == "EXPOSURE_DIVERGENCE"
    assert result.mismatched_tickets == ("1001",)


def test_duplicate_ticket_denied():
    p, s = fixtures()
    actual = replace(s, positions=(p, p))
    actual = replace(actual, evidence_sha256=snapshot_sha256(actual))
    assert reconcile_exposure(
        expected_positions=(), broker_snapshot=actual,
        now_utc="2026-12-03T10:01:00Z", max_age_seconds=300,
        expected_symbol="XAUUSD.",
    ).reason == "DUPLICATE_TICKET"


def test_invalid_position_denied():
    p, s = fixtures()
    actual = replace(s, positions=(replace(p, lots=D("0")),))
    actual = replace(actual, evidence_sha256=snapshot_sha256(actual))
    assert reconcile_exposure(
        expected_positions=(), broker_snapshot=actual,
        now_utc="2026-12-03T10:01:00Z", max_age_seconds=300,
        expected_symbol="XAUUSD.",
    ).reason == "BROKER_POSITION_INVALID"


def test_symbol_mismatch_denied():
    p, s = fixtures()
    q = replace(p, symbol="XAGUSD.")
    actual = replace(s, positions=(q,))
    actual = replace(actual, evidence_sha256=snapshot_sha256(actual))
    assert reconcile_exposure(
        expected_positions=(), broker_snapshot=actual,
        now_utc="2026-12-03T10:01:00Z", max_age_seconds=300,
        expected_symbol="XAUUSD.",
    ).reason == "SYMBOL_MISMATCH"


def test_bad_timestamp_denied():
    p, s = fixtures()
    assert reconcile_exposure(
        expected_positions=(p,), broker_snapshot=replace(s, captured_at_utc="not-a-time"),
        now_utc="2026-12-03T10:01:00Z", max_age_seconds=300,
        expected_symbol="XAUUSD.",
    ).reason == "SNAPSHOT_TIME_INVALID"


def test_never_returns_execution_admission():
    p, s = fixtures()
    result = reconcile_exposure(
        expected_positions=(p,), broker_snapshot=s,
        now_utc="2026-12-03T10:01:00Z", max_age_seconds=300,
        expected_symbol="XAUUSD.",
    )
    assert result.status not in {"PASS", "ALLOW", "EXECUTE"}
