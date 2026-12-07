from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOC_DIR = ROOT / "ایجنت" / "xauusd-guardian" / "هدف پروزه"
CHARTER = DOC_DIR / "README.md"
PROMPT = DOC_DIR / "پرامت-اجرای-ایجنت.md"
AUDIT = DOC_DIR / "بازرسی-مستند.md"

REQUIRED_FILES = (CHARTER, PROMPT, AUDIT)
REQUIRED_CHARTER_HEADINGS = tuple(f"## {n}." for n in range(1, 20))
REQUIRED_PROMPT_HEADINGS = tuple(f"### {n}." for n in range(1, 14))
REQUIRED_POLICY_TERMS = (
    "LIVE",
    "CONTEST",
    "DEMO",
    "A-04",
    "Inspector",
    "Owner authorization",
    "exact SHA",
    "fail-closed",
    "force-push",
    "UNKNOWN",
    "NOT VERIFIED",
)

def fail(message: str) -> None:
    print(f"FAIL: {message}")
    raise SystemExit(1)

def read_utf8(path: Path) -> str:
    if not path.is_file():
        fail(f"required file missing: {path.relative_to(ROOT)}")
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        fail(f"invalid UTF-8 in {path.relative_to(ROOT)}: {exc}")

def check_headings(text: str, required: tuple[str, ...], label: str) -> None:
    for heading in required:
        if heading not in text:
            fail(f"{label}: required heading missing: {heading}")

def check_local_links(path: Path, text: str) -> None:
    for target in re.findall(r"\]\(([^)]+)\)", text):
        target = target.strip()
        if not target or target.startswith(("https://", "http://", "mailto:", "#")):
            continue
        target = target.split("#", 1)[0].split("?", 1)[0]
        if not target:
            continue
        resolved = (path.parent / target).resolve()
        if not resolved.exists():
            fail(f"broken local link in {path.relative_to(ROOT)}: {target}")

def main() -> None:
    texts = {path: read_utf8(path) for path in REQUIRED_FILES}
    charter = texts[CHARTER]
    prompt = texts[PROMPT]
    check_headings(charter, REQUIRED_CHARTER_HEADINGS, "charter")
    check_headings(prompt, REQUIRED_PROMPT_HEADINGS, "agent prompt")
    for term in REQUIRED_POLICY_TERMS:
        if term not in prompt:
            fail(f"agent prompt: required safety/operation term missing: {term}")
    for path, text in texts.items():
        check_local_links(path, text)
    if "پرامت-اجرای-ایجنت.md" not in charter or "بازرسی-مستند.md" not in charter:
        fail("charter must link to the execution prompt and audit report")
    print("PASS: required documents exist and are UTF-8")
    print("PASS: charter sections 1-19 and prompt sections 1-13 exist")
    print("PASS: required safety/authority terms are present")
    print("PASS: all relative Markdown links resolve inside the repository")
    print("NOTE: this is a structural documentation check, not an independent Inspector verdict")

if __name__ == "__main__":
    main()
