"""Phase 12 pre-execution gate evaluator.

Non-executing: it reads repository-local gate state and returns BLOCKED until
every authorization and risk prerequisite is explicitly present. It never
imports MT5, reads account financial fields, constructs orders or submits
execution requests.

Version 2 removes the boolean surface. The gate no longer accepts
``approval_a09_present=True``-style arguments from a caller; it reads the
append-only records, the artifact manifest and the Inspector verdict, and
recomputes every prerequisite itself. A caller may still hand the gate a
directory, but not a verdict.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import sys
from dataclasses import dataclass
from enum import Enum
from pathlib import Path

try:  # package import (pytest from the guardian root)
    from scripts import phase12_records as records
except ImportError:  # pragma: no cover - direct script execution
    import phase12_records as records  # type: ignore[no-redef]

BOUNDARY_MODULE = Path("scripts") / "phase12_boundary.py"
BOUNDARY_CONTRACT_V1 = "phase12.execution_boundary.v1"
BOUNDARY_CONTRACT_VERSION = "phase12.execution_boundary.v2"
RISK_MANIFEST = Path("evidence") / "phase12" / "risk-manifest.json"
INSPECTOR_VERDICT = Path("evidence") / "phase12" / "inspector-verdict.json"
PHASE = 12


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


def _sha256_file(path: Path) -> str:
    """Line-ending-independent digest, so a Windows checkout and a Linux
    checkout of the same commit agree with the committed manifest."""

    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def verify_approval_record(path: Path) -> tuple[bool, str]:
    """Tamper evidence for one append-only record. Never trusts its contents."""

    if not path.is_file():
        return False, "MISSING"
    try:
        record = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False, "UNREADABLE"
    ok, reason = records.verify_integrity(record)
    if not ok:
        return False, reason
    return True, "VALID"


def load_chain(approvals: Path) -> tuple[list[object], bool, str]:
    """Read every present approval record and verify the complete chain."""

    if not approvals.is_dir():
        return [], False, records.EMPTY_CHAIN
    loaded: list[object] = []
    for path in sorted(approvals.glob("A-*.json")):
        try:
            loaded.append(json.loads(path.read_text(encoding="utf-8")))
        except (OSError, ValueError):
            loaded.append({"approval_id": path.stem, "record_sha256": "", "prev_sha256": ""})
    ordered = records.sort_records(loaded)
    ok, reason = records.verify_chain(ordered)
    return ordered, ok, reason


def boundary_contract_frozen(root: Path) -> bool:
    """True only when the boundary source matches the digest in the manifest.

    A substring test on the source was rejected: any edited file that still
    contains the version literal passed. The manifest is the authority, and the
    manifest itself must re-verify against the files on disk.
    """

    manifest = load_manifest(root)
    if manifest is None:
        return False
    entry = manifest.get("artifacts", {}).get(BOUNDARY_MODULE.as_posix())
    if not isinstance(entry, str):
        return False
    module = root / BOUNDARY_MODULE
    if not module.is_file():
        return False
    if _sha256_file(module) != entry:
        return False
    return BOUNDARY_CONTRACT_VERSION in module.read_text(encoding="utf-8")


def load_manifest(root: Path) -> dict | None:
    path = root / RISK_MANIFEST
    if not path.is_file():
        return None
    try:
        manifest = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return manifest if isinstance(manifest, dict) else None


def manifest_problems(root: Path) -> list[str]:
    """Recompute every artifact digest declared by the manifest."""

    manifest = load_manifest(root)
    if manifest is None:
        return ["MISSING"]
    if manifest.get("schema") != "phase12.artifact_manifest.v1":
        return ["WRONG_SCHEMA"]
    if manifest.get("phase") != PHASE:
        return ["WRONG_PHASE"]
    artifacts = manifest.get("artifacts")
    if not isinstance(artifacts, dict) or not artifacts:
        return ["NO_ARTIFACTS"]
    problems: list[str] = []
    for relative, expected in sorted(artifacts.items()):
        if not isinstance(relative, str) or not isinstance(expected, str):
            problems.append("MALFORMED_ENTRY")
            continue
        path = root / relative
        if not path.is_file():
            problems.append(f"MISSING:{relative}")
        elif _sha256_file(path) != expected:
            problems.append(f"DIGEST_MISMATCH:{relative}")
    return problems


def risk_path_authorized(root: Path, ordered: list[object]) -> bool:
    """True only for an accepted RISK_AUTHORIZATION record naming phase 12.

    A-04 is a separate record type and is treated the same way: it must exist in
    the chain, verify, and declare ``ACCEPTED``. Nothing is inferred from prose.
    """

    ids = set(records.chain_ids(ordered))
    execution = ordered[-1] if ordered else None
    if not isinstance(execution, dict):
        return False
    execution_prerequisites = execution.get("prerequisites")
    if not isinstance(execution_prerequisites, (list, tuple)):
        return False
    account_records = [
        item for item in ordered
        if isinstance(item, dict) and item.get("record_type") == "ACCOUNT_DATA_AUTHORIZATION"
    ]
    if len(account_records) != 1:
        return False
    account_record = account_records[0]
    if account_record.get("approval_id") != "A-04":
        return False
    if records.use_metadata_problem(
        account_record, record_type="ACCOUNT_DATA_AUTHORIZATION", phase=PHASE
    ) is not None:
        return False

    for record in ordered:
        if not isinstance(record, dict) or record.get("record_type") != "RISK_AUTHORIZATION":
            continue
        if record.get("decision") != "ACCEPTED" or record.get("approval_id") not in ids:
            continue
        if records.use_metadata_problem(record, record_type="RISK_AUTHORIZATION", phase=PHASE):
            continue
        risk_prerequisites = record.get("prerequisites")
        if not isinstance(risk_prerequisites, (list, tuple)) or "A-04" not in risk_prerequisites:
            continue
        if "A-04" not in execution_prerequisites or record.get("approval_id") not in execution_prerequisites:
            continue
        return True
    return False


def _expected_candidate_sha() -> str | None:
    """Resolve the candidate SHA from trusted runner context, never the report."""

    explicit = os.environ.get("GUARDIAN_EXPECTED_TARGET_SHA", "").strip()
    if explicit:
        return explicit if re.fullmatch(r"[0-9a-f]{40}", explicit) else None

    event_path = os.environ.get("GITHUB_EVENT_PATH", "").strip()
    if event_path:
        try:
            event = json.loads(Path(event_path).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return None
        pull_request = event.get("pull_request") if isinstance(event, dict) else None
        if isinstance(pull_request, dict):
            head = pull_request.get("head")
            sha = head.get("sha") if isinstance(head, dict) else None
            return sha if isinstance(sha, str) and re.fullmatch(r"[0-9a-f]{40}", sha) else None

    fallback = os.environ.get("GITHUB_SHA", "").strip()
    return fallback if re.fullmatch(r"[0-9a-f]{40}", fallback) else None


def inspector_pass(root: Path) -> bool:
    """Accept only a PASS bound to the exact candidate SHA from runner context."""

    expected_sha = _expected_candidate_sha()
    if expected_sha is None:
        return False
    path = root / INSPECTOR_VERDICT
    if not path.is_file():
        return False
    try:
        verdict = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, ValueError):
        return False
    if not isinstance(verdict, dict):
        return False
    if verdict.get("verdict") != "PASS":
        return False
    if verdict.get("phase") != PHASE:
        return False
    if verdict.get("independence") != "ESTABLISHED":
        return False
    if verdict.get("target_commit") != expected_sha:
        return False
    return True


def evaluate_phase12_gate(root: Path) -> Phase12GateResult:
    """Evaluate every Phase 12 prerequisite from repository state alone."""

    ordered, chain_ok, _chain_reason = load_chain(root / "approvals")
    has_execution_record = any(
        isinstance(record, dict) and record.get("record_type") == "EXECUTION_AUTHORIZATION"
        for record in ordered
    )

    blockers: list[str] = []
    if not has_execution_record:
        blockers.append("EXECUTION_AUTHORIZATION_MISSING")
    if not chain_ok:
        blockers.append("APPROVAL_CHAIN_INVALID")

    execution = ordered[-1] if ordered else None
    if records.use_metadata_problem(execution, record_type="EXECUTION_AUTHORIZATION", phase=PHASE) is not None:
        blockers.append("EXECUTION_AUTHORIZATION_UNUSABLE")

    account_records = [
        item for item in ordered
        if isinstance(item, dict) and item.get("record_type") == "ACCOUNT_DATA_AUTHORIZATION"
    ]
    if len(account_records) != 1 or records.use_metadata_problem(
        account_records[0] if account_records else None,
        record_type="ACCOUNT_DATA_AUTHORIZATION",
        phase=PHASE,
    ) is not None:
        blockers.append("ACCOUNT_DATA_AUTHORIZATION_MISSING")

    if not records.OWNER_AUTHENTICITY_VERIFIER_CONFIGURED:
        blockers.append("OWNER_AUTHENTICITY_VERIFIER_NOT_CONFIGURED")
    if not risk_path_authorized(root, ordered):
        blockers.append("RISK_DATA_CONTRACT_MISSING")

    if not boundary_contract_frozen(root):
        blockers.append("EXECUTION_BOUNDARY_NOT_FROZEN")

    if manifest_problems(root):
        blockers.append("RISK_MANIFEST_NOT_FROZEN")

    if not inspector_pass(root):
        blockers.append("INSPECTOR_PASS_MISSING")

    if blockers:
        return Phase12GateResult(GateStatus.BLOCKED, tuple(blockers))
    return Phase12GateResult(GateStatus.PASS, ())


def repository_gate_state(root: Path) -> Phase12GateResult:
    """Backwards-compatible alias; both paths evaluate repository state only."""

    return evaluate_phase12_gate(root)


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    root = Path(argv[0]) if argv else Path(".")
    result = evaluate_phase12_gate(root)
    print(f"phase12 gate: {result.status.value} exit={result.exit_code}")
    for blocker in result.blockers:
        print(f"  blocker: {blocker}")
    return result.exit_code


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
