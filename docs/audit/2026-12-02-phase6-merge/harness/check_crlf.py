"""Check line endings around the bash heredoc in the merged workflow."""

from __future__ import annotations

import subprocess

SHA = "76eb8c0307671cd35aa5e74c49f644cb742f99c8"
PATH = ".github/workflows/guardian-phase6-trusted-inspector.yml"

raw = subprocess.run(
    ["git", "-C", r"C:\Users\icFixer.ir\Desktop\پروژه ایجنت", "show", f"{SHA}:{PATH}"],
    capture_output=True,
    check=True,
).stdout

print("bytes", len(raw))
print("crlf_pairs", raw.count(b"\r\n"))
print("lf_total", raw.count(b"\n"))
print("bare_cr", raw.count(b"\r") - raw.count(b"\r\n"))

marker = b"python - <<'PY'"
idx = raw.find(marker)
print("heredoc_marker_at", idx)
if idx >= 0:
    tail = raw[idx:]
    print("terminator_with_cr", tail.find(b"PY\r\n"))
    print("terminator_lf", tail.find(b"PY\n"))
    line_no = raw[:idx].count(b"\n") + 1
    print("heredoc_start_line", line_no)
    # line 92 of the generated script maps to this block offset
    if line_no:
        guess = raw.split(b"\n")
        for n in range(line_no + 2, min(line_no + 6, len(guess))):
            print(n, guess[n - 1][:80])
