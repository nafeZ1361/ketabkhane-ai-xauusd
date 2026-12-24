"""F1 mutation instrument (Developer-side, disposable copy).

Applies one single-point mutation at a time to a disposable copy of the F1
contract module, runs the focused firewall test file, records exactly which
tests die, restores the pristine bytes, and proves restoration by SHA-256.

ASCII only. Never writes to the frozen snapshot.
"""

from __future__ import annotations

import hashlib
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys

CANDIDATE = pathlib.Path(r"C:\GuardianF1\cand-f1cov-20261126\ایجنت\xauusd-guardian")
WORK = pathlib.Path(r"C:\GuardianF1\mut-20261126")
PYTHON = pathlib.Path(
    r"C:\Users\icFixer.ir\Desktop\پروژه ایجنت\ایجنت\xauusd-guardian\.venv\Scripts\python.exe"
)
AUDIT = pathlib.Path(sys.argv[1])
SOURCE = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else CANDIDATE
RESULTS_NAME = sys.argv[3] if len(sys.argv) > 3 else "mutation-results.json"
TARGET_REL = pathlib.Path("src/guardian/contracts/firewall.py")

MUTATIONS = [
    (
        "M1_schema_exact_int_type",
        "if type(schema_version) is not int or schema_version != FIREWALL_SCHEMA_VERSION:",
        "if schema_version != FIREWALL_SCHEMA_VERSION:",
    ),
    (
        "M2_json_nesting_depth_bound",
        "    if depth > MAX_JSON_NESTING_DEPTH:",
        "    if False:  # mutation M2",
    ),
    (
        "M3_payload_refreeze_mappingproxy",
        "        return MappingProxyType(",
        "        return dict(",
    ),
    (
        "M4_utc_offset_requirement",
        "        if offset != timedelta(0):",
        "        if False:  # mutation M4",
    ),
    (
        "M5_non_finite_float_rejection",
        '        if value != value or value in (float("inf"), float("-inf")):',
        "        if False:  # mutation M5",
    ),
    (
        "M6_empty_object_key_rejection",
        "            if type(key) is not str or not key:",
        "            if type(key) is not str:",
    ),
]


def sha256_file(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def stage() -> None:
    if WORK.exists():
        shutil.rmtree(WORK)
    WORK.mkdir(parents=True)
    for name in ("src", "tests", "scripts"):
        src = SOURCE / name
        if src.is_dir():
            shutil.copytree(src, WORK / name)
    for name in ("pyproject.toml",):
        src = SOURCE / name
        if src.is_file():
            shutil.copy2(src, WORK / name)
    # keep the tree free of build residue from the source copy
    for cache in WORK.rglob("__pycache__"):
        shutil.rmtree(cache, ignore_errors=True)


def run_pytest() -> tuple[int, str, list[str]]:
    env = dict(os.environ)
    env["PYTHONPATH"] = str(WORK / "src")
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    proc = subprocess.run(
        [
            str(PYTHON),
            "-m",
            "pytest",
            "-o",
            "addopts=",
            "-q",
            "-p",
            "no:cacheprovider",
            "--tb=no",
            "-rf",
            "tests/unit/test_firewall_contracts.py",
        ],
        cwd=str(WORK),
        env=env,
        capture_output=True,
        text=True,
    )
    output = proc.stdout + proc.stderr
    failed = sorted(set(re.findall(r"^FAILED\s+(\S+)", output, re.MULTILINE)))
    return proc.returncode, output, failed


def summary_line(output: str) -> str:
    lines = [ln.strip() for ln in output.splitlines() if ln.strip()]
    for line in reversed(lines):
        if re.search(r"\b(passed|failed|error)\b", line):
            return line
    return lines[-1] if lines else "<no output>"


def main() -> int:
    stage()
    target = WORK / TARGET_REL
    pristine = WORK / "firewall.pristine.py"
    shutil.copy2(target, pristine)
    pristine_hash = sha256_file(pristine)

    AUDIT.mkdir(parents=True, exist_ok=True)
    results = []

    baseline_exit, baseline_out, _ = run_pytest()
    results.append(
        {
            "mutation": "BASELINE_no_mutation",
            "exit": baseline_exit,
            "summary": summary_line(baseline_out),
            "killed_tests": [],
            "killed_count": 0,
            "restored_hash_ok": True,
        }
    )

    for name, old, new in MUTATIONS:
        text = pristine.read_text(encoding="utf-8")
        occurrences = text.count(old)
        if occurrences != 1:
            results.append(
                {
                    "mutation": name,
                    "exit": None,
                    "summary": f"ABORT: anchor count {occurrences} != 1",
                    "killed_tests": [],
                    "killed_count": 0,
                    "restored_hash_ok": sha256_file(target) == pristine_hash,
                }
            )
            continue
        target.write_text(text.replace(old, new, 1), encoding="utf-8", newline="")
        exit_code, output, failed = run_pytest()
        harness = WORK / f"{name}.pytest.log"
        harness.write_text(output, encoding="utf-8")
        shutil.copy2(pristine, target)
        restored = sha256_file(target) == pristine_hash
        results.append(
            {
                "mutation": name,
                "exit": exit_code,
                "summary": summary_line(output),
                "killed_tests": failed,
                "killed_count": len(failed),
                "restored_hash_ok": restored,
            }
        )

    final_exit, final_out, _ = run_pytest()
    results.append(
        {
            "mutation": "FINAL_restored",
            "exit": final_exit,
            "summary": summary_line(final_out),
            "killed_tests": [],
            "killed_count": 0,
            "restored_hash_ok": sha256_file(target) == pristine_hash,
        }
    )

    env = dict(os.environ)
    env["PYTHONPATH"] = str(WORK / "src")
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    compileall = subprocess.run(
        [str(PYTHON), "-m", "compileall", "-q", "src", "scripts", "tests"],
        cwd=str(WORK),
        env=env,
        capture_output=True,
        text=True,
    )

    payload = {
        "pristine_sha256": pristine_hash,
        "candidate_sha256": sha256_file(SOURCE / TARGET_REL),
        "source_root": str(SOURCE),
        "compileall_exit": compileall.returncode,
        "results": results,
    }
    (AUDIT / RESULTS_NAME).write_text(
        json.dumps(payload, indent=2), encoding="utf-8"
    )

    print("pristine_sha256=" + pristine_hash)
    print("candidate_sha256=" + payload["candidate_sha256"])
    print("compileall_exit=%d" % compileall.returncode)
    for row in results:
        print(
            "%-34s exit=%-4s killed=%-2d restored=%s | %s"
            % (
                row["mutation"],
                row["exit"],
                row["killed_count"],
                row["restored_hash_ok"],
                row["summary"],
            )
        )
        for test_id in row["killed_tests"]:
            print("    KILLED " + test_id)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
