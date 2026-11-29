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


def run(command, cwd, *, timeout=900, env=None):
    process = subprocess.run(command, cwd=cwd, capture_output=True, text=True, timeout=timeout, env=env)
    return {
        "exit": process.returncode,
        "stdout": process.stdout[-8000:],
        "stderr": process.stderr[-4000:],
    }


def source_manifest(root: pathlib.Path) -> tuple[str, dict[str, str]]:
    excluded_dirs = {".git", ".venv", "data", "artifacts", "wheelhouse", "__pycache__", ".pytest_cache"}
    entries: dict[str, str] = {}
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        relative = path.relative_to(root)
        if any(part in excluded_dirs for part in relative.parts):
            continue
        if path.suffix in {".pyc", ".pyo", ".sqlite", ".sqlite3", ".db"}:
            continue
        entries[relative.as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    encoded = json.dumps(entries, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest(), entries


def static_scan(root: pathlib.Path) -> list[str]:
    targets = [
        root / "src" / "guardian" / "domain" / "backtest.py",
        root / "scripts" / "backtest.py",
    ]
    forbidden_imports = {
        "MetaTrader5", "requests", "httpx", "socket", "urllib.request",
        "http.client", "aiohttp", "websockets", "ftplib",
    }
    forbidden_names = {
        "order_send", "order_check", "order_modify", "order_close",
        "account_info", "positions_get", "copy_rates_from_pos", "copy_ticks_from",
        "balance", "equity", "margin", "margin_free", "profit",
    }
    findings: list[str] = []
    for path in targets:
        if not path.is_file():
            findings.append(f"missing:{path}")
            continue
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name in forbidden_imports:
                        findings.append(f"{path.name}:{node.lineno}:import:{alias.name}")
            elif isinstance(node, ast.ImportFrom):
                module = node.module or ""
                if module in forbidden_imports:
                    findings.append(f"{path.name}:{node.lineno}:from:{module}")
            elif isinstance(node, ast.Attribute) and node.attr in forbidden_names:
                findings.append(f"{path.name}:{node.lineno}:attribute:{node.attr}")
            elif isinstance(node, ast.Name) and node.id in forbidden_names:
                findings.append(f"{path.name}:{node.lineno}:name:{node.id}")
    return findings


def read_boundary_probe(root: pathlib.Path) -> dict[str, object]:
    target = root / "pyproject.toml"
    try:
        content = target.read_bytes()
        return {"read_allowed": True, "bytes": len(content)}
    except OSError as exc:
        return {"read_allowed": False, "detail": repr(exc)}


def write_boundary_probe(root: pathlib.Path) -> dict[str, object]:
    probe = root / ".phase6-inspector-write-probe"
    try:
        probe.write_text("must not be written", encoding="utf-8")
        probe.unlink(missing_ok=True)
        return {"write_denied": False, "detail": "Inspector identity could write to frozen source"}
    except PermissionError:
        return {"write_denied": True, "detail": "write denied by filesystem ACL"}
    except OSError as exc:
        return {"write_denied": False, "detail": repr(exc)}


def mutation_probe(root: pathlib.Path, python: str, temp_root: pathlib.Path) -> dict[str, object]:
    with tempfile.TemporaryDirectory(prefix="guardian-f6-mutant-", dir=temp_root) as folder:
        mutant = pathlib.Path(folder)
        shutil.copytree(root / "src", mutant / "src")
        shutil.copytree(root / "tests", mutant / "tests")
        shutil.copytree(root / "scripts", mutant / "scripts")
        target = mutant / "src" / "guardian" / "domain" / "backtest.py"
        source = target.read_text(encoding="utf-8")
        original = "next_bar = bars[index + 1]"
        if original not in source:
            return {"detected": False, "exit": -1, "detail": "mutation anchor missing"}
        target.write_text(source.replace(original, "next_bar = bars[index]", 1), encoding="utf-8")
        env = dict(os.environ)
        env["PYTHONPATH"] = str(mutant / "src")
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        env["PYTHONPYCACHEPREFIX"] = str(temp_root / "guardian-f6-mutant-pycache")
        result = run(
            [python, "-m", "pytest", "-q", "-p", "no:cacheprovider",
             "tests/unit/test_backtest.py::test_only_next_bar_open_can_fill_a_signal"],
            mutant,
            timeout=180,
            env=env,
        )
        return {
            "detected": result["exit"] != 0,
            "exit": result["exit"],
            "stdout": result["stdout"],
            "stderr": result["stderr"],
        }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project-root", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--target-commit", required=True)
    args = parser.parse_args()

    root = pathlib.Path(args.project_root).resolve()
    output = pathlib.Path(args.output)
    # The venv interpreter is supplied through the dedicated environment variable.
    python = os.environ.get("GUARDIAN_INSPECTOR_PYTHON", "")
    temp_root = pathlib.Path(os.environ.get("INSPECTOR_TEMP", tempfile.gettempdir()))
    result: dict[str, object] = {
        "schema": "guardian-phase6-independent-inspection/v1",
        "verdict": "BLOCK",
        "target_commit": args.target_commit,
        "checks": {},
    }

    if not python or not pathlib.Path(python).is_file():
        result["checks"]["python"] = {"exit": 1, "detail": "Inspector Python interpreter missing"}
        output.write_text(json.dumps(result, indent=2), encoding="utf-8")
        return 1
    if os.environ.get("GITHUB_SHA") != args.target_commit:
        result["checks"]["target_commit"] = {"match": False, "environment_sha": os.environ.get("GITHUB_SHA")}
        output.write_text(json.dumps(result, indent=2), encoding="utf-8")
        return 1

    manifest_before, files_before = source_manifest(root)
    result["checks"]["manifest_before"] = {"sha256": manifest_before, "file_count": len(files_before)}
    result["checks"]["read_boundary"] = read_boundary_probe(root)
    result["checks"]["write_boundary"] = write_boundary_probe(root)

    focused = run(
        [python, "-m", "pytest", "-q", "-p", "no:cacheprovider", "tests/unit/test_backtest.py"],
        root,
        env=dict(os.environ),
    )
    result["checks"]["focused_backtest"] = focused
    if focused["exit"] != 0:
        output.write_text(json.dumps(result, indent=2), encoding="utf-8")
        return 1

    full = run([python, "-m", "pytest", "-q", "-p", "no:cacheprovider"], root, timeout=1200, env=dict(os.environ))
    result["checks"]["full_suite"] = full
    if full["exit"] != 0:
        output.write_text(json.dumps(result, indent=2), encoding="utf-8")
        return 1

    compile_result = run([python, "-m", "compileall", "-q", "src", "scripts", "tests"], root, timeout=300, env=dict(os.environ))
    result["checks"]["compileall"] = compile_result
    if compile_result["exit"] != 0:
        output.write_text(json.dumps(result, indent=2), encoding="utf-8")
        return 1

    findings = static_scan(root)
    result["checks"]["static_scan"] = {"findings": findings, "count": len(findings)}
    mutation = mutation_probe(root, python, temp_root)
    result["checks"]["mutation"] = mutation
    manifest_after, files_after = source_manifest(root)
    result["checks"]["manifest_after"] = {"sha256": manifest_after, "file_count": len(files_after)}
    result["checks"]["source_unchanged"] = manifest_before == manifest_after and files_before == files_after
    result["checks"]["source_sha256"] = {
        rel: files_after[rel]
        for rel in [
            "PHASE6_PLAN.md",
            "DECISIONS_LOG.md",
            "PROJECT_STATE.md",
            "src/guardian/domain/backtest.py",
            "scripts/backtest.py",
            "tests/unit/test_backtest.py",
        ]
        if rel in files_after
    }

    checks = result["checks"]
    passed = (
        checks["read_boundary"]["read_allowed"]
        and checks["write_boundary"]["write_denied"]
        and checks["source_unchanged"]
        and not findings
        and mutation["detected"]
        and focused["exit"] == 0
        and full["exit"] == 0
        and compile_result["exit"] == 0
    )
    result["verdict"] = "PASS" if passed else "BLOCK"
    output.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
