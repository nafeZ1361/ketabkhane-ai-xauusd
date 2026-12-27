"""Regression-probe the inline CI evidence parser without installing pytest.

Run from the repository root. The workflow remains the source of the parser;
this probe checks pass, skip, failure, and empty-log behavior.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
import textwrap
from pathlib import Path

ROOT = Path.cwd()
WORKFLOW = ROOT / ".github/workflows/ci.yml"


def main() -> int:
    text = WORKFLOW.read_text(encoding="utf-8")
    match = re.search(r"python - <<'EOF'\n(.*?)\n          EOF", text, re.S)
    if not match:
        raise SystemExit("CI evidence Python block not found")
    code = textwrap.dedent(match.group(1))
    cases = [
        ("155 passed in 7.42s\n", "PASS", 155, 0),
        ("154 passed, 1 skipped in 7.42s\n", "FAIL", 154, 1),
        ("154 passed, 1 failed in 7.42s\n", "FAIL", 154, 0),
        ("", "FAIL", 0, 0),
    ]
    for index, (output, expected_status, expected_passed, expected_skipped) in enumerate(cases):
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "test_output.log").write_text(output, encoding="utf-8")
            env = dict(os.environ, GITHUB_SHA="test-sha", GITHUB_RUN_ID=str(index))
            completed = subprocess.run(
                [sys.executable, "-c", code], cwd=tmp, env=env,
                check=True, capture_output=True, text=True,
            )
            evidence = json.loads(Path(tmp, "ci_evidence.json").read_text(encoding="utf-8"))
            assert evidence["status"] == expected_status, evidence
            assert evidence["passed"] == expected_passed, evidence
            assert evidence["skipped"] == expected_skipped, evidence
            print(f"case {index + 1}: status={evidence['status']} passed={evidence['passed']} skipped={evidence['skipped']}")
    print("CI evidence regression: PASS (4 cases)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
