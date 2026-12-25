"""Extract the bash block to a .sh file (LF) for a local syntax check."""

from __future__ import annotations

import pathlib
import subprocess

SHA = "76eb8c0307671cd35aa5e74c49f644cb742f99c8"
PATH = ".github/workflows/guardian-phase6-trusted-inspector.yml"
OUT = pathlib.Path(r"C:\GuardianP6\block.sh")

raw = subprocess.run(
    ["git", "-C", r"C:\Users\icFixer.ir\Desktop\پروژه ایجنت", "show", f"{SHA}:{PATH}"],
    capture_output=True,
    check=True,
).stdout
lines = raw.split(b"\n")
start = next(i for i, line in enumerate(lines) if b"set -euo pipefail" in line)

body = []
for line in lines[start:]:
    if line.startswith(b" " * 10):
        body.append(line[10:])
    elif line.strip() == b"":
        body.append(b"")
        continue
    else:
        break

# stop at the heredoc terminator
end = next(i for i, line in enumerate(body) if line == b"PY")
text = b"\n".join(body[: end + 1]) + b"\n"
OUT.write_bytes(text)
print("written", OUT, len(text), "bytes;", end + 1, "lines")
