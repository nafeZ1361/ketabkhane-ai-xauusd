"""Pinned, read-only Phase 8 Inspector harness.

Runs on an isolated non-admin identity against a frozen source snapshot.
It does not edit the target source and has no broker or execution capability.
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
from pathlib import Path
from typing import Any

FORBIDDEN_IMPORTS = {"MetaTrader5", "requests", "httpx", "socket", "websocket"}
FORBIDDEN_CALLS = {"order_send", "order_check", "order_modify", "order_close", "initialize", "account_info", "positions_get", "orders_get"}
FORBIDDEN_NAMES = {"balance", "equity", "margin", "profit", "order_send", "order_check", "order_modify", "order_close", "account_info", "positions_get", "orders_get"}
EXPECTED_TEST_MODULE = "tests/unit/test_integration.py"


def manifest(root: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        relative = path.relative_to(root).as_posix()
        if any(part in {".git", ".venv", "__pycache__", ".pytest_cache", "data"} for part in path.parts):
            continue
        values[relative] = hashlib.sha256(path.read_bytes()).hexdigest()
    return values


def run(command: list[str], root: Path, timeout: int, env: dict[str, str] | None = None) -> dict[str, Any]:
    try:
        completed = subprocess.run(
            command, cwd=root, capture_output=True, text=True,
            timeout=timeout, check=False, env=env,
        )
        return {
            "exit_code": completed.returncode,
            "stdout": completed.stdout[-20000:],
            "stderr": completed.stderr[-10000:],
        }
    except subprocess.TimeoutExpired as exc:
        return {
            "exit_code": 124,
            "stdout": str(exc.stdout or "")[-20000:],
            "stderr": "command_timeout",
        }


def static_scan(root: Path) -> list[str]:
    target = root / "src" / "guardian" / "integration.py"
    tree = ast.parse(target.read_text(encoding="utf-8"), filename=str(target))
    findings: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and node.id.lower() in FORBIDDEN_NAMES:
            findings.append(f"forbidden_name:{node.id}")
        elif isinstance(node, ast.Attribute) and node.attr.lower() in FORBIDDEN_NAMES:
            findings.append(f"forbidden_attribute:{node.attr}")
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name.split(".")[0] in FORBIDDEN_IMPORTS:
                    findings.append(f"forbidden_import:{alias.name}")
        elif isinstance(node, ast.ImportFrom):
            name = (node.module or "").split(".")[0]
            if name in FORBIDDEN_IMPORTS:
                findings.append(f"forbidden_import:{name}")
        elif isinstance(node, ast.Call):
            name = node.func.id if isinstance(node.func, ast.Name) else (
                node.func.attr if isinstance(node.func, ast.Attribute) else ""
            )
            if name in FORBIDDEN_CALLS:
                findings.append(f"forbidden_call:{name}")
    text = target.read_text(encoding="utf-8")
    if "os.O_EXCL" not in text or ".sha256" not in text:
        findings.append("create_once_hashed_evidence_missing")
    for required in ("CONFIG_SCHEMA_VERSION", "config_file", "runtime_provenance", "backtest_spec", "monitoring_max_age_seconds", "expected_kill_switch_generation", "HISTORICAL_BAR_SCHEMA_MISMATCH", "MONITORING_SCOPE_MISMATCH"):
        if required not in text:
            findings.append(f"provenance_contract_missing:{required}")
    if '"POLICY_STATUS"' not in text:
        findings.append("status_only_policy_gate_missing")
    if "MONITORING_REPORT_STALE" not in text:
        findings.append("monitoring_freshness_gate_missing")
    return findings


def readonly_probe(root: Path) -> bool:
    probe = root / ".phase8-inspector-write-probe"
    try:
        with probe.open("xb") as stream:
            stream.write(b"probe")
    except (PermissionError, OSError):
        return True
    else:
        try:
            probe.unlink()
        finally:
            return False


def passed_count(output: str) -> int:
    matches = re.findall(r"(\d+) passed", output)
    return int(matches[-1]) if matches else 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project-root", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--target-commit", required=True)
    args = parser.parse_args()

    root = args.project_root.resolve()
    if not (root / "PHASE8_PLAN.md").is_file():
        raise SystemExit("frozen Phase 8 plan missing")
    if not (root / "src" / "guardian" / "integration.py").is_file():
        raise SystemExit("Phase 8 integration module missing")

    before = manifest(root)
    # Pytest and compileall must never write bytecode/cache files into the
    # Inspector's read-only source snapshot.
    test_env = dict(os.environ)
    test_env["PYTEST_ADDOPTS"] = "-p no:cacheprovider"
    focused = run(
        [sys.executable, "-m", "pytest", "-q", "-x", EXPECTED_TEST_MODULE],
        root, 300, env=test_env,
    )
    full = run(
        [sys.executable, "-m", "pytest", "-q", "-x"],
        root, 900, env=test_env,
    )
    compile_env = dict(test_env)
    pycache_root = args.output.parent / "guardian-p8-pycache"
    pycache_root.mkdir(parents=True, exist_ok=True)
    compile_env["PYTHONPYCACHEPREFIX"] = str(pycache_root)
    compile_result = run(
        [sys.executable, "-m", "compileall", "-q", "src", "scripts", "tests"],
        root, 180, env=compile_env,
    )
    findings = static_scan(root)
    readonly = readonly_probe(root)
    after = manifest(root)
    unchanged = before == after

    verdict = "PASS" if (
        focused["exit_code"] == 0 and passed_count(focused["stdout"] + focused["stderr"]) > 0
        and full["exit_code"] == 0 and passed_count(full["stdout"] + full["stderr"]) > 0
        and compile_result["exit_code"] == 0 and not findings and readonly and unchanged
    ) else "BLOCK"

    result = {
        "verdict": verdict,
        "target_commit": args.target_commit,
        "source_files": len(before),
        "source_manifest_sha256": hashlib.sha256(
            json.dumps(before, sort_keys=True, separators=(",", ":")).encode("utf-8")
        ).hexdigest(),
        "source_unchanged": unchanged,
        "read_only_write_probe_denied": readonly,
        "focused": {
            "exit_code": focused["exit_code"],
            "passed": passed_count(focused["stdout"] + focused["stderr"]),
        },
        "full_suite": {
            "exit_code": full["exit_code"],
            "passed": passed_count(full["stdout"] + full["stderr"]),
        },
        "compileall_exit_code": compile_result["exit_code"],
        "static_findings": findings,
        "logs": {
            "focused": focused,
            "full_suite": full,
            "compileall": compile_result,
        },
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    encoded = (json.dumps(result, sort_keys=True, indent=2) + "\n").encode("utf-8")
    args.output.write_bytes(encoded)
    args.output.with_suffix(args.output.suffix + ".sha256").write_text(
        f"{hashlib.sha256(encoded).hexdigest()}  {args.output.name}\n",
        encoding="ascii",
    )
    print(json.dumps({key: result[key] for key in (
        "verdict", "target_commit", "source_files", "source_manifest_sha256",
        "source_unchanged", "read_only_write_probe_denied", "focused",
        "full_suite", "compileall_exit_code", "static_findings",
    )}, sort_keys=True))
    return 0 if verdict == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
