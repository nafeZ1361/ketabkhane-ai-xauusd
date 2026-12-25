"""Targeted mutation proof for the three Phase 6 exit semantics.

For each mutation: apply it to a disposable copy, run (a) the corresponding test
alone and (b) the whole focused file, record results, restore, re-verify the hash.
The custody snapshot is never written to.

ASCII only.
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

SOURCE = pathlib.Path(sys.argv[1])
WORK = pathlib.Path(r"C:\GuardianP6\mut-targeted")
PYTHON = pathlib.Path(
    r"C:\Users\icFixer.ir\Desktop\پروژه ایجنت\ایجنت\xauusd-guardian\.venv\Scripts\python.exe"
)
AUDIT = pathlib.Path(sys.argv[2])
DOMAIN = pathlib.Path("src/guardian/domain/backtest.py")
TESTFILE = "tests/unit/test_backtest.py"

MUTATIONS = [
    (
        "M4_stop_first_collision",
        '    if stop_hit:\n        return position.stop_price, "STOP_LOSS"',
        '    if False:  # mutation M4\n        return position.stop_price, "STOP_LOSS"',
        TESTFILE + "::test_same_bar_stop_target_collision_is_stop_first",
    ),
    (
        "M5_gap_stop_fills_at_open",
        '        if opening <= position.stop_price:\n            return opening, "STOP_GAP"',
        '        if False:  # mutation M5\n            return opening, "STOP_GAP"',
        TESTFILE + "::test_long_stop_gap_fills_at_adverse_bar_open",
    ),
    (
        "M9_opposite_signal_exit",
        "            if hit is None and previous_signal is not None and previous_signal.direction not in (Direction.FLAT, position.direction):",
        "            if False:  # mutation M9",
        TESTFILE + "::test_opposite_closed_bar_signal_exits_at_current_open_before_intrabar",
    ),
]


def sha(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def stage() -> None:
    if WORK.exists():
        shutil.rmtree(WORK)
    WORK.mkdir(parents=True)
    for name in ("src", "tests", "scripts"):
        if (SOURCE / name).is_dir():
            shutil.copytree(SOURCE / name, WORK / name)
    if (SOURCE / "pyproject.toml").is_file():
        shutil.copy2(SOURCE / "pyproject.toml", WORK / "pyproject.toml")
    for cache in WORK.rglob("__pycache__"):
        shutil.rmtree(cache, ignore_errors=True)


def run(*targets: str) -> tuple[int, str, list[str]]:
    env = dict(os.environ)
    env["PYTHONPATH"] = str(WORK / "src")
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    proc = subprocess.run(
        [str(PYTHON), "-m", "pytest", "-o", "addopts=", "-q", "-p", "no:cacheprovider",
         "--tb=line", "-rf", *targets],
        cwd=str(WORK), env=env, capture_output=True, text=True,
    )
    out = proc.stdout + proc.stderr
    failed = sorted(set(re.findall(r"^FAILED\s+(\S+)", out, re.MULTILINE)))
    return proc.returncode, out, failed


def main() -> int:
    stage()
    AUDIT.mkdir(parents=True, exist_ok=True)
    target = WORK / DOMAIN
    pristine = sha(target)
    rows = []

    for name, old, new, test_id in MUTATIONS:
        text = target.read_text(encoding="utf-8")
        if text.count(old) != 1:
            rows.append({"mutation": name, "anchor_count": text.count(old),
                         "status": "ANCHOR_MISMATCH"})
            continue
        target.write_text(text.replace(old, new, 1), encoding="utf-8", newline="")
        single_exit, single_out, single_failed = run(test_id)
        (AUDIT / f"{name}.single-test.log").write_text(single_out, encoding="utf-8")
        full_exit, full_out, full_failed = run(TESTFILE)
        (AUDIT / f"{name}.focused.log").write_text(full_out, encoding="utf-8")
        shutil.copy2(SOURCE / DOMAIN, target)
        rows.append({
            "mutation": name,
            "target_test": test_id.split("::")[-1],
            "single_test_exit": single_exit,
            "single_test_failed": single_failed,
            "killed_by_target_test": single_exit != 0 and any(
                t.endswith(test_id.split("::")[-1]) for t in single_failed
            ),
            "focused_exit": full_exit,
            "focused_failed_count": len(full_failed),
            "restored": sha(target) == pristine,
        })

    final_exit, final_out, _ = run(TESTFILE)
    (AUDIT / "final-focused.log").write_text(final_out, encoding="utf-8")
    summary = {
        "pristine_sha256": pristine,
        "restored_all": all(r.get("restored") for r in rows),
        "final_focused_exit": final_exit,
        "results": rows,
    }
    (AUDIT / "mutation-results.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("pristine_sha256=" + pristine)
    for row in rows:
        print(json.dumps(row))
    print("final_focused_exit=%d" % final_exit)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
