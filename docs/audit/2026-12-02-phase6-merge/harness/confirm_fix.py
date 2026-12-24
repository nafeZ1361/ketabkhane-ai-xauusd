"""Confirm the diagnosis: closing the unterminated double quote makes bash parse."""

from __future__ import annotations

import pathlib
import subprocess

SRC = pathlib.Path(r"C:\GuardianP6\block.sh")
BASH = r"C:\Program Files\Git\bin\bash.exe"
lines = SRC.read_text(encoding="utf-8").splitlines()

bad = lines[5]
print("line6_repr:", repr(bad))

fixed = lines.copy()
fixed[5] = bad[:-1] + ')"'  # close the substitution, then the outer quote
p = pathlib.Path(r"C:\GuardianP6\var-fixed.sh")
p.write_text("\n".join(fixed) + "\n", encoding="utf-8", newline="\n")
r = subprocess.run([BASH, "-n", str(p)], capture_output=True, text=True)
print("fixed_exit:", r.returncode)
print("fixed_stderr:", (r.stderr or "").strip()[:400])
print("fixed_line6_repr:", repr(fixed[5]))
