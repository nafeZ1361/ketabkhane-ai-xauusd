"""Run the test suite and measure line coverage of the whole package (stdlib only).

Scope (the *whole* code base, not just the top-level modules):
  - ``src/xauusd_research/**/*.py`` (core, ui, indicators, ml_engine)
  - ``validation/*.py`` (statistical validation layer)

Both the main thread and any worker thread (the UI server runs backtests in
threads) are traced via ``threading.settrace``.

Exit code 0 only when the suite is green and total coverage >= THRESHOLD.
"""

from __future__ import annotations

import dis
import os
import sys
import threading
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
for entry in (str(ROOT), str(SRC)):
    if entry not in sys.path:
        sys.path.insert(0, entry)

THRESHOLD = 0.80
HITS: dict[str, set[int]] = {}


def _key(filename: str) -> str:
    return os.path.normcase(os.path.abspath(filename))


def _tracer(frame, event, arg):
    if event == "line":
        HITS.setdefault(_key(frame.f_code.co_filename), set()).add(frame.f_lineno)
    return _tracer


def executable_lines(path: Path) -> set[int]:
    code = compile(path.read_text(encoding="utf-8"), str(path), "exec")
    lines: set[int] = set()
    stack = [code]
    while stack:
        current = stack.pop()
        for _, lineno in dis.findlinestarts(current):
            lines.add(lineno)
        for const in current.co_consts:
            if hasattr(const, "co_code"):
                stack.append(const)
    lines.discard(0)
    return lines


def scope_files() -> list[Path]:
    """Every production module measured by the gate (deterministic order)."""
    files = sorted((SRC / "xauusd_research").rglob("*.py"))
    files += sorted((ROOT / "validation").glob("*.py"))
    return [path for path in files if "__pycache__" not in path.parts]


def main() -> int:
    sys.settrace(_tracer)
    threading.settrace(_tracer)
    try:
        suite = unittest.TestLoader().discover(str(ROOT / "tests"), top_level_dir=str(ROOT))
        result = unittest.TextTestRunner(verbosity=1).run(suite)
    finally:
        sys.settrace(None)
        threading.settrace(None)

    rows = []
    total_hit = total_lines = 0
    for path in scope_files():
        rel = path.relative_to(ROOT).as_posix()
        lines = executable_lines(path)
        hit = HITS.get(_key(str(path)), set())
        covered = len(lines & hit)
        missing = sorted(lines - hit)
        total_hit += covered
        total_lines += len(lines)
        rows.append((rel, covered, len(lines), missing))

    total = total_hit / total_lines if total_lines else 1.0
    report = ["# Coverage report (line coverage, stdlib tracer)", "",
              "Scope: `src/xauusd_research/**/*.py` and `validation/*.py` (main + worker threads).", "",
              "| module | covered | statements | missing lines |", "|---|---|---|---|"]
    for name, covered, lines, missing in rows:
        preview = ", ".join(str(n) for n in missing[:12])
        report.append(f"| {name} | {covered} | {lines} | {preview} |")
    report.append(f"| **total** | **{total_hit}** | **{total_lines}** | |")
    report += ["",
               f"- total coverage: {total:.2%}",
               f"- threshold: {THRESHOLD:.0%}",
               f"- tests: {result.testsRun}, failures: {len(result.failures)}, errors: {len(result.errors)}"]
    text = "\n".join(report)
    print(text)
    out = ROOT / "docs" / "evidence" / "coverage.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text + "\n", encoding="utf-8")
    ok = not result.failures and not result.errors and total >= THRESHOLD
    print("QUALITY_GATE:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
