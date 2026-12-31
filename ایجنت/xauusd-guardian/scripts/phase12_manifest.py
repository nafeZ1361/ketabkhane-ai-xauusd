"""Phase 12 deterministic artifact and risk manifest.

The manifest is the tamper-evident link between the Phase 12 documents, the
implementation and the tests: one JSON file whose ``artifacts`` map pins a
SHA-256 for every one of them, plus the verified approval-chain digest and the
state of the risk path.

It is deterministic on purpose — no timestamps, no environment, sorted keys — so
regenerating it from the same tree produces the same bytes and therefore the
same digest. The manifest never grants anything: ``status`` stays ``BLOCKED``
until a genuinely accepted risk record exists in the approval chain.

Usage::

    python scripts/phase12_manifest.py --write      # write evidence/phase12/risk-manifest.json
    python scripts/phase12_manifest.py --check      # verify the tree against the committed manifest
    python scripts/phase12_manifest.py --print      # print the manifest, write nothing
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

try:  # package import (pytest from the guardian root)
    from scripts import phase12_gate as gate
    from scripts import phase12_records as records
except ImportError:  # pragma: no cover - direct script execution
    import phase12_gate as gate  # type: ignore[no-redef]
    import phase12_records as records  # type: ignore[no-redef]

SCHEMA = "phase12.artifact_manifest.v1"
PHASE = 12
CONTRACT = "phase12.execution_boundary.v2"

ARTIFACTS = (
    "PHASE12_EXECUTION_BOUNDARY_CONTRACT.md",
    "PHASE12_DEMO_EXECUTION_PLAN.md",
    "A04_MINIMUM_FIELD_PROPOSAL.md",
    "RISK_CONTRACT_FIXED_VOLUME_PROPOSAL.md",
    "RISK_MANIFEST_PHASE12.md",
    "PHASE12_RISK_VALIDATOR_DESIGN.md",
    "scripts/phase12_boundary.py",
    "scripts/phase12_risk_contract.py",
    "scripts/phase12_exposure_reconciliation.py",
    "scripts/phase12_event_ledger.py",
    "PHASE12_EVENT_LEDGER_DESIGN.md",
    "PHASE12_EXPOSURE_RECONCILIATION_DESIGN.md",
    "scripts/phase12_gate.py",
    "scripts/phase12_manifest.py",
    "scripts/phase12_records.py",
    "tests/unit/test_phase12_boundary.py",
    "tests/unit/test_phase12_risk_contract.py",
    "tests/unit/test_phase12_exposure_reconciliation.py",
    "tests/unit/test_phase12_event_ledger.py",
    "tests/unit/test_phase12_boundary_mutation.py",
    "tests/unit/test_phase12_gate.py",
    "tests/unit/test_phase12_manifest.py",
    "tests/unit/test_phase12_records.py",
    "tests/unit/phase12_support.py",
    "PHASE12_A04_HYBRID_MINIMUM_FIELD_PROPOSAL.md",
    "PHASE12_HYBRID_RISK_DECISION.md",
    "PHASE12_HYBRID_NUMERIC_POLICY_PROPOSAL.md",
    "CAPITAL_MANAGEMENT_ARCHITECTURE.md",
    "GUARDIAN_INTELLIGENCE_GAP_AUDIT.md",
    "scripts/phase12_account_snapshot_contract.py",
    "scripts/phase12_capital_management.py",
    "tests/unit/test_phase12_account_snapshot_contract.py",
    "tests/unit/test_phase12_capital_management.py",
    "src/guardian/domain/risk/experiment.py",
    "tests/unit/test_risk_experiment.py",
    "RISK_EXPERIMENT_LAB.md",
    "src/guardian/domain/backtest_stops.py",
    "tests/unit/test_backtest_stops.py",
)


def _sha256(path: Path) -> str:
    """Digest of the file's text with line endings normalised to LF.

    The manifest must survive the repository's own line-ending policy:
    ``core.autocrlf=true`` rewrites text files to CRLF on a Windows checkout,
    which would otherwise make a committed manifest disagree with an identical
    tree. Normalising at read time keeps the digest checkout-independent while
    still changing whenever any byte of content changes.
    """

    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def artifact_digests(root: Path) -> dict[str, str]:
    digests: dict[str, str] = {}
    for relative in ARTIFACTS:
        path = root / relative
        digests[relative] = _sha256(path) if path.is_file() else "MISSING"
    return digests


def approval_state(root: Path) -> dict[str, object]:
    ordered, ok, reason = gate.load_chain(root / "approvals")
    digest_lines = []
    for record in ordered:
        if isinstance(record, dict):
            digest_lines.append(f"{record.get('approval_id')}:{record.get('record_sha256')}")
    chain_digest = "sha256:" + hashlib.sha256("\n".join(digest_lines).encode("utf-8")).hexdigest()
    return {
        "records": list(records.chain_ids(ordered)),
        "chain_valid": ok,
        "chain_reason": reason,
        "chain_digest": chain_digest,
    }


def risk_path_state(root: Path) -> dict[str, str]:
    ordered, _ok, _reason = gate.load_chain(root / "approvals")
    a04_records = [
        record for record in ordered
        if isinstance(record, dict) and record.get("approval_id") == "A-04"
    ]
    a04_present = len(a04_records) == 1
    a04_valid = a04_present and records.use_metadata_problem(
        a04_records[0], record_type="ACCOUNT_DATA_AUTHORIZATION", phase=PHASE
    ) is None
    contract_authorized = gate.risk_path_authorized(root, ordered)
    owner_authenticity_verified = records.OWNER_AUTHENTICITY_VERIFIER_CONFIGURED
    # A structurally valid risk record is not an accepted contract until the
    # owner-authenticity verifier is configured. Keep the unverified state
    # dominant so the manifest cannot overstate authorization.
    if a04_valid and not owner_authenticity_verified:
        status = "OWNER_AUTHENTICITY_UNVERIFIED"
    elif contract_authorized:
        status = "AUTHORIZED_BY_RECORD_REVIEW_PENDING"
    elif a04_valid:
        status = "A04_PRESENT_REVIEW_PENDING"
    else:
        status = "BLOCKED"
    a04_status = "PRESENT" if a04_valid else ("INVALID" if a04_present else "ABSENT")
    return {
        "a04": a04_status,
        "fixed_volume_contract": (
            "ACCEPTED" if contract_authorized and owner_authenticity_verified else "NOT_ACCEPTED"
        ),
        "status": status,
    }


def build_manifest(root: Path) -> dict[str, object]:
    risk = risk_path_state(root)
    return {
        "schema": SCHEMA,
        "phase": PHASE,
        "contract": CONTRACT,
        "status": risk["status"],
        "risk_path": risk,
        "approval_chain": approval_state(root),
        "artifacts": artifact_digests(root),
        "notes": [
            "Hashes are tamper evidence, not proof of human identity or of owner consent.",
            "A missing artifact is recorded as MISSING and can never be read as verified.",
            "Regenerate with: python scripts/phase12_manifest.py --write",
        ],
    }


def render(manifest: dict[str, object]) -> str:
    return json.dumps(manifest, indent=2, sort_keys=True, ensure_ascii=False) + "\n"


def manifest_path(root: Path) -> Path:
    return root / gate.RISK_MANIFEST


def write_manifest(root: Path) -> str:
    text = render(build_manifest(root))
    path = manifest_path(root)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
    sidecar = path.with_suffix(".json.sha256")
    sidecar.write_text(f"{digest}  {path.name}\n", encoding="ascii", newline="\n")
    return digest


def check_manifest(root: Path) -> tuple[bool, list[str]]:
    path = manifest_path(root)
    if not path.is_file():
        return False, ["manifest missing"]
    try:
        committed = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False, ["manifest unreadable"]
    current = build_manifest(root)
    problems: list[str] = []
    for key in sorted(set(committed) | set(current)):
        if committed.get(key) == current.get(key):
            continue
        problems.append(f"drift:{key}")
        if key == "artifacts":
            before = committed.get("artifacts")
            after = current.get("artifacts")
            before = before if isinstance(before, dict) else {}
            after = after if isinstance(after, dict) else {}
            for relative in sorted(set(before) | set(after)):
                if before.get(relative) != after.get(relative):
                    problems.append(
                        f"artifact-drift:{relative}:expected={before.get(relative)}:actual={after.get(relative)}"
                    )
    sidecar = path.with_suffix(".json.sha256")
    try:
        recorded_digest = sidecar.read_text(encoding="ascii").split()[0]
    except (OSError, IndexError):
        recorded_digest = "MISSING"
    actual_digest = hashlib.sha256(
        path.read_bytes().replace(b"\r\n", b"\n")
    ).hexdigest()
    if recorded_digest != actual_digest:
        problems.append(
            f"sidecar-drift:expected={recorded_digest}:actual={actual_digest}"
        )
    return (not problems), problems


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Phase 12 artifact/risk manifest")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--print", dest="print_only", action="store_true")
    parser.add_argument("--root", default=".")
    args = parser.parse_args(argv)

    root = Path(args.root).resolve()
    if args.write:
        print(write_manifest(root))
        return 0
    if args.check:
        ok, problems = check_manifest(root)
        print("OK" if ok else "DRIFT " + ", ".join(problems))
        return 0 if ok else 1
    sys.stdout.write(render(build_manifest(root)))
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
