"""Compute (and optionally verify) the SHA-256 of config/gates.yaml (config_hash).

Usage:
  python scripts/hash_gates.py           # write validation/gates.sha256
  python scripts/hash_gates.py --check   # verify only; exit 1 on mismatch (CI-safe: never writes)
"""

from __future__ import annotations

import argparse
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify the pin without writing")
    args = parser.parse_args(argv)
    config = ROOT / "config" / "gates.yaml"
    digest = hashlib.sha256(config.read_bytes()).hexdigest()
    pin = ROOT / "validation" / "gates.sha256"
    if args.check:
        recorded = pin.read_text(encoding="utf-8").strip() if pin.is_file() else ""
        if recorded != digest:
            print(f"GATES_PIN_MISMATCH recorded={recorded or '<missing>'} actual={digest}")
            return 1
        print("config_hash", digest, "(matches pin)")
        return 0
    pin.write_text(digest + "\n", encoding="utf-8")
    print("config_hash", digest)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
