from __future__ import annotations

import argparse
import ast
import hashlib
import json
import os
import pathlib
import py_compile
import shutil
import subprocess
import tempfile


EXCLUDED = {".git", ".venv", "data", "artifacts", "wheelhouse", "__pycache__", ".pytest_cache"}
FORBIDDEN_IMPORTS = {
    "MetaTrader5", "requests", "httpx", "socket", "urllib.request",
    "http.client", "aiohttp", "websockets", "ftplib",
}
FORBIDDEN_NAMES = {
    "order_send", "order_check", "order_modify", "order_close",
    "account_info", "positions_get", "copy_rates_from_pos", "copy_ticks_from",
    "balance", "equity", "margin", "margin_free", "profit",
}


def run(command, cwd, *, timeout=1200, env=None):
    try:
        process = subprocess.run(
            command, cwd=cwd, capture_output=True, text=True,
            timeout=timeout, env=env, check=False,
        )
        return {
            "exit": process.returncode,
            "stdout": process.stdout[-10000:],
            "stderr": process.stderr[-6000:],
        }
    except subprocess.TimeoutExpired as exc:
        return {"exit": 124, "stdout": str(exc.stdout or "")[-10000:],
                "stderr": "timeout: " + str(exc)[-2000:]}


def source_manifest(root: pathlib.Path):
    entries = {}
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        relative = path.relative_to(root)
        if any(part in EXCLUDED for part in relative.parts):
            continue
        if path.suffix in {".pyc", ".pyo", ".sqlite", ".sqlite3", ".db"}:
            continue
        entries[relative.as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    encoded = json.dumps(entries, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(encoded).hexdigest(), entries


def compile_sources(root: pathlib.Path, temp_root: pathlib.Path):
    output_root = temp_root / "guardian-p7-bytecode"
    compiled = 0
    try:
        for source in sorted(root.rglob("*.py")):
            relative = source.relative_to(root)
            destination = output_root / (relative.as_posix() + ".pyc")
            destination.parent.mkdir(parents=True, exist_ok=True)
            py_compile.compile(
                str(source), cfile=str(destination), doraise=True, optimize=0,
            )
            compiled += 1
        return {"exit": 0, "compiled_files": compiled}
    except Exception as exc:
        return {"exit": 1, "compiled_files": compiled, "error_type": type(exc).__name__}


def static_scan(root: pathlib.Path):
    targets = [
        root / "src" / "guardian" / "monitoring.py",
        root / "src" / "guardian" / "adapters" / "process_probe.py",
        root / "scripts" / "monitor.py",
        root / "scripts" / "worker_supervisor.py",
        root / "src" / "guardian" / "firewall" / "worker_state.py",
        root / "src" / "guardian" / "firewall" / "supervisor.py",
    ]
    findings = []
    for path in targets:
        if not path.is_file():
            findings.append("missing:" + str(path))
            continue
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name in FORBIDDEN_IMPORTS:
                        findings.append(f"{path.name}:{node.lineno}:import:{alias.name}")
            elif isinstance(node, ast.ImportFrom):
                module = node.module or ""
                if module in FORBIDDEN_IMPORTS:
                    findings.append(f"{path.name}:{node.lineno}:from:{module}")
            elif isinstance(node, ast.Attribute) and node.attr in FORBIDDEN_NAMES:
                findings.append(f"{path.name}:{node.lineno}:attribute:{node.attr}")
            elif isinstance(node, ast.Name) and node.id in FORBIDDEN_NAMES:
                findings.append(f"{path.name}:{node.lineno}:name:{node.id}")
    return findings


def boundary_probe(root: pathlib.Path):
    try:
        size = (root / "pyproject.toml").stat().st_size
        probe = root / ".phase7-inspector-write-probe"
        try:
            probe.write_text("must not be written", encoding="utf-8")
            probe.unlink(missing_ok=True)
            return {"read_allowed": True, "write_denied": False, "bytes": size}
        except PermissionError:
            return {"read_allowed": True, "write_denied": True, "bytes": size}
        except OSError as exc:
            return {"read_allowed": True, "write_denied": False, "bytes": size,
                    "write_error": type(exc).__name__}
    except OSError as exc:
        return {"read_allowed": False, "write_denied": False, "error": type(exc).__name__}


def mutation_probe(root: pathlib.Path, python: str, temp_root: pathlib.Path, *, kind: str):
    with tempfile.TemporaryDirectory(prefix="guardian-p7-mutant-", dir=temp_root) as folder:
        mutant = pathlib.Path(folder) / "project"
        shutil.copytree(root, mutant, ignore=shutil.ignore_patterns(
            ".git", ".venv", "data", "artifacts", "wheelhouse",
            "__pycache__", ".pytest_cache",
        ))
        target = mutant / "src" / "guardian" / "monitoring.py"
        source = target.read_text(encoding="utf-8")
        if kind == "stale-heartbeat":
            old = "if age < 0 or age > timeout_s or not raw[\"restricted\"] or not raw[\"ipc_authenticated\"]:"
            new = "if age < -1 or not raw[\"restricted\"] or not raw[\"ipc_authenticated\"]:"
            test = "tests/unit/test_monitoring.py::test_stale_worker_heartbeat_blocks"
        elif kind == "audit-integrity":
            old = "count = TamperEvidentAuditTrail(audit_path).verify()"
            new = "count = 1"
            test = "tests/unit/test_monitoring.py::test_tampered_audit_trail_blocks"
        else:
            return {"detected": False, "exit": -1, "detail": "unknown mutation"}
        if old not in source:
            return {"detected": False, "exit": -1, "detail": "mutation anchor missing"}
        target.write_text(source.replace(old, new, 1), encoding="utf-8")
        env = dict(os.environ)
        env["PYTHONPATH"] = str(mutant / "src")
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        env["PYTHONPYCACHEPREFIX"] = str(temp_root / ("guardian-p7-" + kind + "-pycache"))
        result = run(
            [python, "-m", "pytest", "-q", "-p", "no:cacheprovider", test],
            mutant, timeout=180, env=env,
        )
        return {"detected": result["exit"] != 0, **result}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--project-root", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--target-commit", required=True)
    args = parser.parse_args()
    root = pathlib.Path(args.project_root).resolve()
    output = pathlib.Path(args.output)
    python = os.environ.get("GUARDIAN_INSPECTOR_PYTHON", "")
    temp_root = pathlib.Path(os.environ.get("INSPECTOR_TEMP", tempfile.gettempdir()))
    result = {
        "schema": "guardian-phase7-independent-inspection/v1",
        "verdict": "BLOCK",
        "target_commit": args.target_commit,
        "checks": {},
    }
    if not python or not pathlib.Path(python).is_file():
        result["checks"]["python"] = {"exit": 1, "detail": "Inspector Python missing"}
        output.write_text(json.dumps(result, indent=2), encoding="utf-8")
        return 1
    if os.environ.get("GITHUB_SHA") != args.target_commit:
        result["checks"]["target_commit"] = {
            "match": False, "environment_sha": os.environ.get("GITHUB_SHA")
        }
        output.write_text(json.dumps(result, indent=2), encoding="utf-8")
        return 1

    before_hash, before_files = source_manifest(root)
    result["checks"]["manifest_before"] = {
        "sha256": before_hash, "file_count": len(before_files)
    }
    result["checks"]["filesystem_boundary"] = boundary_probe(root)

    focused = run(
        [python, "-m", "pytest", "-q", "-p", "no:cacheprovider",
         "tests/unit/test_monitoring.py", "tests/unit/test_worker_state.py",
         "tests/unit/test_firewall_worker.py", "tests/unit/test_worker_supervisor.py"], root, timeout=600, env=dict(os.environ),
    )
    result["checks"]["focused_monitoring"] = focused
    full = run(
        [python, "-m", "pytest", "-q", "-p", "no:cacheprovider"],
        root, timeout=1500, env=dict(os.environ),
    )
    result["checks"]["full_suite"] = full
    result["checks"]["compileall"] = compile_sources(root, temp_root)
    findings = static_scan(root)
    result["checks"]["static_scan"] = {"count": len(findings), "findings": findings}
    mutations = {
        "stale_heartbeat": mutation_probe(root, python, temp_root, kind="stale-heartbeat"),
        "audit_integrity": mutation_probe(root, python, temp_root, kind="audit-integrity"),
    }
    result["checks"]["mutations"] = mutations
    after_hash, after_files = source_manifest(root)
    result["checks"]["manifest_after"] = {
        "sha256": after_hash, "file_count": len(after_files)
    }
    result["checks"]["source_unchanged"] = before_hash == after_hash and before_files == after_files
    result["checks"]["source_files_sha256"] = {
        name: after_files[name]
        for name in [
            "PHASE7_PLAN.md", "DECISIONS_LOG.md", "PROJECT_STATE.md",
            "src/guardian/monitoring.py", "src/guardian/adapters/process_probe.py",
            "scripts/monitor.py", "scripts/worker_supervisor.py",
            "src/guardian/firewall/worker_state.py", "src/guardian/firewall/supervisor.py",
            "tests/unit/test_monitoring.py", "tests/unit/test_worker_state.py",
            "tests/unit/test_worker_supervisor.py",
        ] if name in after_files
    }
    boundary = result["checks"]["filesystem_boundary"]
    passed = (
        boundary.get("read_allowed") is True
        and boundary.get("write_denied") is True
        and result["checks"]["source_unchanged"] is True
        and not findings
        and focused["exit"] == 0
        and full["exit"] == 0
        and compiled["exit"] == 0
        and mutations["stale_heartbeat"]["detected"] is True
        and mutations["audit_integrity"]["detected"] is True
    )
    result["verdict"] = "PASS" if passed else "BLOCK"
    output.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
