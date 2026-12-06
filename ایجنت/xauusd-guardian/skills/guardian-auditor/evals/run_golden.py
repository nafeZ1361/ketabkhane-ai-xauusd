"""Run the 10 golden tasks for the guardian-auditor skill."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SCRIPTS = ROOT / "skills" / "guardian-auditor" / "scripts"
PY = sys.executable


def run(args: list[str], cwd: Path = ROOT) -> subprocess.CompletedProcess:
    return subprocess.run([PY, *args], cwd=cwd, capture_output=True, text=True)


def check_skill() -> bool:
    text = (ROOT / "skills" / "guardian-auditor" / "SKILL.md").read_text(encoding="utf-8")
    head = text.split("---", 2)[1] if text.startswith("---") else ""
    return "name:" in head and "description:" in head


def check_agents() -> bool:
    return len((ROOT / "AGENTS.md").read_text(encoding="utf-8").splitlines()) <= 150


def check_help(path: Path) -> bool:
    return run([str(path), "--help"]).returncode == 0


def check_gate() -> bool:
    return run([str(ROOT / "scripts" / "verify_evidence.py"), "--baseline", "configs/evidence-baseline.json", "--fail-on-legacy"]).returncode == 0


def check_status_table() -> bool:
    payload = {"rows": [{"pr": 1, "branch": "b", "head_sha": "a" * 40, "ci_success": 1, "ci_total": 1, "decision": "D", "merge_state": "open"}]}
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "s.json"
        path.write_text(json.dumps(payload), encoding="utf-8")
        proc = run([str(SCRIPTS / "status_table.py"), "--json", str(path)])
    return proc.returncode == 0 and "rows=1" in proc.stdout


def check_doc_lint() -> bool:
    files = [str(ROOT / "reports" / "P0-summary.md"), str(ROOT / "reports" / "B2b-grid-pbo.md")]
    return run([str(SCRIPTS / "doc_lint.py"), *files]).returncode == 0


def check_backtest() -> bool:
    proc = run([str(SCRIPTS / "backtest_smoke.py")])
    return proc.returncode == 0 and "PASS" in proc.stdout


def check_leakage() -> bool:
    proc = run([str(SCRIPTS / "leakage_probe.py")])
    return proc.returncode == 0 and "PASS" in proc.stdout


def check_registry() -> bool:
    lines = [l for l in (ROOT / "research" / "ledger" / "experiments.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    return len(lines) >= 3 and all("dataset_sha" in json.loads(l) for l in lines)


def main() -> int:
    checks = [
        ("skill_frontmatter", check_skill),
        ("agents_line_budget", check_agents),
        ("verify_evidence_help", lambda: check_help(ROOT / "scripts" / "verify_evidence.py")),
        ("evidence_baseline_gate", check_gate),
        ("status_table_render", check_status_table),
        ("doc_lint_reports", check_doc_lint),
        ("ci_check_help", lambda: check_help(SCRIPTS / "ci_check.py")),
        ("backtest_determinism", check_backtest),
        ("leakage_probe", check_leakage),
        ("registry_schema", check_registry),
    ]
    passed = 0
    for name, fn in checks:
        try:
            ok = bool(fn())
        except Exception as exc:  # pragma: no cover - diagnostic path
            ok = False
            print(f"{name}: ERROR {exc}")
        passed += 1 if ok else 0
        print(f"{name}: {'PASS' if ok else 'FAIL'}")
    print(f"golden: {passed}/{len(checks)}")
    return 0 if passed == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
