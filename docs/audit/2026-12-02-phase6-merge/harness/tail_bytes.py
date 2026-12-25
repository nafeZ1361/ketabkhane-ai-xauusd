"""Print the exact trailing bytes of the curl continuation lines."""

from __future__ import annotations

import subprocess

SHA = "76eb8c0307671cd35aa5e74c49f644cb742f99c8"
PATH = ".github/workflows/guardian-phase6-trusted-inspector.yml"

raw = subprocess.run(
    ["git", "-C", r"C:\Users\icFixer.ir\Desktop\پروژه ایجنت", "show", f"{SHA}:{PATH}"],
    capture_output=True,
    check=True,
).stdout
lines = raw.split(b"\n")
start = next(i for i, line in enumerate(lines) if b"set -euo pipefail" in line)

for n in (start + 2, start + 3):
    line = lines[n]
    tail = line[-6:]
    print(f"line {n + 1}: tail_hex={tail.hex(' ')}  trailing_backslashes={len(line) - len(line.rstrip(chr(92).encode()))}")
