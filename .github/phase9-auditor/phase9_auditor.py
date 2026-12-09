from __future__ import annotations
import argparse, ast, hashlib, json, os, re, shutil, subprocess, tempfile, uuid
from pathlib import Path

TARGET = "517e644e431da4e8489a437665f3393576285465"
FORBIDDEN = {"order_send", "order_check", "order_modify", "order_close", "positions_get", "orders_get", "account_info"}
NETWORK = {"requests", "httpx", "socket", "websocket"}

def manifest(root: Path):
    out = {}
    excluded = {".git", ".venv", "__pycache__", ".pytest_cache", "data"}
    for p in sorted(root.rglob("*")):
        if p.is_file() and not any(part in excluded for part in p.parts):
            out[p.relative_to(root).as_posix()] = hashlib.sha256(p.read_bytes()).hexdigest()
    return out

def run(cmd, root, timeout, extra_env=None):
    env = os.environ.copy()
    env.update(extra_env or {})
    try:
        r = subprocess.run(cmd, cwd=root, capture_output=True, text=True, timeout=timeout, env=env)
        return {"exit_code": r.returncode, "stdout": r.stdout[-30000:], "stderr": r.stderr[-15000:]}
    except subprocess.TimeoutExpired as e:
        return {"exit_code": 124, "stdout": (e.stdout or "")[-30000:] if isinstance(e.stdout, str) else "", "stderr": "command_timeout"}

def count_passed(x):
    m = re.findall(r"(\\d+) passed", x)
    return int(m[-1]) if m else 0

def scan(root):
    findings = []
    for p in list(root.glob("src/**/*.py")) + list(root.glob("scripts/**/*.py")):
        try:
            tree = ast.parse(p.read_text(encoding="utf-8"))
        except Exception as e:
            findings.append({"kind": "syntax", "path": str(p.relative_to(root)), "detail": str(e)})
            continue
        for n in ast.walk(tree):
            if isinstance(n, ast.Call):
                name = n.func.id if isinstance(n.func, ast.Name) else (n.func.attr if isinstance(n.func, ast.Attribute) else "")
                if name in FORBIDDEN:
                    findings.append({"kind": "execution_call", "path": str(p.relative_to(root)), "detail": name})
            if isinstance(n, ast.Import):
                for alias in n.names:
                    if alias.name.split(".")[0] in NETWORK:
                        findings.append({"kind": "network_import", "path": str(p.relative_to(root)), "detail": alias.name})
            if isinstance(n, ast.ImportFrom) and (n.module or "").split(".")[0] in NETWORK:
                findings.append({"kind": "network_import", "path": str(p.relative_to(root)), "detail": n.module or ""})
    return findings

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--target-commit", required=True)
    ap.add_argument("--auditor-sid", required=True)
    ap.add_argument("--runner-sid", required=True)
    a = ap.parse_args()

    root = a.root.resolve()
    before = manifest(root)
    required = ["PHASE8_PLAN.md", "PHASE9_PLAN.md", "PROJECT_STATE.md", "DECISIONS_LOG.md"]
    docs = {name: (root / name).is_file() for name in required}
    p8 = (root / "PHASE8_PLAN.md").read_text(encoding="utf-8") if docs["PHASE8_PLAN.md"] else ""
    p9 = (root / "PHASE9_PLAN.md").read_text(encoding="utf-8") if docs["PHASE9_PLAN.md"] else ""
    state = (root / "PROJECT_STATE.md").read_text(encoding="utf-8") if docs["PROJECT_STATE.md"] else ""
    decisions = (root / "DECISIONS_LOG.md").read_text(encoding="utf-8") if docs["DECISIONS_LOG.md"] else ""
    py = os.environ["PYTHON"]

    # The inspected source stays read-only. Tests and bytecode compilation run
    # against a disposable writable copy; the original snapshot is hashed again.
    work = Path(tempfile.mkdtemp(prefix="guardian-p9-test-"))
    test_root = work / "source"
    shutil.copytree(root, test_root, ignore=shutil.ignore_patterns(".git", ".venv", "__pycache__", ".pytest_cache", "data"))
    cache = work / "pycache"
    focused = run([py, "-m", "pytest", "-q", "-x", "tests/unit/test_integration.py"], test_root, 600,
                  {"PYTHONDONTWRITEBYTECODE": "1", "PYTHONPYCACHEPREFIX": str(cache / "focused")})
    full = run([py, "-m", "pytest", "-q", "-x"], test_root, 1800,
               {"PYTHONDONTWRITEBYTECODE": "1", "PYTHONPYCACHEPREFIX": str(cache / "full")})
    comp = run([py, "-m", "compileall", "-q", "src", "scripts", "tests"], test_root, 300,
               {"PYTHONPYCACHEPREFIX": str(cache / "compileall")})
    findings = scan(root)

    probe = root / (".phase9-auditor-write-probe-" + uuid.uuid4().hex)
    try:
        with probe.open("xb") as handle:
            handle.write(b"probe")
        probe_created = True
    except (PermissionError, OSError):
        probe_created = False
    if probe.exists():
        probe.unlink()
    unchanged = before == manifest(root)

    p8_accepted = ("D-052" in p8 and re.search(r"Status:\\s*ACCEPTED", p8, re.I) is not None
                   and "D-052" in decisions)
    p9_preregistered = ("PRE-REGISTERED" in p9 and
                        re.search(r"\\|\\s*9 Independent audit\\s*\\|\\s*NOT STARTED\\s*\\|", state, re.I) is not None)
    checks = {
        "target_commit_exact": a.target_commit == TARGET,
        "required_docs": all(docs.values()),
        "phase8_acceptance_recorded": p8_accepted,
        "phase9_pre_registered": p9_preregistered,
        "focused_tests": focused["exit_code"] == 0 and count_passed(focused["stdout"] + focused["stderr"]) > 0,
        "full_suite": full["exit_code"] == 0 and count_passed(full["stdout"] + full["stderr"]) > 0,
        "compileall": comp["exit_code"] == 0,
        "safety_scan_clean": not findings,
        "read_only_probe_denied": not probe_created,
        "source_unchanged": unchanged,
        "independent_identity": a.auditor_sid != a.runner_sid,
    }
    verdict = "PASS" if all(checks.values()) else "BLOCK"
    result = {
        "verdict": verdict, "target_commit": a.target_commit,
        "auditor_identity": {"auditor_sid": a.auditor_sid, "runner_sid": a.runner_sid, "distinct": a.auditor_sid != a.runner_sid},
        "checks": checks, "required_docs": docs,
        "focused": {"exit_code": focused["exit_code"], "passed": count_passed(focused["stdout"] + focused["stderr"])},
        "full_suite": {"exit_code": full["exit_code"], "passed": count_passed(full["stdout"] + full["stderr"])},
        "compileall_exit_code": comp["exit_code"], "safety_findings": findings,
        "source_files": len(before),
        "source_manifest_sha256": hashlib.sha256(json.dumps(before, sort_keys=True, separators=(",", ":")).encode()).hexdigest(),
        "source_unchanged": unchanged,
        "logs": {"focused": focused, "full_suite": full, "compileall": comp},
    }
    a.output.parent.mkdir(parents=True, exist_ok=True)
    raw = (json.dumps(result, sort_keys=True, indent=2) + "\\n").encode()
    a.output.write_bytes(raw)
    a.output.with_suffix(a.output.suffix + ".sha256").write_text(f"{hashlib.sha256(raw).hexdigest()}  {a.output.name}\\n", encoding="ascii")
    print(json.dumps({"verdict": verdict, "checks": checks, "focused": result["focused"],
                      "full_suite": result["full_suite"], "compileall_exit_code": comp["exit_code"],
                      "safety_findings": findings}, sort_keys=True))
    shutil.rmtree(work, ignore_errors=True)
    return 0 if verdict == "PASS" else 1

if __name__ == "__main__":
    raise SystemExit(main())
