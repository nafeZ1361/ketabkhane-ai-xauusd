"""Run transparent XAUUSD commission scenarios from broker-day volumes.

Input CSV columns: broker_day,two_sided_volume_lots
The volume must already include both opening and closing deal volumes and be
grouped by the broker's 23:59-to-23:59 day. This tool does not infer either.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from guardian.domain.commission_scenarios import (  # noqa: E402
    CommissionRule,
    published_standard_provisional_rule,
    scenario_report,
)


def load_daily_volumes(path: Path) -> dict[str, Decimal]:
    result: dict[str, Decimal] = {}
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None or not {"broker_day", "two_sided_volume_lots"}.issubset(reader.fieldnames):
            raise ValueError("CSV requires broker_day,two_sided_volume_lots columns")
        for row in reader:
            day = (row.get("broker_day") or "").strip()
            if not day:
                raise ValueError("broker_day cannot be empty")
            if day in result:
                raise ValueError(f"duplicate broker_day: {day}")
            value = Decimal((row.get("two_sided_volume_lots") or "").strip())
            if not value.is_finite() or value < 0:
                raise ValueError(f"invalid two-sided volume for {day}")
            result[day] = value
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Compare explicit XAUUSD commission assumptions")
    parser.add_argument("--input", required=True, help="CSV with broker_day,two_sided_volume_lots")
    parser.add_argument("--out", required=True, help="JSON report path")
    args = parser.parse_args(argv)
    try:
        volumes = load_daily_volumes(Path(args.input))
        rules = [
            CommissionRule("zero_commission_sensitivity", Decimal("0"), Decimal("0"),
                           evidence_state="SENSITIVITY_ONLY", effective_from="unknown"),
            published_standard_provisional_rule(),
            CommissionRule("flat_5_usd_per_lot_per_side_no_threshold", Decimal("0"), Decimal("5"),
                           evidence_state="SENSITIVITY_ONLY", effective_from="unknown"),
        ]
        report = scenario_report(volumes, rules)
        report["input"] = {
            "path": str(Path(args.input)),
            "broker_day_definition": "caller-supplied; must follow broker 23:59-to-23:59 window",
            "volume_definition": "opening plus closing lots",
        }
        output = Path(args.out)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(json.dumps({"status": "OK", "days": len(volumes), "out": str(output)}))
        return 0
    except (OSError, ValueError, ArithmeticError) as exc:
        print(json.dumps({"status": "FAILED", "error": str(exc)}))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
