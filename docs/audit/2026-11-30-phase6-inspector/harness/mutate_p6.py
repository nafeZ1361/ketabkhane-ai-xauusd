"""Phase 6 adversarial mutation probes (disposable copy, read-only snapshot untouched).

Each mutation disables exactly one guard, runs tests/unit/test_backtest.py, records
which tests die, restores the pristine bytes and re-verifies the hash.

ASCII only.
"""

from __future__ import annotations

import hashlib
import pathlib
import re
import shutil
import subprocess
import sys

SOURCE = pathlib.Path(sys.argv[1])
WORK = pathlib.Path(r"C:\GuardianP6\mut")
PYTHON = pathlib.Path(
    r"C:\Users\icFixer.ir\Desktop\پروژه ایجنت\ایجنت\xauusd-guardian\.venv\Scripts\python.exe"
)
AUDIT = pathlib.Path(sys.argv[2])

DOMAIN = pathlib.Path("src/guardian/domain/backtest.py")
SERVICE = pathlib.Path("src/guardian/application/backtest_service.py")

MUTATIONS = [
    (
        "M1_reversed_or_duplicate_timestamp",
        DOMAIN,
        "        if previous is not None and stamp <= previous:",
        "        if False:  # mutation M1",
    ),
    (
        "M2_forming_bar_cutoff",
        DOMAIN,
        '        if stamp + timedelta(minutes=bar.timeframe.minutes) > _aware_utc("as_of_utc", spec.as_of_utc):',
        "        if False:  # mutation M2",
    ),
    (
        "M3_ohlc_validation",
        DOMAIN,
        "        if check_bar(bar) is not None:",
        "        if False:  # mutation M3",
    ),
    (
        "M4_stop_first_collision",
        DOMAIN,
        '    if stop_hit:\n        return position.stop_price, "STOP_LOSS"',
        '    if False:  # mutation M4\n        return position.stop_price, "STOP_LOSS"',
    ),
    (
        "M5_gap_stop_fills_at_open",
        DOMAIN,
        '        if opening <= position.stop_price:\n            return opening, "STOP_GAP"',
        '        if False:  # mutation M5\n            return opening, "STOP_GAP"',
    ),
    (
        "M6_source_revision_validation",
        DOMAIN,
        'if not isinstance(self.source_revision, str) or not re.fullmatch(r"(?:[0-9a-f]{40}|[0-9a-f]{64})", self.source_revision):',
        "if False:  # mutation M6",
    ),
    (
        "M7_quarantine_filter",
        SERVICE,
        '                "AND run_id NOT IN (SELECT run_id FROM feed_runs WHERE status = \'QUARANTINED\') "',
        '                ""  # mutation M7',
    ),
    (
        "M9_opposite_signal_exit",
        DOMAIN,
        "            if hit is None and previous_signal is not None and previous_signal.direction not in (Direction.FLAT, position.direction):",
        "            if False:  # mutation M9",
    ),
    (
        "M8_rowid_ordering",
        SERVICE,
        '                "ORDER BY rowid",',
        '                "",',
    ),
    (
        "M10_lookahead_signal_index",
        DOMAIN,
        "        previous_signal = signal_by_time.get(series[index - 1].time_utc) if index > 0 else None",
        "        previous_signal = signal_by_time.get(series[index].time_utc)  # mutation M10",
    ),
]


def sha(path: pathlib.Path) -> str:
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
    for cache in WORK.rglob("__pycache__"):
        shutil.rmtree(cache, ignore_errors=True)


def run_tests() -> tuple[int, str, list[str]]:
    import os

    env = dict(os.environ)
    env["PYTHONPATH"] = str(WORK / "src")
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    proc = subprocess.run(
        [
            str(PYTHON), "-m", "pytest", "-o", "addopts=", "-q",
            "-p", "no:cacheprovider", "--tb=no", "-rf",
            "tests/unit/test_backtest.py",
        ],
        cwd=str(WORK), env=env, capture_output=True, text=True,
    )
    out = proc.stdout + proc.stderr
    failed = sorted(set(re.findall(r"^FAILED\s+(\S+)", out, re.MULTILINE)))
    return proc.returncode, out, failed


def summary(out: str) -> str:
    lines = [ln.strip() for ln in out.splitlines() if ln.strip()]
    for line in reversed(lines):
        if re.search(r"\b(passed|failed|error)\b", line):
            return line
    return lines[-1] if lines else "<no output>"


def main() -> int:
    stage()
    AUDIT.mkdir(parents=True, exist_ok=True)
    pristine = {}
    for rel in (DOMAIN, SERVICE):
        target = WORK / rel
        pristine[rel] = sha(target)

    baseline_exit, baseline_out, _ = run_tests()
    rows = [{
        "mutation": "BASELINE", "exit": baseline_exit,
        "summary": summary(baseline_out), "killed": [], "count": 0, "restored": True,
    }]

    for name, rel, old, new in MUTATIONS:
        target = WORK / rel
        text = target.read_text(encoding="utf-8")
        if text.count(old) != 1:
            rows.append({
                "mutation": name, "exit": None,
                "summary": f"ANCHOR_MISMATCH count={text.count(old)}",
                "killed": [], "count": 0, "restored": sha(target) == pristine[rel],
            })
            continue
        target.write_text(text.replace(old, new, 1), encoding="utf-8", newline="")
        code, out, failed = run_tests()
        (AUDIT / f"{name}.pytest.log").write_text(out, encoding="utf-8")
        shutil.copy2(SOURCE / rel, target)
        rows.append({
            "mutation": name, "exit": code, "summary": summary(out),
            "killed": failed, "count": len(failed),
            "restored": sha(target) == pristine[rel],
        })

    code, out, _ = run_tests()
    rows.append({
        "mutation": "FINAL_RESTORED", "exit": code, "summary": summary(out),
        "killed": [], "count": 0,
        "restored": all(sha(WORK / rel) == pristine[rel] for rel in pristine),
    })

    print("baseline_sha_domain=" + pristine[DOMAIN])
    print("baseline_sha_service=" + pristine[SERVICE])
    for row in rows:
        print("%-36s exit=%-4s killed=%-2d restored=%s | %s"
              % (row["mutation"], row["exit"], row["count"], row["restored"], row["summary"]))
        for test_id in row["killed"]:
            print("    KILLED " + test_id)
    import json
    (AUDIT / "mutation-results.json").write_text(json.dumps(rows, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
