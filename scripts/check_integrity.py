"""Read-only CI gate for canonical hash pins and the experiment ledger."""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

from validation.ledger import LedgerIntegrityError, verify  # noqa: E402


def _check_pin(root: Path, data_relative: str, pin_relative: str) -> bool:
    data = root / data_relative
    pin = root / pin_relative
    if not data.is_file() or not pin.is_file():
        print(f"INTEGRITY_MISSING: {data_relative} or {pin_relative}")
        return False
    actual = hashlib.sha256(data.read_bytes()).hexdigest()
    recorded = pin.read_text(encoding="utf-8").strip()
    if actual != recorded:
        print(f"INTEGRITY_MISMATCH: {pin_relative} recorded={recorded} actual={actual}")
        return False
    print(f"INTEGRITY_PASS: {pin_relative}")
    return True


def main(root=ROOT) -> int:
    root = Path(root)
    ok = True
    for data, pin in (
        ("config/gates.yaml", "validation/gates.sha256"),
        ("validation/prereg/gap_sensitivity.md", "validation/prereg/gap_sensitivity.sha256"),
    ):
        ok = _check_pin(root, data, pin) and ok
    try:
        result = verify(root / "docs" / "evidence" / "a4_ledger.jsonl")
        print(f"LEDGER_PASS: {result['records']} records")
    except (LedgerIntegrityError, OSError, UnicodeError) as exc:
        print(f"LEDGER_FAIL: {exc}")
        ok = False
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
