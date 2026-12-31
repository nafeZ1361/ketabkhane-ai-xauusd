"""Append-only approval records: canonical digest, chain and use authorization.

This module is a pure function library (stdlib only, no filesystem access in the
verification paths). It exists so that the Phase 12 boundary can *recompute*
evidence from record bytes instead of accepting caller-supplied booleans.

Two levels are kept deliberately separate:

``verify_integrity`` / ``verify_chain``
    Tamper evidence. Answers "does this record hash to its own digest, and does
    each record link to its predecessor?". A valid digest is *not* proof of
    human identity and never of authorization by itself.

``authorize_for_use``
    Policy. Answers "may this verified record be used, now, for this phase, for
    this scope, by this request, and has it not been replayed yet?". Anything
    the record does not state explicitly is a denial, never a default.

Records written before this schema existed (A-01 .. A-09) still verify at the
integrity level; they are *not* usable as execution authorization because they
lack the machine-checkable fields this module requires. That asymmetry is
intentional and fail-closed: absent metadata is a denial, not an exemption.
"""

from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timezone
from typing import Any, Iterable, Mapping

GENESIS = "GENESIS"
DIGEST_PREFIX = "sha256:"
_DIGEST_RE = re.compile(r"^sha256:[0-9a-f]{64}$")
_ID_RE = re.compile(r"^A-[0-9]{2}$")

RECORD_TYPES = frozenset({"ACCOUNT_DATA_AUTHORIZATION", "EXECUTION_AUTHORIZATION", "RISK_AUTHORIZATION"})
DECISIONS = frozenset({"GRANTED", "DENIED", "ACCEPTED"})
MODES = frozenset({"DEMO"})

INTEGRITY_KEYS = ("approval_id", "prev_sha256", "record_sha256")
USE_KEYS = (
    "approval_id",
    "record_type",
    "phase",
    "decision",
    "scope",
    "granted_utc",
    "expires_utc",
    "prerequisites",
    "single_use",
    "prev_sha256",
    "record_sha256",
)
SCOPE_KEYS = (
    "symbol",
    "server",
    "mode",
    "window_start_utc",
    "window_end_utc",
)

# Denial reasons. Kept stable and machine-readable; the boundary maps them to
# its own contract reasons and never to "allowed".
MALFORMED = "MALFORMED"
NO_DIGEST = "NO_DIGEST"
DIGEST_MISMATCH = "DIGEST_MISMATCH"
ORDER = "ORDER"
CHAIN_BROKEN = "CHAIN_BROKEN"
EMPTY_CHAIN = "EMPTY_CHAIN"
WRONG_TYPE = "WRONG_TYPE"
WRONG_PHASE = "WRONG_PHASE"
NOT_GRANTED = "NOT_GRANTED"
SCOPE_INVALID = "SCOPE_INVALID"
SCOPE_MISMATCH = "SCOPE_MISMATCH"
WINDOW_MISMATCH = "WINDOW_MISMATCH"
EXPIRED = "EXPIRED"
PREREQUISITE_UNMET = "PREREQUISITE_UNMET"
REPLAY = "REPLAY"
NOT_YET_GRANTED = "NOT_YET_GRANTED"
VALID = "VALID"
# Hash-chain integrity is not owner identity or consent. No trusted verifier is configured yet.
OWNER_AUTHENTICITY_VERIFIER_CONFIGURED = False
ACCOUNT_DATA_FIELDS = frozenset({"balance", "equity", "open_positions", "pending_orders", "closed_deal_history", "deposits", "withdrawals"})


def canonical_body(record: Mapping[str, Any]) -> dict[str, Any]:
    """The digest body: every key except ``record_sha256``.

    Same canonical form as ``scripts/record_approval.py`` so that records
    written by that tool and by this verifier agree byte for byte.
    """

    return {key: value for key, value in record.items() if key != "record_sha256"}


def record_digest(record: Mapping[str, Any]) -> str:
    payload = json.dumps(canonical_body(record), sort_keys=True).encode("utf-8")
    return DIGEST_PREFIX + hashlib.sha256(payload).hexdigest()


def parse_instant(value: object) -> datetime | None:
    """Parse an ISO-8601 instant that must carry an explicit UTC offset."""

    if not isinstance(value, str) or not value:
        return None
    text = value[:-1] + "+00:00" if value.endswith("Z") else value
    try:
        parsed = datetime.fromisoformat(text)
    except ValueError:
        return None
    if parsed.tzinfo is None:
        return None
    return parsed.astimezone(timezone.utc)


def _is_number(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def verify_integrity(record: object) -> tuple[bool, str]:
    """Tamper evidence for a single record. Never raises."""

    if not isinstance(record, Mapping):
        return False, MALFORMED
    for key in INTEGRITY_KEYS:
        if not isinstance(record.get(key), str):
            return False, MALFORMED
    if not _ID_RE.match(str(record["approval_id"])):
        return False, MALFORMED
    previous = record["prev_sha256"]
    if previous != GENESIS and not _DIGEST_RE.match(previous):
        return False, MALFORMED
    stored = record["record_sha256"]
    if not _DIGEST_RE.match(stored):
        return False, NO_DIGEST
    if record_digest(record) != stored:
        return False, DIGEST_MISMATCH
    return True, VALID


def verify_chain(records: Iterable[object]) -> tuple[bool, str]:
    """Verify every supplied record and every link between them.

    ``records`` must be the complete set of *present* approval records, ordered
    by ascending ``approval_id`` number. Gaps are tolerated at the integrity layer because refused or
    never-requested approvals may leave no record. The policy gate separately
    requires A-04 before risk or execution authorization can be used; a valid
    hash chain with a missing A-04 is therefore still blocked.
    """

    ordered = list(records)
    if not ordered:
        return False, EMPTY_CHAIN
    previous_digest = GENESIS
    last_number = 0
    for record in ordered:
        ok, reason = verify_integrity(record)
        if not ok:
            return False, reason
        number = int(str(record["approval_id"])[2:])
        if number <= last_number:
            return False, ORDER
        if record["prev_sha256"] != previous_digest:
            return False, CHAIN_BROKEN
        previous_digest = str(record["record_sha256"])
        last_number = number
    return True, VALID


def _scope_problem(scope: object) -> str | None:
    if not isinstance(scope, Mapping):
        return SCOPE_INVALID
    for key in SCOPE_KEYS:
        if not isinstance(scope.get(key), str) or not scope.get(key):
            return SCOPE_INVALID
    if scope["mode"] not in MODES:
        return SCOPE_INVALID
    if parse_instant(scope["window_start_utc"]) is None:
        return SCOPE_INVALID
    if parse_instant(scope["window_end_utc"]) is None:
        return SCOPE_INVALID
    if parse_instant(scope["window_start_utc"]) >= parse_instant(scope["window_end_utc"]):  # type: ignore[operator]
        return SCOPE_INVALID
    return None


def use_metadata_problem(record: object, *, record_type: str, phase: int) -> str | None:
    """Time-independent schema and policy check for a record meant for use.

    Returns ``None`` when the record is well formed for this record type and
    phase, otherwise the first reason. Callers must treat any non-``None`` value
    as a denial.
    """

    ok, reason = verify_integrity(record)
    if not ok:
        return reason
    assert isinstance(record, Mapping)  # narrowed by verify_integrity

    for key in USE_KEYS:
        if key not in record:
            return MALFORMED

    if record.get("record_type") not in RECORD_TYPES or record["record_type"] != record_type:
        return WRONG_TYPE
    if not _is_number(record.get("phase")) or int(record["phase"]) != phase:  # type: ignore[arg-type]
        return WRONG_PHASE

    decision = record.get("decision")
    if not isinstance(decision, str) or decision not in DECISIONS:
        return NOT_GRANTED
    if decision == "DENIED":
        return NOT_GRANTED
    if record_type in {"EXECUTION_AUTHORIZATION", "ACCOUNT_DATA_AUTHORIZATION"} and decision != "GRANTED":
        return NOT_GRANTED
    if record_type == "RISK_AUTHORIZATION" and decision != "ACCEPTED":
        return NOT_GRANTED

    problem = _scope_problem(record.get("scope"))
    if problem is not None:
        return problem
    if record_type == "ACCOUNT_DATA_AUTHORIZATION":
        scope = record.get("scope")
        if not isinstance(scope, Mapping) or record.get("approval_id") != "A-04":
            return SCOPE_INVALID
        fields = scope.get("fields")
        if not isinstance(fields, (list, tuple)) or any(not isinstance(item, str) for item in fields):
            return SCOPE_INVALID
        if frozenset(fields) != ACCOUNT_DATA_FIELDS or len(fields) != len(ACCOUNT_DATA_FIELDS):
            return SCOPE_INVALID
        if scope.get("read_frequency") != "ONE_FRESH_SNAPSHOT_PER_ANALYSIS_DECISION":
            return SCOPE_INVALID
        if scope.get("retention") != "EPHEMERAL_MEMORY_ONLY":
            return SCOPE_INVALID
        if scope.get("background_polling") is not False or scope.get("cross_decision_reuse") is not False:
            return SCOPE_INVALID
        max_snapshot_age = scope.get("max_snapshot_age_seconds")
        if not _is_number(max_snapshot_age) or max_snapshot_age <= 0:
            return SCOPE_INVALID
        history_start = parse_instant(scope.get("history_window_start_utc"))
        history_end = parse_instant(scope.get("history_window_end_utc"))
        if history_start is None or history_end is None or history_start >= history_end:
            return SCOPE_INVALID
        if record.get("single_use") is not False:
            return MALFORMED

    granted = parse_instant(record.get("granted_utc"))
    expires = parse_instant(record.get("expires_utc"))
    if granted is None or expires is None:
        return MALFORMED
    if expires <= granted:
        return MALFORMED

    prerequisites = record.get("prerequisites")
    if not isinstance(prerequisites, (list, tuple)):
        return MALFORMED
    if any(not isinstance(item, str) for item in prerequisites):
        return MALFORMED
    if not isinstance(record.get("single_use"), bool):
        return MALFORMED
    return None


def authorize_for_use(
    record: object,
    *,
    record_type: str,
    phase: int,
    now_utc: datetime,
    window_start_utc: datetime,
    window_end_utc: datetime,
    symbol: str,
    server: str,
    chain_ids: Iterable[str],
    consumed_digests: frozenset[str],
) -> tuple[bool, str]:
    """May this verified record be used for this request? Never raises.

    Every argument is data, not a boolean verdict: the caller cannot assert
    "this is authorized", it can only supply the record and the request.
    """

    problem = use_metadata_problem(record, record_type=record_type, phase=phase)
    if problem is not None:
        return False, problem
    assert isinstance(record, Mapping)  # narrowed by use_metadata_problem

    scope = record["scope"]
    assert isinstance(scope, Mapping)
    if scope["mode"] != "DEMO":
        return False, SCOPE_MISMATCH
    if scope["symbol"] != symbol or scope["server"] != server:
        return False, SCOPE_MISMATCH

    granted = parse_instant(record.get("granted_utc"))
    expires = parse_instant(record.get("expires_utc"))
    assert granted is not None and expires is not None
    if now_utc.tzinfo is None:
        return False, MALFORMED
    moment = now_utc.astimezone(timezone.utc)
    if moment < granted:
        return False, NOT_YET_GRANTED
    if moment >= expires:
        return False, EXPIRED
    approved_start = parse_instant(scope["window_start_utc"])
    approved_end = parse_instant(scope["window_end_utc"])
    if approved_start is None or approved_end is None:
        return False, MALFORMED
    if window_start_utc.tzinfo is None or window_end_utc.tzinfo is None:
        return False, MALFORMED
    if window_start_utc.astimezone(timezone.utc) < approved_start:
        return False, WINDOW_MISMATCH
    if window_end_utc.astimezone(timezone.utc) > approved_end:
        return False, WINDOW_MISMATCH
    if moment < approved_start or moment > approved_end:
        return False, WINDOW_MISMATCH

    prerequisites = record["prerequisites"]
    assert isinstance(prerequisites, (list, tuple))
    available = set(chain_ids)
    if record.get("approval_id") not in available:
        return False, PREREQUISITE_UNMET
    missing = [item for item in prerequisites if item not in available]
    if missing:
        return False, PREREQUISITE_UNMET

    digest = str(record["record_sha256"])
    if record["single_use"] is True and digest in consumed_digests:
        return False, REPLAY

    return True, VALID


def chain_ids(records: Iterable[object]) -> tuple[str, ...]:
    """Approval ids of a chain in order, skipping unreadable entries."""

    ids: list[str] = []
    for record in records:
        if isinstance(record, Mapping):
            value = record.get("approval_id")
            if isinstance(value, str):
                ids.append(value)
    return tuple(ids)


def sort_records(records: Iterable[object]) -> list[object]:
    """Order records by approval id; unparseable ids sort last, deterministically."""

    def key(record: object) -> tuple[int, str]:
        if isinstance(record, Mapping):
            value = record.get("approval_id")
            if isinstance(value, str) and _ID_RE.match(value):
                return (int(value[2:]), value)
        return (10**6, "")

    return sorted(records, key=key)
