"""Phase 12 pre-execution gate evaluator.

This module is deliberately non-executing: it reads only repository-local gate
state supplied by the caller and returns BLOCKED until every authorization and
risk prerequisite is explicitly present. It never imports MT5, reads account
financial fields, constructs orders, or submits execution requests.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from pathlib import Path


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

    Approval records are intentionally not synthesized. An empty approvals/
    directory therefore remains BLOCKED.
    """

    approvals = root / "approvals"
    a09 = approvals / "A-09.json"
    a04 = approvals / "A-04.json"
    return evaluate_phase12_gates(
        approval_a09_present=a09.is_file(),
        approval_a09_hash_valid=False if not a09.is_file() else False,
        approval_a04_present=a04.is_file(),
        execution_boundary_frozen=False,
        fixed_volume_contract_accepted=False,
        risk_manifest_frozen=False,
        independent_inspector_pass=False,
    )
