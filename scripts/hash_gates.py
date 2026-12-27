"""Read or deliberately update the SHA-256 pin for canonical config/gates.yaml."""

from __future__ import annotations

import argparse
import hashlib
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _decision_exists(root: Path, decision: str | None) -> bool:
    if not decision or not re.fullmatch(r"DEC-[A-Za-z0-9-]+", decision):
        return False
    log = root / "docs" / "DECISION_LOG.md"
    if not log.is_file():
        return False
    text = log.read_text(encoding="utf-8")
    return re.search(
        rf"(?m)^##[ \t]+{re.escape(decision)}(?:[ \t]|—|$)", text
    ) is not None


def main(argv=None, root=ROOT) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="explicitly update the pin")
    parser.add_argument("--dec", help="exact DEC heading required for --write")
    args = parser.parse_args(argv)
    root = Path(root)
    config = root / "config" / "gates.yaml"
    sidecar = root / "validation" / "gates.sha256"
    if not config.is_file():
        print("HASH_PIN_ERROR: canonical config/gates.yaml is missing")
        return 2
    digest = hashlib.sha256(config.read_bytes()).hexdigest()
    print("config_hash", digest)

    if not args.write:
        if not sidecar.is_file():
            print("HASH_PIN_MISSING: validation/gates.sha256")
            return 1
        recorded = sidecar.read_text(encoding="utf-8").strip()
        if recorded != digest:
            print("HASH_PIN_MISMATCH: recorded pin does not match config/gates.yaml")
            return 1
        print("HASH_PIN_PASS")
        return 0

    if not _decision_exists(root, args.dec):
        print("REFUSING_TO_WRITE: --write requires an exact existing DEC heading via --dec")
        return 2
    sidecar.parent.mkdir(parents=True, exist_ok=True)
    sidecar.write_text(digest + "\n", encoding="utf-8")
    print("HASH_PIN_WRITTEN", sidecar)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
