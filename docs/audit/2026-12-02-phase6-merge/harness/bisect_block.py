"""Bisect which preceding line breaks the heredoc parse."""

from __future__ import annotations

import pathlib
import subprocess

SRC = pathlib.Path(r"C:\GuardianP6\block.sh")
lines = SRC.read_text(encoding="utf-8").splitlines()
BASH = r"C:\Program Files\Git\bin\bash.exe"


def check(name: str, body: list[str]) -> None:
    p = pathlib.Path(rf"C:\GuardianP6\var-{name}.sh")
    p.write_text("\n".join(body) + "\n", encoding="utf-8", newline="\n")
    r = subprocess.run([BASH, "-n", str(p)], capture_output=True, text=True)
    first = (r.stderr or "").strip().splitlines()
    print(f"{name}: exit={r.returncode} {first[0] if first else 'OK'}")


heredoc_start = next(i for i, line in enumerate(lines) if line.startswith("python - "))
snippet = lines[heredoc_start:]

check("heredoc-only", snippet)
check("with-set", lines[:2] + snippet)
check("with-curl", lines[:5] + snippet)
check("full", lines)
