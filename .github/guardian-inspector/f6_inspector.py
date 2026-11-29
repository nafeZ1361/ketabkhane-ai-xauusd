from __future__ import annotations

import argparse
import ast
import hashlib
import json
import pathlib
import shutil
import subprocess
import tempfile


def run(cmd, cwd, timeout=300):
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout)
    return p.returncode, p.stdout, p.stderr


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project-root", required=True)
    ap.add_argument("--output", required=True)
    ap.add_argument("--target-commit", required=True)
    a = ap.parse_args()
    root = pathlib.Path(a.project_root)
    result = {"schema": "guardian-f6-independent-inspection/v1", "verdict": "BLOCK", "checks": {}}

    test_path = root / "tests" / "unit" / "test_firewall_execution_disabled.py"
    result["checks"]["source_probe"] = {
        "cwd": str(root),
        "test_exists": test_path.exists(),
        "test_path": str(test_path),
        "test_sha256": hashlib.sha256(test_path.read_bytes()).hexdigest() if test_path.exists() else None,
        "test_excerpt": test_path.read_text(encoding="utf-8").splitlines()[:120] if test_path.exists() else [],
    }

    python = str(root / ".venv" / "Scripts" / "python.exe")
    code, out, err = run([python, "-m", "pytest", "-q", "tests/unit/test_firewall_execution_disabled.py"], root)
    result["checks"]["focused"] = {"exit": code, "stdout_tail": out[-5000:], "stderr_tail": err[-2000:]}
    if code != 0:
        pathlib.Path(a.output).write_text(json.dumps(result, indent=2), encoding="utf-8")
        return 1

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
    forbidden_imports = {"MetaTrader5"}
    findings = []
    for path in (root / "src" / "guardian").rglob("*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr in forbidden_calls:
                findings.append(f"{path}:{node.lineno}:{node.func.attr}")
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name in forbidden_imports:
                        findings.append(f"{path}:{node.lineno}:import:{alias.name}")
            if isinstance(node, ast.ImportFrom) and node.module in forbidden_imports:
                findings.append(f"{path}:{node.lineno}:from:{node.module}")
    result["checks"]["static"] = {"forbidden_findings": findings}
    if findings:
        pathlib.Path(a.output).write_text(json.dumps(result, indent=2), encoding="utf-8")
        return 1

    mutant_root = pathlib.Path(tempfile.mkdtemp(prefix="guardian-f6-mutant-"))
    try:
        shutil.copytree(root / "src", mutant_root / "src")
        shutil.copytree(root / "tests" / "unit", mutant_root / "tests" / "unit")
        mutated_path = mutant_root / "src" / "guardian" / "firewall" / "policy.py"
        policy = mutated_path.read_text(encoding="utf-8")
        mutated = policy.replace(
            'return PolicyDecision(False, "DEMO_EXECUTION_DISABLED_IN_PHASE_5")',
            'return PolicyDecision(True, "MUTANT")',
            1,
        )
        mutated_path.write_text(mutated, encoding="utf-8")
        env = dict(__import__("os").environ)
        env["PYTHONPATH"] = str(mutant_root / "src")
        code, out, err = subprocess.run(
            [python, "-m", "pytest", "-q", "tests/unit/test_firewall_execution_disabled.py"],
            cwd=mutant_root,
            capture_output=True,
            text=True,
            timeout=300,
            env=env,
        ).returncode, "", ""
        mutation_detected = code != 0
        result["checks"]["mutation"] = {
            "mutant_created": True,
            "probe_exit": code,
            "control_detected": mutation_detected,
            "stdout_tail": out[-2000:],
            "stderr_tail": err[-2000:],
        }
    finally:
        shutil.rmtree(mutant_root, ignore_errors=True)
    if not mutation_detected:
        pathlib.Path(a.output).write_text(json.dumps(result, indent=2), encoding="utf-8")
        return 1

    result["verdict"] = "PASS"
    pathlib.Path(a.output).write_text(json.dumps(result, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
