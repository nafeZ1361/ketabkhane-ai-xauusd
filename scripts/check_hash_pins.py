"""Verify pinned research hashes against their canonical files (ERR-0011/0012/0013 control).

Driven by validation/PIN_MANIFEST.json. For every entry:
  * the canonical file must exist and must not contain CR bytes (LF is the committed form);
  * VERIFIED entries: the pin file must hold sha256(canonical bytes);
  * BLOCKED entries: the canonical bytes and the pin must still equal the digests observed when
    the entry was registered. A BLOCKED entry is a recorded known state, not an approval; any
    change fails until the owner records a decision and the entry is promoted to VERIFIED;
  * every error id listed by a BLOCKED entry must still be OPEN in docs/errors.jsonl;
  * every expected file must exist (detects silent deletion).

Usage: python scripts/check_hash_pins.py [--root DIR]     exit 1 on any problem.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = Path("validation/PIN_MANIFEST.json")
HEX64 = re.compile(r"[0-9a-f]{64}")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def crlf_of(data: bytes) -> bytes:
    return data.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")


def ledger_status(root: Path) -> tuple[dict[str, str], str | None]:
    path = root / "docs" / "errors.jsonl"
    if not path.exists():
        return {}, None
    try:
        rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
        return {r["id"]: r["status"] for r in rows}, None
    except (OSError, json.JSONDecodeError, KeyError, TypeError) as exc:
        return {}, f"cannot parse docs/errors.jsonl: {exc}"


def check(root: Path = ROOT) -> tuple[list[str], list[str]]:
    problems: list[str] = []
    notes: list[str] = []
    manifest_path = root / MANIFEST
    if not manifest_path.exists():
        return [f"manifest missing: {MANIFEST.as_posix()}"], notes
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [f"cannot parse {MANIFEST.as_posix()}: {exc}"], notes
    statuses, ledger_error = ledger_status(root)
    if ledger_error:
        problems.append(ledger_error)

    for path in manifest.get("expected_files", []):
        if not (root / path).exists():
            problems.append(f"expected file missing: {path}")

    for e in manifest["entries"]:
        eid = e["id"]
        canon = root / e["canonical"]
        if not canon.exists():
            problems.append(f"{eid}: canonical file missing: {e['canonical']}")
            continue
        data = canon.read_bytes()
        observed = sha256_bytes(data)
        if b"\r" in data:
            problems.append(f"{eid}: canonical file contains CR bytes (committed form must be LF)")
        pin_value = None
        if e.get("pin_file"):
            pin_path = root / e["pin_file"]
            if not pin_path.exists():
                problems.append(f"{eid}: pin file missing: {e['pin_file']}")
            else:
                tokens = pin_path.read_text(encoding="utf-8").split()
                pin_value = tokens[0] if tokens else ""
                if not HEX64.fullmatch(pin_value or ""):
                    problems.append(f"{eid}: pin file does not hold a SHA-256 digest")
        status = e.get("status", "")
        if status == "VERIFIED":
            if not e.get("pin_file"):
                problems.append(f"{eid}: VERIFIED entry without pin_file")
            elif pin_value != observed:
                hint = " (pin equals CRLF rendering of canonical)" if pin_value == sha256_bytes(crlf_of(data)) else ""
                problems.append(f"{eid}: pin {pin_value[:16]} != sha256(canonical) {observed[:16]}{hint}")
        elif status.startswith("BLOCKED"):
            if not e.get("errors"):
                problems.append(f"{eid}: BLOCKED entry must reference its error ids")
            for err in e.get("errors", []):
                if statuses.get(err) != "OPEN":
                    problems.append(f"{eid}: {err} is not OPEN in docs/errors.jsonl (status={statuses.get(err)})")
            if observed != e.get("observed_canonical_sha256"):
                problems.append(f"{eid}: canonical changed since registration "
                                f"(now {observed[:16]}, registered {e.get('observed_canonical_sha256', '')[:16]})")
            if e.get("pin_file") and pin_value != e.get("observed_pin"):
                problems.append(f"{eid}: pin changed since registration "
                                f"(now {str(pin_value)[:16]}, registered {str(e.get('observed_pin'))[:16]})")
            if not e.get("pin_file"):
                match_state = "n/a(no-pin)"
            elif pin_value is None:
                match_state = "MISSING"
            else:
                match_state = "yes" if pin_value == observed else "NO"
            notes.append(f"{eid}: {status} canonical={observed[:16]} pin={str(pin_value)[:16] if pin_value else '-'} "
                         f"matches={match_state}")
        else:
            problems.append(f"{eid}: unknown status {status!r}")
    return problems, notes


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args(argv)
    problems, notes = check(args.root)
    for n in notes:
        print("NOTE", n)
    if problems:
        print("HASH PINS: FAIL")
        for p in problems:
            print(" -", p)
        return 1
    mismatched = sum(1 for n in notes if "matches=NO" in n or "matches=MISSING" in n)
    print(f"HASH PINS: PASS against registered known state "
          f"({len(notes)} entries BLOCKED, {mismatched} pin(s) do NOT match their canonical file; 0 VERIFIED)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
