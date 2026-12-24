"""Inspect the bash block bytes: heredoc marker, terminator, quoting on line 6."""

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
print("first_line_index", start)
# YAML strips the block indentation; recover script lines as they will appear
script = []
for line in lines[start:start + 120]:
    if line.strip() == b"" and script and b"PY" in script[-1]:
        script.append(line)
        break
    script.append(line[10:] if line.startswith(b" " * 10) else line)

for n in range(0, 10):
    print(n + 1, repr(script[n])[:120])

print("---- terminator search ----")
for n, line in enumerate(script, start=1):
    if line.rstrip(b"\r") == b"PY":
        print("exact_PY_line", n)
    if line.strip().startswith(b"PY") and n > 10:
        print("starts_with_PY_line", n, repr(line)[:60])
