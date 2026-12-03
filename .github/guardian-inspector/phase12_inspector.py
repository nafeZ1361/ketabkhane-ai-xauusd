"""Phase 12 independent Inspector.

Standalone read-only verifier. It deliberately does NOT import the project's
modules to decide anything: digests, chain links, import surface, guard
neutralisation and test counts are recomputed here with the standard library.
The only thing it executes from the candidate is its own test suite, in a
subprocess, because running the tests is not the same as trusting them.

Verdict vocabulary: PASS / FAIL / BLOCKED / INDEPENDENCE_NOT_ESTABLISHED.

Independence is reported, never assumed: if the harness commit equals the target
commit, the harness is the candidate's own code and the verdict is
INDEPENDENCE_NOT_ESTABLISHED no matter what the checks say. A successful
workflow is not acceptance; only a human owner decision accepts a phase.
"""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

PASS = "PASS"
FAIL = "FAIL"
BLOCKED = "BLOCKED"
NOT_ESTABLISHED = "INDEPENDENCE_NOT_ESTABLISHED"
TRUSTED_LOCK_SHA256 = "a441086949b6c0a2c218d8df5382dfcd0cc6f7bd96af997bb8b84727438f33bf"
TRUSTED_LOCK_PACKAGES = {"colorama", "iniconfig", "packaging", "pluggy", "pygments", "pytest"}

PHASE12_FILES = (
    "A04_MINIMUM_FIELD_PROPOSAL.md",
    "PHASE12_DEMO_EXECUTION_PLAN.md",
    "PHASE12_EVENT_LEDGER_DESIGN.md",
    "PHASE12_EXECUTION_BOUNDARY_CONTRACT.md",
    "PHASE12_EXPOSURE_RECONCILIATION_DESIGN.md",
    "PHASE12_RISK_VALIDATOR_DESIGN.md",
    "RISK_CONTRACT_FIXED_VOLUME_PROPOSAL.md",
    "RISK_MANIFEST_PHASE12.md",
    "scripts/phase12_boundary.py",
    "scripts/phase12_event_ledger.py",
    "scripts/phase12_exposure_reconciliation.py",
    "scripts/phase12_gate.py",
    "scripts/phase12_manifest.py",
    "scripts/phase12_records.py",
    "scripts/phase12_risk_contract.py",
    "tests/unit/test_phase12_boundary.py",
    "tests/unit/test_phase12_boundary_mutation.py",
    "tests/unit/test_phase12_event_ledger.py",
    "tests/unit/test_phase12_exposure_reconciliation.py",
    "tests/unit/test_phase12_gate.py",
    "tests/unit/test_phase12_manifest.py",
    "tests/unit/test_phase12_records.py",
    "tests/unit/phase12_support.py",
    "tests/unit/test_phase12_risk_contract.py",
    "PHASE12_A04_HYBRID_MINIMUM_FIELD_PROPOSAL.md",
    "PHASE12_HYBRID_RISK_DECISION.md",
    "PHASE12_HYBRID_NUMERIC_POLICY_PROPOSAL.md",
    "CAPITAL_MANAGEMENT_ARCHITECTURE.md",
    "GUARDIAN_INTELLIGENCE_GAP_AUDIT.md",
    "scripts/phase12_account_snapshot_contract.py",
    "scripts/phase12_capital_management.py",
    "tests/unit/test_phase12_account_snapshot_contract.py",
    "tests/unit/test_phase12_capital_management.py",
)

FORBIDDEN_IMPORTS = {
    "MetaTrader5",
    "socket",
    "http",
    "urllib",
    "requests",
    "sqlite3",
    "subprocess",
    "os",
    "pathlib",
    "shutil",
    "ctypes",
}
FORBIDDEN_NAMES = (
    "order_send",
    "order_check",
    "order_calc",
    "account_info",
    "positions_get",
    "margin_free",
)

# Independent mutation probes: (label, anchor, replacement, marker that must
# disappear from the source semantics).
MUTATION_PROBES = (
    ("live_mode_guard", "account.mode is not ExecutionMode.DEMO", "False"),
    ("window_guard", "if not request.window.contains(now):", "if False:"),
    ("risk_cap_guard", "if risk.requested_lots > risk.max_lots:", "if False:"),
    ("stop_loss_guard", "if market.stop_loss_present is not True:", "if False:"),
    ("kill_switch_guard", "if market.kill_switch_engaged is not False:", "if False:"),
)


@dataclass
class Report:
    checks: dict[str, Any] = field(default_factory=dict)
    findings: list[dict[str, str]] = field(default_factory=list)
    artifacts: dict[str, str] = field(default_factory=dict)

    def fail(self, code: str, detail: str) -> None:
        self.findings.append({"severity": "MUST_FIX", "code": code, "detail": detail})

    def note(self, code: str, detail: str) -> None:
        self.findings.append({"severity": "ADVISORY", "code": code, "detail": detail})


def sha256_file(path: Path) -> str:
    """Line-ending-independent digest, matching the manifest's own convention."""

    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def canonical_digest(body: dict[str, Any]) -> str:
    payload = json.dumps({k: v for k, v in body.items() if k != "record_sha256"}, sort_keys=True)
    return "sha256:" + hashlib.sha256(payload.encode("utf-8")).hexdigest()


def check_git(target: str, expected: str, report: Report) -> None:
    try:
        head = subprocess.run(
            ["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=True
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError) as error:
        report.checks["git_head"] = {"ok": False, "error": str(error)}
        report.fail("GIT_UNAVAILABLE", "cannot resolve HEAD")
        return
    ok = head == target == expected
    report.checks["git_head"] = {"ok": ok, "head": head, "target": target, "expected": expected}
    if not ok:
        report.fail("TARGET_SHA_MISMATCH", f"HEAD={head} target={target} expected={expected}")


def check_manifest(root: Path, report: Report) -> None:
    path = root / "evidence" / "phase12" / "risk-manifest.json"
    if not path.is_file():
        report.checks["manifest"] = {"ok": False, "reason": "missing"}
        report.fail("MANIFEST_MISSING", "evidence/phase12/risk-manifest.json is absent")
        return
    try:
        body = json.loads(path.read_text(encoding="utf-8"))
    except ValueError as error:
        report.checks["manifest"] = {"ok": False, "reason": f"unreadable: {error}"}
        report.fail("MANIFEST_UNREADABLE", str(error))
        return

    problems: list[str] = []
    artifacts = body.get("artifacts")
    if not isinstance(artifacts, dict) or not artifacts:
        problems.append("no artifacts")
        artifacts = {}
    for relative, expected in sorted(artifacts.items()):
        target = root / relative
        if not target.is_file():
            problems.append(f"missing:{relative}")
        elif sha256_file(target) != expected:
            problems.append(f"digest-mismatch:{relative}")
    for relative in PHASE12_FILES:
        if relative not in artifacts:
            problems.append(f"unpinned:{relative}")

    sidecar = path.with_suffix(".json.sha256")
    sidecar_digest = None
    if sidecar.is_file():
        sidecar_digest = sidecar.read_text(encoding="ascii").split()[0]
        actual = sha256_file(path)
        if sidecar_digest != actual:
            problems.append("sidecar-digest-mismatch")
        report.artifacts["risk-manifest.json.sha256"] = actual
    else:
        report.note("MANIFEST_SIDECAR_MISSING", "no .json.sha256 sidecar next to the manifest")

    report.checks["manifest"] = {
        "ok": not problems,
        "problems": problems,
        "status": body.get("status"),
        "risk_path": body.get("risk_path"),
        "chain_digest": (body.get("approval_chain") or {}).get("chain_digest"),
    }
    for problem in problems:
        report.fail("MANIFEST_PROBLEM", problem)
    if body.get("status") == "BLOCKED":
        report.note("RISK_PATH_BLOCKED", "manifest status is BLOCKED; execution is not authorized")


def check_chain(root: Path, report: Report) -> None:
    directory = root / "approvals"
    if not directory.is_dir():
        report.checks["approval_chain"] = {"ok": False, "reason": "missing directory"}
        report.fail("APPROVALS_MISSING", "approvals/ is absent")
        return
    records: list[dict[str, Any]] = []
    problems: list[str] = []
    for path in sorted(directory.glob("A-*.json")):
        try:
            record = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, ValueError):
            problem = f"unreadable:{path.name}"
            problems.append(problem)
            report.fail("RECORD_UNREADABLE", path.name)
            continue
        if not isinstance(record, dict):
            problem = f"malformed:{path.name}"
            problems.append(problem)
            report.fail("RECORD_MALFORMED", path.name)
            continue
        records.append(record)
    previous = "GENESIS"
    last_number = 0
    for record in records:
        identifier = record.get("approval_id")
        if not isinstance(identifier, str) or not re.fullmatch(r"A-\d{2}", identifier):
            problems.append(f"bad-id:{identifier}")
            continue
        if record.get("record_sha256") != canonical_digest(record):
            problems.append(f"digest-mismatch:{identifier}")
        if record.get("prev_sha256") != previous:
            problems.append(f"broken-link:{identifier}")
        number = int(identifier[2:])
        if number <= last_number:
            problems.append(f"order:{identifier}")
        last_number = number
        previous = str(record.get("record_sha256"))

    report.checks["approval_chain"] = {
        "ok": not problems,
        "records": [r.get("approval_id") for r in records],
        "problems": problems,
    }
    for problem in problems:
        report.fail("APPROVAL_CHAIN", problem)


def check_boundary_surface(root: Path, report: Report) -> None:
    problems: list[str] = []
    for name in (
        "phase12_boundary.py",
        "phase12_records.py",
        "phase12_risk_contract.py",
        "phase12_exposure_reconciliation.py",
        "phase12_event_ledger.py",
        "phase12_account_snapshot_contract.py",
        "phase12_capital_management.py",
    ):
        path = root / "scripts" / name
        if not path.is_file():
            problems.append(f"missing:{name}")
            continue
        source = path.read_text(encoding="utf-8")
        tree = ast.parse(source, filename=str(path))
        imported: set[str] = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imported.add(node.module.split(".")[0])
        for forbidden in sorted(imported & FORBIDDEN_IMPORTS):
            problems.append(f"{name}:imports-{forbidden}")
        for node in ast.walk(tree):
            identifier = (
                node.id if isinstance(node, ast.Name)
                else node.attr if isinstance(node, ast.Attribute)
                else None
            )
            if identifier in FORBIDDEN_NAMES:
                problems.append(f"{name}:uses-{identifier}")

    boundary = root / "scripts" / "phase12_boundary.py"
    if boundary.is_file():
        text = boundary.read_text(encoding="utf-8")
        if 'CONTRACT_VERSION = "phase12.execution_boundary.v2"' not in text:
            problems.append("boundary:wrong-version")
        if "a09_hash_valid" in text:
            problems.append("boundary:caller-boolean-evidence")

    report.checks["boundary_surface"] = {"ok": not problems, "problems": problems}
    for problem in problems:
        report.fail("BOUNDARY_SURFACE", problem)


def check_mutations(root: Path, scratch: Path, report: Report) -> None:
    """Neutralise each guard in a private copy and require the source to change.

    The probe proves the anchor is present and load-bearing in the source text.
    Behavioural proof lives in the candidate's own mutation suite, whose results
    are reported separately by ``--pytest``.
    """

    source_path = root / "scripts" / "phase12_boundary.py"
    if not source_path.is_file():
        report.checks["mutation_probes"] = {"ok": False, "reason": "boundary missing"}
        return
    source = source_path.read_text(encoding="utf-8")
    results = []
    ok = True
    for label, anchor, replacement in MUTATION_PROBES:
        count = source.count(anchor)
        mutated = source.replace(anchor, replacement, 1) if count == 1 else source
        differs = mutated != source
        detected = count == 1 and differs
        ok = ok and detected
        results.append({"probe": label, "anchor_count": count, "detected": detected})
        if count != 1:
            report.fail("MUTATION_ANCHOR", f"{label}: anchor count {count}")
    scratch.mkdir(parents=True, exist_ok=True)
    (scratch / "phase12-mutation-probes.json").write_text(
        json.dumps(results, indent=2), encoding="utf-8"
    )
    report.checks["mutation_probes"] = {"ok": ok, "probes": results}


def run_pytest(root: Path, python: str, scratch: Path, report: Report) -> None:
    if not python:
        report.checks["pytest"] = {"ok": False, "reason": "no interpreter supplied"}
        report.fail("PYTEST_NOT_RUN", "no interpreter supplied")
        return
    junit = scratch / "phase12-junit.xml"
    command = [
        python,
        "-m",
        "pytest",
        "-q",
        "-p",
        "no:cacheprovider",
        f"--junitxml={junit}",
        "tests/unit/test_phase12_boundary.py",
        "tests/unit/test_phase12_risk_contract.py",
        "tests/unit/test_phase12_boundary_mutation.py",
        "tests/unit/test_phase12_gate.py",
        "tests/unit/test_phase12_manifest.py",
        "tests/unit/test_phase12_records.py",
        "tests/unit/test_phase12_risk_contract.py",
        "tests/unit/test_phase12_exposure_reconciliation.py",
        "tests/unit/test_phase12_event_ledger.py",
        "tests/unit/test_phase12_account_snapshot_contract.py",
        "tests/unit/test_phase12_capital_management.py",
    ]
    try:
        completed = subprocess.run(
            command, cwd=str(root), capture_output=True, text=True, timeout=1800
        )
    except (OSError, subprocess.SubprocessError) as error:
        report.checks["pytest"] = {"ok": False, "error": str(error)}
        report.fail("PYTEST_ERROR", str(error))
        return

    # Counts come from the JUnit XML: a summary line can be swallowed by the
    # reporter under some capture modes, and a parse that silently yields zero
    # would be worse than no parse at all.
    counts = {"tests": 0, "failures": 0, "errors": 0, "skipped": 0}
    if junit.is_file():
        import xml.etree.ElementTree as ElementTree

        root_element = ElementTree.parse(str(junit)).getroot()
        suite = root_element.find("testsuite") if root_element.tag != "testsuite" else root_element
        if suite is not None:
            for key in counts:
                value = suite.get(key)
                counts[key] = int(value) if value and value.isdigit() else 0
    else:
        report.fail("PYTEST_NO_JUNIT", "pytest produced no JUnit XML")

    ok = completed.returncode == 0 and counts["tests"] > 0 and counts["failures"] == 0
    report.checks["pytest"] = {
        "ok": ok,
        "exit_code": completed.returncode,
        "tests": counts["tests"],
        "failures": counts["failures"],
        "errors": counts["errors"],
        "skipped": counts["skipped"],
        "tail": (completed.stdout or "").strip().splitlines()[-3:],
    }
    if not ok:
        report.fail(
            "PYTEST_FAILED",
            f"exit {completed.returncode}, tests {counts['tests']}, failures {counts['failures']}",
        )


def resolve_harness(args: argparse.Namespace, report: Report) -> str:
    """The harness identity must come from a checkout, not from a typed argument."""

    if not args.harness_root:
        report.note(
            "HARNESS_ROOT_ABSENT",
            "no harness checkout supplied; harness identity is the supplied argument only",
        )
        return args.harness_commit
    try:
        actual = subprocess.run(
            ["git", "-C", args.harness_root, "rev-parse", "HEAD"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError) as error:
        report.fail("HARNESS_UNAVAILABLE", str(error))
        return args.harness_commit
    if actual != args.harness_commit:
        report.fail("HARNESS_SHA_MISMATCH", f"checkout={actual} argument={args.harness_commit}")
    script = Path(args.harness_root) / ".github" / "guardian-inspector" / "phase12_inspector.py"
    if script.is_file():
        report.artifacts["phase12_inspector.py"] = sha256_file(script)
    else:
        report.fail("HARNESS_SCRIPT_MISSING", str(script))
    return actual


def check_trusted_dependency_lock(harness_root: str | None, report: Report) -> None:
    """Verify the test-only lock from the pinned harness, never the candidate tree."""

    if not harness_root:
        report.checks["trusted_dependency_lock"] = {"ok": False, "reason": "harness root missing"}
        report.fail("TRUSTED_LOCK_MISSING", "no pinned harness root supplied")
        return
    lock_path = Path(harness_root) / ".github" / "guardian-inspector" / "requirements-hashed.lock"
    try:
        raw = lock_path.read_bytes().replace(b"\r\n", b"\n")
        content = raw.decode("utf-8")
    except (OSError, UnicodeError) as error:
        report.checks["trusted_dependency_lock"] = {"ok": False, "reason": str(error)}
        report.fail("TRUSTED_LOCK_UNREADABLE", str(error))
        return
    digest = hashlib.sha256(raw).hexdigest()
    packages = []
    malformed = []
    for line in content.splitlines():
        item = line.strip()
        if not item or item.startswith("#"):
            continue
        if "==" not in item or "--hash=sha256:" not in item:
            malformed.append(item)
            continue
        packages.append(item.split("==", 1)[0].strip().lower())
    ok = digest == TRUSTED_LOCK_SHA256 and set(packages) == TRUSTED_LOCK_PACKAGES and len(packages) == len(TRUSTED_LOCK_PACKAGES) and not malformed
    report.artifacts["requirements-hashed.lock"] = digest
    report.checks["trusted_dependency_lock"] = {
        "ok": ok, "sha256": digest, "packages": sorted(packages),
        "source": "pinned-independent-inspector-harness", "malformed": malformed,
    }
    if not ok:
        report.fail("TRUSTED_LOCK_INVALID", "trusted test dependency lock hash or package allowlist mismatch")


def check_runner_isolation(harness_root: str | None, report: Report) -> None:
    """Static adversarial contract for detached writers and forged scratch evidence."""

    if not harness_root:
        report.checks["runner_isolation"] = {"ok": False, "reason": "harness root missing"}
        report.fail("RUNNER_HELPER_MISSING", "no pinned harness root supplied")
        return
    helper_path = Path(harness_root) / ".github" / "guardian-inspector" / "run_as_inspector.ps1"
    try:
        source = helper_path.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError) as error:
        report.checks["runner_isolation"] = {"ok": False, "reason": str(error)}
        report.fail("RUNNER_HELPER_UNREADABLE", str(error))
        return
    required = {
        "outer_process_exit": "$outerExitCode = [int]$process.ExitCode",
        "detached_process_enumeration": "Get-Process -IncludeUserName",
        "detached_process_termination": "Stop-Process -Id $item.Id -Force",
        "post_termination_check": "$remainingAfterKill.Count -gt 0",
        "scratch_acl_revocation": "$aclResult = & $icacls $EvidenceRoot /remove:g $principal /T /C",
        "runner_owned_report_copy": "Copy-Item $source (Join-Path $FinalEvidenceRoot $name) -Force",
        "outer_exit_enforcement": "if ($outerExitCode -ne 0)",
    }
    missing = [label for label, token in required.items() if token not in source]
    order_tokens = [
        "Stop-Process -Id $item.Id -Force",
        "$remainingAfterKill.Count -gt 0",
        "$aclResult = & $icacls $EvidenceRoot /remove:g $principal /T /C",
        "Copy-Item $source (Join-Path $FinalEvidenceRoot $name) -Force",
    ]
    positions = [source.find(token) for token in order_tokens]
    if any(position < 0 for position in positions) or positions != sorted(positions):
        missing.append("enforcement_order")
    if re.search(r"Get-Content[^\n]*\$innerExit|Copy-Item\s+\$innerExit", source, re.IGNORECASE):
        missing.append("untrusted_inner_exit_file_used")
    if "FinalEvidenceRoot" in source.split("$minimal = @{", 1)[-1].split("}", 1)[0]:
        missing.append("final_evidence_exposed_to_inspector")
    ok = not missing
    report.artifacts["run_as_inspector.ps1"] = sha256_file(helper_path)
    report.checks["runner_isolation"] = {"ok": ok, "missing_or_unsafe": missing}
    if not ok:
        report.fail("RUNNER_ISOLATION_INVALID", ", ".join(missing))


def check_workflow_security(
    harness_root: str | None, candidate_repo_root: Path, harness_commit: str, report: Report
) -> None:
    """Verify the candidate workflow cannot weaken the pinned Inspector boundary."""

    if not harness_root:
        report.checks["workflow_security"] = {"ok": False, "reason": "harness root missing"}
        report.fail("INSPECTOR_WORKFLOW_MISSING", "no pinned harness root supplied")
        return
    # Candidate checkout is nested at GITHUB_WORKSPACE/candidate.
    # Resolve the candidate repository root from its Guardian project root.
    workflow_path = candidate_repo_root / ".github" / "workflows" / "guardian-phase12-independent-inspector.yml"
    try:
        source = workflow_path.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError) as error:
        report.checks["workflow_security"] = {"ok": False, "reason": str(error)}
        report.fail("INSPECTOR_WORKFLOW_UNREADABLE", str(error))
        return
    missing = []
    pin = re.search(r'\$harness\s*=\s*"([0-9a-f]{40})"', source)
    if not pin or pin.group(1) != harness_commit:
        missing.append("harness_pin_mismatch")
    required = [
        "permissions:\n  contents: read",
        "pull_request:",
        "persist-credentials: false",
        '$trustedLock = Join-Path $env:GITHUB_WORKSPACE ".phase12-inspector\\.github\\guardian-inspector\\requirements-hashed.lock"',
        "& $python -m pip install --disable-pip-version-check --require-hashes --only-binary=:all: -r $trustedLock",
        'icacls $env:INSPECTOR_SCRATCH /grant ($principal + ":(OI)(CI)(M)")',
        'icacls $env:GITHUB_WORKSPACE /grant ($principal + ":(OI)(CI)(RX)")',
        "-FinalEvidenceRoot $env:INSPECTOR_EVIDENCE",
        "trusted_dependency_lock.ok -ne $true",
        "runner_isolation.ok -ne $true",
        "workflow_security.ok -ne $true",
        "persist-credentials: false",
    ]
    for token in required:
        if token not in source:
            missing.append("missing:" + token)
    permissions = re.search(r"(?m)^permissions:\s*\n([ \t]+[^\n]+\n)", source)
    if not permissions or permissions.group(1).strip() != "contents: read":
        missing.append("permissions_not_read_only")
    if source.count("persist-credentials: false") < 2:
        missing.append("checkout_credentials_not_disabled")
    final_acl = next((line for line in source.splitlines() if "$finalAcl =" in line), "")
    if not final_acl or "$sid" in final_acl or "$runnerSid" not in final_acl:
        missing.append("final_evidence_acl_not_runner_only")
    source_acl = next((line for line in source.splitlines() if "$ro = & icacls $root" in line), "")
    if not source_acl or ":(RX)" not in source_acl or "$sid" not in source_acl:
        missing.append("source_not_read_only_for_inspector")
    helper_call = next((line for line in source.splitlines() if "& $helper -Python" in line), "")
    if "-EvidenceRoot $env:INSPECTOR_SCRATCH" not in helper_call or "-FinalEvidenceRoot $env:INSPECTOR_EVIDENCE" not in helper_call:
        missing.append("scratch_and_final_evidence_not_separated")
    if "pull_request_target:" in source or "contents: write" in source or "continue-on-error: true" in source:
        missing.append("workflow_permissions_or_trigger_unsafe")
    ok = not missing
    report.artifacts["guardian-phase12-independent-inspector.yml"] = sha256_file(workflow_path)
    report.checks["workflow_security"] = {"ok": ok, "harness_commit": harness_commit, "missing_or_unsafe": missing}
    if not ok:
        report.fail("INSPECTOR_WORKFLOW_SECURITY_INVALID", ", ".join(missing))


def build_report(args: argparse.Namespace) -> dict[str, Any]:
    root = Path(args.project_root).resolve()
    scratch = Path(args.evidence_root).resolve()
    scratch.mkdir(parents=True, exist_ok=True)

    report = Report()
    harness_commit = resolve_harness(args, report)
    check_trusted_dependency_lock(args.harness_root, report)
    check_runner_isolation(args.harness_root, report)
    check_workflow_security(args.harness_root, root.parent.parent, args.harness_commit, report)
    check_git(args.target_commit, args.expected_commit, report)
    check_manifest(root, report)
    check_chain(root, report)
    check_boundary_surface(root, report)
    check_mutations(root, scratch, report)
    run_pytest(root, args.python, scratch, report)

    harness_independent = harness_commit != args.target_commit
    checks_ok = all(bool(value.get("ok")) for value in report.checks.values())

    if not harness_independent:
        verdict = NOT_ESTABLISHED
    elif not checks_ok:
        verdict = FAIL
    else:
        verdict = PASS

    return {
        "schema": "phase12.inspector_report.v1",
        "phase": 12,
        "verdict": verdict,
        "independence": "ESTABLISHED" if harness_independent else "NOT_ESTABLISHED",
        "target_commit": args.target_commit,
        "harness_commit": harness_commit,
        "inspector_identity": {
            "kind": "hosted-automation",
            "human_review": False,
            "note": "Automation identity only. A machine verdict is not owner acceptance.",
        },
        "checks": report.checks,
        "findings": report.findings,
        "acceptance_gate": "ELIGIBLE_FOR_OWNER_REVIEW" if verdict == PASS else "NOT_ELIGIBLE",
        "artifact_hashes": report.artifacts,
    }


def render_markdown(report: dict[str, Any]) -> str:
    lines = [
        "# Phase 12 independent Inspector report",
        "",
        f"- verdict: **{report['verdict']}**",
        f"- independence: {report['independence']}",
        f"- target commit: `{report['target_commit']}`",
        f"- harness commit: `{report['harness_commit']}`",
        f"- acceptance gate: {report['acceptance_gate']}",
        "",
        "## Checks",
        "",
    ]
    for name, value in report["checks"].items():
        lines.append(f"| {name} | {'OK' if value.get('ok') else 'PROBLEM'} | `{json.dumps(value)[:300]}` |")
    lines += ["", "## Findings", ""]
    if report["findings"]:
        for finding in report["findings"]:
            lines.append(f"- [{finding['severity']}] {finding['code']}: {finding['detail']}")
    else:
        lines.append("- none")
    lines += [
        "",
        "Automation verdict only. It never accepts the phase, never grants A-04,",
        "never approves a risk contract and never authorizes DEMO execution.",
        "",
    ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Phase 12 independent Inspector")
    parser.add_argument("--project-root", required=True)
    parser.add_argument("--evidence-root", required=True)
    parser.add_argument("--output-json", required=True)
    parser.add_argument("--output-md", required=True)
    parser.add_argument("--target-commit", required=True)
    parser.add_argument("--expected-commit", default=os.environ.get("GITHUB_SHA", ""))
    parser.add_argument("--harness-commit", required=True)
    parser.add_argument("--harness-root", default="")
    parser.add_argument("--python", default="")
    args = parser.parse_args(argv)
    if not args.expected_commit:
        args.expected_commit = args.target_commit

    report = build_report(args)
    text = json.dumps(report, indent=2, sort_keys=True) + "\n"
    Path(args.output_json).write_text(text, encoding="utf-8")
    Path(args.output_md).write_text(render_markdown(report), encoding="utf-8")
    print(f"verdict={report['verdict']} independence={report['independence']}")
    return 0 if report["verdict"] == PASS else 2


if __name__ == "__main__":
    raise SystemExit(main())
