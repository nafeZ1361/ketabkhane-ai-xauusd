"""Compute the SHA-256 of the authoritative gates file (config/gates.yaml).

Default: print the digest only. Nothing is written.

Writing the pin requires an explicit owner decision reference that already exists in
docs/DECISION_LOG.md (AGENTS.md rule 9: a pin is never rewritten silently):

    python scripts/hash_gates.py --write --decision DEC-2026-0XX

History: until 1dad958 this script hashed validation/gates.yaml while its docstring said
config/gates.yaml (ERR-0013). validation/gates.yaml is now a DEPRECATED stub that points at
config/gates.yaml, so the canonical file is config/gates.yaml.
"""

from __future__ import annotations

import argparse
import hashlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CANONICAL = ROOT / "config" / "gates.yaml"
PIN = ROOT / "validation" / "gates.sha256"
DECISION_LOG = ROOT / "docs" / "DECISION_LOG.md"


def digest(path: Path = CANONICAL) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def decision_exists(ref: str, log: Path = DECISION_LOG) -> bool:
    if not re.fullmatch(r"DEC-\d{4}-\d{3}", ref or ""):
        return False
    text = log.read_text(encoding="utf-8")
    return re.search(rf"(?m)^##\s+{re.escape(ref)}\b", text) is not None


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--write", action="store_true", help="write the pin (requires --decision)")
    parser.add_argument("--decision", metavar="DEC-YYYY-NNN", help="existing decision that authorises the pin")
    args = parser.parse_args(argv)
    value = digest()
    print("config_hash", value, "canonical", CANONICAL.relative_to(ROOT).as_posix())
    if not args.write:
        if PIN.exists():
            tokens = PIN.read_text(encoding="utf-8").split()
            pinned = tokens[0] if tokens else ""
            if pinned != value:
                print(f"WARNING pin file holds {pinned[:16]}... != canonical {value[:16]}... "
                      "(BLOCKED known state ERR-0011; see validation/PIN_MANIFEST.json)")
        return 0
    if not decision_exists(args.decision):
        print("REFUSED: --write needs --decision DEC-YYYY-NNN that exists in docs/DECISION_LOG.md")
        return 1
    PIN.write_text(value + "\n", encoding="utf-8")
    print(f"pin written to {PIN.relative_to(ROOT).as_posix()} under {args.decision}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
