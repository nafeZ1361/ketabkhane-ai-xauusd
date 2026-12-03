"""Tests for the append-only approval-record verifier.

The verifier is the only place that decides whether a record is intact and
whether it may be used. Both levels are pinned separately: integrity (tamper
evidence) and use (policy). A record that is intact but says nothing about its
phase, scope, expiry, prerequisites or single-use status must be unusable.
"""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest
from phase12_support import (
    EXPIRES,
    NOW,
    SERVER,
    SYMBOL,
    WINDOW_END,
    WINDOW_START,
    approval,
    chain,
    digest,
    risk_record,
    scope,
    seal,
)

from scripts import phase12_records as records

ROOT = Path(__file__).resolve().parents[2]


def use(record, **overrides):
    kwargs = dict(
        record_type="EXECUTION_AUTHORIZATION",
        phase=12,
        now_utc=NOW,
        window_start_utc=WINDOW_START,
        window_end_utc=WINDOW_END,
        symbol=SYMBOL,
        server=SERVER,
        chain_ids=("A-04", "A-06", "A-07"),
        consumed_digests=frozenset(),
    )
    kwargs.update(overrides)
    return records.authorize_for_use(record, **kwargs)


# --- canonical form -------------------------------------------------------


def test_digest_matches_the_writer_format() -> None:
    """Same bytes as scripts/record_approval.py: sort_keys, default separators."""

    import hashlib

    record = {"approval_id": "A-01", "note": "x", "scope": "y"}
    expected = "sha256:" + hashlib.sha256(
        json.dumps(record, sort_keys=True).encode("utf-8")
    ).hexdigest()
    assert records.record_digest(record) == expected


def test_canonical_body_excludes_only_the_digest() -> None:
    record = {"approval_id": "A-01", "record_sha256": "sha256:" + "0" * 64}
    assert records.canonical_body(record) == {"approval_id": "A-01"}


# --- integrity ------------------------------------------------------------


def test_sealed_record_is_intact() -> None:
    assert records.verify_integrity(approval("A-01")) == (True, records.VALID)


def test_tampered_body_is_rejected() -> None:
    record = approval("A-01")
    record["decision"] = "DENIED"
    assert records.verify_integrity(record) == (False, records.DIGEST_MISMATCH)


def test_missing_digest_is_rejected() -> None:
    record = approval("A-01")
    del record["record_sha256"]
    assert records.verify_integrity(record) == (False, records.MALFORMED)


def test_malformed_digest_is_rejected() -> None:
    record = approval("A-01")
    record["record_sha256"] = "sha256:not-hex"
    assert records.verify_integrity(record) == (False, records.NO_DIGEST)


def test_malformed_id_is_rejected() -> None:
    record = approval("A-01")
    record["approval_id"] = "A-1"
    assert records.verify_integrity(record) == (False, records.MALFORMED)


@pytest.mark.parametrize("value", [None, 1, "record", [], {}, True, object()])
def test_non_mapping_is_rejected_without_raising(value) -> None:
    assert records.verify_integrity(value) == (False, records.MALFORMED)


# --- chain ----------------------------------------------------------------


def test_complete_chain_verifies() -> None:
    chain_records, _risk = chain()
    assert records.verify_chain(chain_records) == (True, records.VALID)


def test_gap_is_tolerated_but_links_must_hold() -> None:
    """A-04/A-05 legitimately leave no record; the link must still be explicit."""

    first = approval("A-01", record_type="RISK_AUTHORIZATION", decision="ACCEPTED")
    later = approval("A-06", prev_sha256=str(first["record_sha256"]))
    assert records.verify_chain((first, later)) == (True, records.VALID)


def test_broken_link_is_rejected() -> None:
    first = approval("A-01")
    later = approval("A-02", prev_sha256="sha256:" + "0" * 64)
    assert records.verify_chain((first, later)) == (False, records.CHAIN_BROKEN)


def test_broken_parent_is_rejected_even_when_child_links_to_it() -> None:
    first = approval("A-01")
    first["decision"] = "DENIED"  # digest no longer matches
    later = approval("A-02", prev_sha256=str(first["record_sha256"]))
    assert records.verify_chain((first, later)) == (False, records.DIGEST_MISMATCH)


def test_duplicate_ids_are_rejected() -> None:
    first = approval("A-01")
    duplicate = seal(dict(first))
    assert records.verify_chain((first, duplicate)) == (False, records.ORDER)


def test_empty_chain_is_rejected() -> None:
    assert records.verify_chain(()) == (False, records.EMPTY_CHAIN)


# --- use ----------------------------------------------------------------


def test_well_formed_record_is_usable() -> None:
    chain_records, _risk = chain()
    ok, reason = use(chain_records[-1])
    assert (ok, reason) == (True, records.VALID)


def test_legacy_record_without_metadata_is_not_usable() -> None:
    record = json.loads((ROOT / "approvals" / "A-09.json").read_text(encoding="utf-8"))
    ok, reason = use(record, chain_ids=("A-01", "A-09"))
    assert ok is False
    assert reason == records.MALFORMED


def test_wrong_record_type_is_rejected() -> None:
    chain_records, _risk = chain()
    ok, reason = use(chain_records[-1], record_type="RISK_AUTHORIZATION")
    assert (ok, reason) == (False, records.WRONG_TYPE)


def test_wrong_phase_is_rejected() -> None:
    chain_records, _risk = chain()
    ok, reason = use(chain_records[-1], phase=11)
    assert (ok, reason) == (False, records.WRONG_PHASE)


def test_boolean_phase_is_rejected() -> None:
    record = seal(dict(chain()[0][-1], phase=True))
    ok, reason = use(record)
    assert ok is False


def test_expired_record_is_rejected() -> None:
    chain_records, _risk = chain(expires_utc="2026-12-02T00:00:00+00:00")
    ok, reason = use(chain_records[-1])
    assert (ok, reason) == (False, records.EXPIRED)


def test_expiry_equal_to_grant_is_rejected() -> None:
    record = seal(dict(chain()[0][-1], expires_utc=EXPIRES, granted_utc=EXPIRES))
    ok, reason = use(record)
    assert (ok, reason) == (False, records.MALFORMED)


def test_naive_instant_is_rejected() -> None:
    record = seal(dict(chain()[0][-1], expires_utc="2026-12-10T00:00:00"))
    ok, reason = use(record)
    assert (ok, reason) == (False, records.MALFORMED)


def test_inverted_scope_window_is_rejected() -> None:
    record = seal(
        dict(
            chain()[0][-1],
            scope=scope(start="2026-12-10T00:00:00+00:00", end="2026-12-01T00:00:00+00:00"),
        )
    )
    ok, reason = use(record)
    assert (ok, reason) == (False, records.SCOPE_INVALID)


def test_scope_symbol_mismatch_is_rejected() -> None:
    chain_records, _risk = chain(record_scope=scope(symbol="GOLD"))
    ok, reason = use(chain_records[-1])
    assert (ok, reason) == (False, records.SCOPE_MISMATCH)


def test_request_outside_approved_window_is_rejected() -> None:
    chain_records, _risk = chain()
    ok, reason = use(
        chain_records[-1],
        window_start_utc=NOW - timedelta(hours=3),
        window_end_utc=NOW + timedelta(hours=1),
    )
    assert (ok, reason) == (False, records.WINDOW_MISMATCH)


def test_unmet_prerequisite_is_rejected() -> None:
    record = approval("A-02", prerequisites=("A-04",))
    ok, reason = use(record, chain_ids=("A-01", "A-02"))
    assert (ok, reason) == (False, records.PREREQUISITE_UNMET)


def test_prerequisites_must_be_a_list_of_strings() -> None:
    record = seal(dict(chain()[0][-1], prerequisites="A-01"))
    ok, reason = use(record)
    assert (ok, reason) == (False, records.MALFORMED)


def test_single_use_record_cannot_be_replayed() -> None:
    chain_records, _risk = chain(single_use=True)
    ok, reason = use(
        chain_records[-1], consumed_digests=frozenset({str(chain_records[-1]["record_sha256"])})
    )
    assert (ok, reason) == (False, records.REPLAY)


def test_non_single_use_record_may_be_reused() -> None:
    chain_records, _risk = chain(single_use=False)
    ok, reason = use(
        chain_records[-1], consumed_digests=frozenset({str(chain_records[-1]["record_sha256"])})
    )
    assert (ok, reason) == (True, records.VALID)


def test_integer_looking_single_use_is_rejected() -> None:
    record = seal(dict(chain()[0][-1], single_use=1))
    ok, reason = use(record)
    assert (ok, reason) == (False, records.MALFORMED)


def test_denied_execution_record_is_rejected() -> None:
    record = seal(dict(chain()[0][-1], decision="DENIED"))
    ok, reason = use(record)
    assert (ok, reason) == (False, records.NOT_GRANTED)


def test_accepted_execution_record_is_rejected() -> None:
    record = seal(dict(chain()[0][-1], decision="ACCEPTED"))
    ok, reason = use(record)
    assert (ok, reason) == (False, records.NOT_GRANTED)


def test_denied_risk_record_is_rejected() -> None:
    record = risk_record("A-01", decision="DENIED")
    ok, reason = use(record, record_type="RISK_AUTHORIZATION", chain_ids=("A-01",))
    assert (ok, reason) == (False, records.NOT_GRANTED)


@pytest.mark.parametrize(
    "junk",
    [None, 0, "", [], {}, True, object(), {"approval_id": "A-01"}],
)
def test_junk_never_raises(junk) -> None:
    ok, reason = use(junk)
    assert ok is False
    assert isinstance(reason, str) and reason


def test_real_repository_chain_verifies() -> None:
    from scripts.phase12_gate import load_chain

    ordered, ok, reason = load_chain(ROOT / "approvals")
    assert ok is True, reason
    assert records.chain_ids(ordered) == (
        "A-01",
        "A-02",
        "A-03",
        "A-06",
        "A-07",
        "A-08",
        "A-09",
    )


def test_sort_records_places_unparseable_ids_last() -> None:
    bad = {"approval_id": "not-an-id", "record_sha256": "x", "prev_sha256": "GENESIS"}
    good = approval("A-02")
    assert records.sort_records([bad, good]) == [good, bad]


def test_naive_now_is_rejected() -> None:
    chain_records, _risk = chain()
    ok, reason = use(chain_records[-1], now_utc=datetime(2026, 12, 3, 12, 0))
    assert (ok, reason) == (False, records.MALFORMED)


def test_parse_instant_requires_offset() -> None:
    assert records.parse_instant("2026-12-03T12:00:00Z") == datetime(
        2026, 12, 3, 12, 0, tzinfo=timezone.utc
    )
    assert records.parse_instant("2026-12-03T12:00:00") is None
    assert records.parse_instant("not-a-date") is None
    assert records.parse_instant(None) is None


def test_record_is_not_usable_before_its_grant_time() -> None:
    record = seal(dict(chain()[0][-1], granted_utc="2026-12-03T13:00:00+00:00"))
    ok, reason = use(record)
    assert (ok, reason) == (False, records.NOT_YET_GRANTED)


def test_a04_record_requires_exact_read_only_field_set():
    account_record = chain()[0][0]
    assert records.use_metadata_problem(
        account_record, record_type="ACCOUNT_DATA_AUTHORIZATION", phase=12
    ) is None
    altered = dict(account_record)
    altered["scope"] = dict(account_record["scope"])
    altered["scope"]["fields"] = ["equity"]
    altered = seal(altered)
    assert records.use_metadata_problem(
        altered, record_type="ACCOUNT_DATA_AUTHORIZATION", phase=12
    ) == records.SCOPE_INVALID


def test_a04_record_is_not_an_execution_or_risk_authorization():
    account_record = chain()[0][0]
    assert records.use_metadata_problem(
        account_record, record_type="EXECUTION_AUTHORIZATION", phase=12
    ) == records.WRONG_TYPE
    assert records.use_metadata_problem(
        account_record, record_type="RISK_AUTHORIZATION", phase=12
    ) == records.WRONG_TYPE


def test_a04_requires_explicit_history_window():
    account_record = chain()[0][0]
    altered = dict(account_record)
    altered["scope"] = dict(account_record["scope"])
    altered["scope"].pop("history_window_start_utc")
    altered = seal(altered)
    assert records.use_metadata_problem(
        altered, record_type="ACCOUNT_DATA_AUTHORIZATION", phase=12
    ) == records.SCOPE_INVALID


def test_a04_requires_explicit_positive_snapshot_freshness():
    account_record = chain()[0][0]
    altered = dict(account_record)
    altered["scope"] = dict(account_record["scope"])
    altered["scope"].pop("max_snapshot_age_seconds")
    altered = seal(altered)
    assert records.use_metadata_problem(
        altered, record_type="ACCOUNT_DATA_AUTHORIZATION", phase=12
    ) == records.SCOPE_INVALID


def test_a04_rejects_boolean_snapshot_freshness():
    account_record = chain()[0][0]
    altered = dict(account_record)
    altered["scope"] = dict(account_record["scope"])
    altered["scope"]["max_snapshot_age_seconds"] = True
    altered = seal(altered)
    assert records.use_metadata_problem(
        altered, record_type="ACCOUNT_DATA_AUTHORIZATION", phase=12
    ) == records.SCOPE_INVALID
