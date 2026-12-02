"""Phase 12 pre-execution gate evaluator.

This module is deliberately non-executing: it reads only repository-local gate
state supplied by the caller and returns BLOCKED until every authorization and
risk prerequisite is explicitly present. It never imports MT5, reads account
financial fields, constructs orders, or submits execution requests.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from enum import Enum
from pathlib import Path

BOUNDARY_CONTRACT_PATH = Path("scripts") / "phase12_boundary.py"
BOUNDARY_CONTRACT_VERSION = "phase12.execution_boundary.v1"


class GateStatus(str, Enum):
    PASS = "PASS"
    BLOCKED = "BLOCKED"


@dataclass(frozen=True, slots=True)
class Phase12GateResult:
    status: GateStatus
    blockers: tuple[str, ...]

    @property
    def exit_code(self) -> int:
        return 0 if self.status is GateStatus.PASS else 2


def _record_digest(body: dict) -> str:
    """Same canonical form as scripts/record_approval.py."""
    return "sha256:" + hashlib.sha256(
        json.dumps(body, sort_keys=True).encode("utf-8")
    ).hexdigest()


def verify_approval_record(path: Path) -> tuple[bool, str]:
    """Verify an append-only approval record without trusting its contents.

    Returns (valid, reason). A record is valid when its body hashes to its own
    ``record_sha256``. The chain link is reported separately so a broken chain
    cannot be mistaken for a tampered body.
    """

    if not path.is_file():
        return False, "MISSING"
    try:
        record = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False, "UNREADABLE"
    if not isinstance(record, dict):
        return False, "MALFORMED"
    stored = record.get("record_sha256")
    if not isinstance(stored, str):
        return False, "NO_DIGEST"
    body = {key: value for key, value in record.items() if key != "record_sha256"}
    if _record_digest(body) != stored:
        return False, "DIGEST_MISMATCH"
    return True, "VALID"


def _chain_intact(root: Path, path: Path, previous: Path) -> bool:
    if not (path.is_file() and previous.is_file()):
        return False
    try:
        record = json.loads(path.read_text(encoding="utf-8"))
        prior = json.loads(previous.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    return record.get("prev_sha256") == prior.get("record_sha256")


def boundary_contract_frozen(root: Path) -> bool:
    """True only when the frozen contract is present and declares its version."""

    contract = root / BOUNDARY_CONTRACT_PATH
    if not contract.is_file():
        return False
    try:
        source = contract.read_text(encoding="utf-8")
    except OSError:
        return False
    return f'CONTRACT_VERSION = "{BOUNDARY_CONTRACT_VERSION}"' in source


def evaluate_phase12_gates(
    *,
    approval_a09_present: bool,
    approval_a09_hash_valid: bool,
    approval_a04_present: bool,
    execution_boundary_frozen: bool,
    fixed_volume_contract_accepted: bool,
    risk_manifest_frozen: bool,
    independent_inspector_pass: bool,
) -> Phase12GateResult:
    """Evaluate prerequisites without performing any external side effect.

    A-04 or an independently accepted fixed-volume contract is required before
    any account-financial data or sizing-dependent execution can proceed.
    """

    blockers: list[str] = []
    if not approval_a09_present:
        blockers.append("A09_MISSING")
    elif not approval_a09_hash_valid:
        blockers.append("A09_HASH_INVALID")

    if not (approval_a04_present or fixed_volume_contract_accepted):
        blockers.append("RISK_DATA_CONTRACT_MISSING")

    if not execution_boundary_frozen:
        blockers.append("EXECUTION_BOUNDARY_NOT_FROZEN")
    if not risk_manifest_frozen:
        blockers.append("RISK_MANIFEST_NOT_FROZEN")
    if not independent_inspector_pass:
        blockers.append("INSPECTOR_PASS_MISSING")

    if blockers:
        return Phase12GateResult(GateStatus.BLOCKED, tuple(blockers))
    return Phase12GateResult(GateStatus.PASS, ())


def repository_gate_state(root: Path) -> Phase12GateResult:
    """Conservative repository-only check for the current preparation snapshot.

    Approval records are read and verified, never synthesized. A missing A-04 and
    an absent fixed-volume contract keep the gate BLOCKED, and an unverified
    record is reported as invalid rather than assumed good.
    """

    approvals = root / "approvals"
    a09 = approvals / "A-09.json"
    a08 = approvals / "A-08.json"
    a04 = approvals / "A-04.json"

    a09_valid, _reason = verify_approval_record(a09)
    if a09_valid:
        a09_valid = _chain_intact(root, a09, a08)

    return evaluate_phase12_gates(
        approval_a09_present=a09.is_file(),
        approval_a09_hash_valid=a09_valid,
        approval_a04_present=a04.is_file(),
        execution_boundary_frozen=boundary_contract_frozen(root),
        fixed_volume_contract_accepted=False,
        risk_manifest_frozen=False,
        independent_inspector_pass=False,
    )
