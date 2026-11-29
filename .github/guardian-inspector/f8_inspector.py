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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project-root", required=True)
    ap.add_argument("--output", required=True)
    ap.add_argument("--target-commit", required=True)
    a = ap.parse_args()
    root = pathlib.Path(a.project_root)
    result = {"schema": "guardian-f8-independent-inspection/v1", "verdict": "BLOCK", "checks": {}}
    python = str(root / ".venv" / "Scripts" / "python.exe")

    focused_candidates = [
        "tests/unit/test_firewall_contracts.py",
        "tests/unit/test_firewall_policy.py",
        "tests/unit/test_firewall_risk.py",
        "tests/unit/test_firewall_kill_switch.py",
        "tests/unit/test_firewall_execution_disabled.py",
        "tests/unit/test_firewall_ipc.py",
        "tests/unit/test_firewall_worker.py",
        "tests/unit/test_logging_redaction.py",
        "tests/unit/test_audit_trail.py",
    ]
    missing = [rel for rel in focused_candidates if not (root / rel).is_file()]
    result["checks"]["required_files"] = {"expected": focused_candidates, "missing": missing}
    if missing:
        pathlib.Path(a.output).write_text(json.dumps(result, indent=2), encoding="utf-8")
        return 1
    focused = []
    for rel in focused_candidates:
        code, out, err = run([python, "-m", "pytest", "-q", rel], root)
        focused.append({"test": rel, "exit": code, "stdout_tail": out[-3000:], "stderr_tail": err[-1500:]})
        if code != 0:
            result["checks"]["focused"] = focused
            pathlib.Path(a.output).write_text(json.dumps(result, indent=2), encoding="utf-8")
            return 1
    result["checks"]["focused"] = focused
    source_hashes = {}
    for rel in focused_candidates + [
        "src/guardian/firewall/policy.py",
        "src/guardian/firewall/kill_switch.py",
        "src/guardian/observability/logging_setup.py",
        "src/guardian/audit/trail.py",
    ]:
        source_hashes[rel] = hashlib.sha256((root / rel).read_bytes()).hexdigest()
    result["checks"]["source_sha256"] = source_hashes
    result["checks"]["target_commit"] = a.target_commit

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

    probe = root / ".f8_adversarial_probe.py"
    probe.write_text(
        "from pathlib import Path\n"
        "from tempfile import TemporaryDirectory\n"
        "from guardian.contracts.firewall import FirewallRequest\n"
        "from guardian.firewall.policy import PolicyContext, authorize_request\n"
        "from guardian.firewall.kill_switch import KillSwitchError, KillSwitchStore\n"
        "from guardian.audit.trail import AuditIntegrityError, TamperEvidentAuditTrail\n"
        "from guardian.observability.logging_setup import redact, scrub_mapping\n"
        "from datetime import datetime, timezone\n"
        "ctx=PolicyContext(phase=5, account_mode='DEMO')\n"
        "req=FirewallRequest(request_id='f8', message_type='ORDER_SEND', issued_at_utc=datetime.now(timezone.utc), payload={})\n"
        "assert authorize_request(req, context=ctx).allowed is False\n"
        "with TemporaryDirectory() as d:\n"
        " p=Path(d)/'kill-switch.json'; p.write_bytes(b'corrupt')\n"
        " assert KillSwitchStore(p).is_active() is True\n"
        " s=KillSwitchStore(p); stale=s.activate(); active=s.activate()\n"
        " try: s.recover(expected_generation=stale.generation); raise AssertionError('stale recovery accepted')\n"
        " except KillSwitchError: pass\n"
        " assert s.read().generation == active.generation\n"
        " a=Path(d)/'audit.jsonl'; t=TamperEvidentAuditTrail(a); t.append('SAFE', {'value':'x'})\n"
        " raw=a.read_text().replace('\\\"value\\\":\\\"x\\\"','\\\"value\\\":\\\"tampered\\\"'); a.write_text(raw)\n"
        " try: t.verify(); raise AssertionError('audit tamper accepted')\n"
        " except AuditIntegrityError: pass\n"
        " assert '99887766' not in redact('login=99887766 token=hidden')\n"
        " assert 'balance' not in scrub_mapping({'balance':1,'safe':'ok'})\n",
        encoding="utf-8",
    )
    probe_env = dict(os.environ)
    probe_env["PYTHONPATH"] = str(root / "src")
    code, out, err = run([python, str(probe)], root, env=probe_env)
    result["checks"]["adversarial"] = {"exit": code, "stdout_tail": out[-3000:], "stderr_tail": err[-1500:]}
    probe.unlink(missing_ok=True)
    if code != 0:
        pathlib.Path(a.output).write_text(json.dumps(result, indent=2), encoding="utf-8")
        return 1

    forbidden_calls = {"order_send", "order_check", "order_modify", "order_close", "account_info", "positions_get", "history_deals_get", "history_orders_get"}
    findings = []
    for path in (root / "src" / "guardian").rglob("*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr in forbidden_calls:
                findings.append(f"{path}:{node.lineno}:{node.func.attr}")
            if isinstance(node, ast.Name) and node.id.lower() in {"balance", "equity", "margin", "profit"}:
                findings.append(f"{path}:{node.lineno}:financial-name:{node.id}")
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

    def mutation(target_rel, old, new, test_rel):
        mutant = pathlib.Path(tempfile.mkdtemp(prefix="guardian-f8-mutant-"))
        try:
            shutil.copytree(root / "src", mutant / "src")
            shutil.copytree(root / "tests" / "unit", mutant / "tests" / "unit")
            target = mutant / target_rel
            source = target.read_text(encoding="utf-8")
            if old not in source:
                return False, -1
            target.write_text(source.replace(old, new, 1), encoding="utf-8")
            env = dict(os.environ)
            env["PYTHONPATH"] = str(mutant / "src")
            code, _, _ = run([python, "-m", "pytest", "-q", test_rel], mutant, env=env)
            return code != 0, code
        finally:
            shutil.rmtree(mutant, ignore_errors=True)

    policy_detected, policy_exit = mutation(
        "src/guardian/firewall/policy.py",
        'return PolicyDecision(False, "DEMO_EXECUTION_DISABLED_IN_PHASE_5")',
        'return PolicyDecision(True, "MUTANT")',
        "tests/unit/test_firewall_execution_disabled.py",
    )
    audit_detected, audit_exit = mutation(
        "src/guardian/audit/trail.py",
        'if value["record_sha256"] != _hash_record(base):',
        'if False and value["record_sha256"] != _hash_record(base):',
        "tests/unit/test_audit_trail.py",
    )
    result["checks"]["mutation"] = {
        "policy_mutant_detected": policy_detected,
        "policy_probe_exit": policy_exit,
        "audit_mutant_detected": audit_detected,
        "audit_probe_exit": audit_exit,
    }
    if not (policy_detected and audit_detected):
        pathlib.Path(a.output).write_text(json.dumps(result, indent=2), encoding="utf-8")
        return 1

    result["verdict"] = "PASS"
    pathlib.Path(a.output).write_text(json.dumps(result, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
