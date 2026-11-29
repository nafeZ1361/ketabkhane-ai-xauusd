from __future__ import annotations

import argparse
import ast
import hashlib
import json
import os
import pathlib
import shutil
import subprocess
import tempfile


def run(cmd, cwd, timeout=300, env=None):
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout, env=env)
    return p.returncode, p.stdout, p.stderr


def mutation_test(root: pathlib.Path, target_rel: str, old: str, new: str, test_path: str):
    mutant = pathlib.Path(tempfile.mkdtemp(prefix="guardian-f7-mutant-"))
    try:
        shutil.copytree(root / "src", mutant / "src")
        shutil.copytree(root / "tests" / "unit", mutant / "tests" / "unit")
        target = mutant / target_rel
        source = target.read_text(encoding="utf-8")
        if old not in source:
            return False, -1, "", "mutation anchor missing"
        target.write_text(source.replace(old, new, 1), encoding="utf-8")
        env = dict(os.environ)
        env["PYTHONPATH"] = str(mutant / "src")
        code, out, err = run(
            [str(root / ".venv" / "Scripts" / "python.exe"), "-m", "pytest", "-q", test_path],
            mutant,
            env=env,
        )
        return code != 0, code, out, err
    finally:
        shutil.rmtree(mutant, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project-root", required=True)
    ap.add_argument("--output", required=True)
    ap.add_argument("--target-commit", required=True)
    a = ap.parse_args()
    root = pathlib.Path(a.project_root)
    result = {"schema": "guardian-f7-independent-inspection/v1", "verdict": "BLOCK", "checks": {}}

    tests = [
        "tests/unit/test_logging_redaction.py",
        "tests/unit/test_audit_trail.py",
    ]
    excerpts = {}
    for rel in tests:
        path = root / rel
        excerpts[rel] = {
            "exists": path.exists(),
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else None,
            "excerpt": path.read_text(encoding="utf-8").splitlines()[:140] if path.exists() else [],
        }
    result["checks"]["source_probe"] = {"cwd": str(root), "tests": excerpts}

    python = str(root / ".venv" / "Scripts" / "python.exe")
    focused_results = {}
    for test in tests:
        code, out, err = run([python, "-m", "pytest", "-q", test], root)
        focused_results[test] = {"exit": code, "stdout_tail": out[-5000:], "stderr_tail": err[-2000:]}
        if code != 0:
            result["checks"]["focused"] = focused_results
            pathlib.Path(a.output).write_text(json.dumps(result, indent=2), encoding="utf-8")
            return 1
    result["checks"]["focused"] = focused_results

    code, out, err = run([python, "-m", "pytest", "-q"], root)
    result["checks"]["full"] = {"exit": code, "stdout_tail": out[-5000:], "stderr_tail": err[-2000:]}
    if code != 0:
        pathlib.Path(a.output).write_text(json.dumps(result, indent=2), encoding="utf-8")
        return 1

    code, out, err = run([python, "-m", "compileall", "-q", "src", "scripts", "tests"], root)
    result["checks"]["compileall"] = {"exit": code, "stdout_tail": out[-2000:], "stderr_tail": err[-1000:]}
    if code != 0:
        pathlib.Path(a.output).write_text(json.dumps(result, indent=2), encoding="utf-8")
        return 1

    forbidden_calls = {"order_send", "order_check", "order_modify", "order_close"}
    findings = []
    for path in (root / "src" / "guardian").rglob("*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr in forbidden_calls:
                findings.append(f"{path}:{node.lineno}:{node.func.attr}")
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name == "MetaTrader5":
                        findings.append(f"{path}:{node.lineno}:import:MetaTrader5")
            if isinstance(node, ast.ImportFrom) and node.module == "MetaTrader5":
                findings.append(f"{path}:{node.lineno}:from:MetaTrader5")
    result["checks"]["static"] = {"forbidden_findings": findings}
    if findings:
        pathlib.Path(a.output).write_text(json.dumps(result, indent=2), encoding="utf-8")
        return 1

    redaction_detected, redaction_exit, redaction_out, redaction_err = mutation_test(
        root,
        "src/guardian/observability/logging_setup.py",
        "return _scrub_value(data)",
        "return data",
        "tests/unit/test_logging_redaction.py",
    )
    audit_detected, audit_exit, audit_out, audit_err = mutation_test(
        root,
        "src/guardian/audit/trail.py",
        'if value["record_sha256"] != _hash_record(base):',
        'if False and value["record_sha256"] != _hash_record(base):',
        "tests/unit/test_audit_trail.py",
    )
    result["checks"]["mutation"] = {
        "redaction_mutant_detected": redaction_detected,
        "redaction_probe_exit": redaction_exit,
        "audit_mutant_detected": audit_detected,
        "audit_probe_exit": audit_exit,
        "stdout_tail": (redaction_out + audit_out)[-4000:],
        "stderr_tail": (redaction_err + audit_err)[-4000:],
    }
    if not (redaction_detected and audit_detected):
        pathlib.Path(a.output).write_text(json.dumps(result, indent=2), encoding="utf-8")
        return 1

    result["verdict"] = "PASS"
    pathlib.Path(a.output).write_text(json.dumps(result, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
