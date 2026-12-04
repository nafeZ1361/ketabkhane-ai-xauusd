"""Run transparent XAUUSD commission scenarios from UTC deal records.

Preferred input CSV columns: time_utc_epoch,volume_lots (one row per opening or
closing deal). The tool derives the broker's 23:59-to-23:59 day using the
provisional EU-DST clock model. Alternatively --input-kind daily accepts
broker_day,two_sided_volume_lots already grouped by the caller.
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
    aggregate_deal_volumes_by_broker_day,
    published_standard_provisional_rule,
    scenario_report,
)


def load_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def load_daily_volumes(path: Path) -> dict[str, Decimal]:
    rows = load_csv(path)
    if not rows or not {"broker_day", "two_sided_volume_lots"}.issubset(rows[0]):
        raise ValueError("daily CSV requires broker_day,two_sided_volume_lots columns")
    result: dict[str, Decimal] = {}
    for row in rows:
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


def load_deal_volumes(path: Path) -> dict[str, Decimal]:
    rows = load_csv(path)
    if not rows or not {"time_utc_epoch", "volume_lots"}.issubset(rows[0]):
        raise ValueError("deal CSV requires time_utc_epoch,volume_lots columns")
    return aggregate_deal_volumes_by_broker_day(rows)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Compare explicit XAUUSD commission assumptions")
    parser.add_argument("--input", required=True, help="CSV of UTC deals or pre-grouped daily volume")
    parser.add_argument("--input-kind", choices=("deals", "daily"), default="deals")
    parser.add_argument("--out", required=True, help="JSON report path")
    args = parser.parse_args(argv)
    try:
        source = Path(args.input)
        volumes = load_deal_volumes(source) if args.input_kind == "deals" else load_daily_volumes(source)
        rules = [
            CommissionRule("zero_commission_sensitivity", Decimal("0"), Decimal("0"),
                           evidence_state="SENSITIVITY_ONLY", effective_from="unknown"),
            published_standard_provisional_rule(),
            CommissionRule("flat_5_usd_per_lot_per_side_no_threshold", Decimal("0"), Decimal("5"),
                           evidence_state="SENSITIVITY_ONLY", effective_from="unknown"),
        ]
        report = scenario_report(volumes, rules)
        report["input"] = {
            "path": str(source),
            "input_kind": args.input_kind,
            "broker_day_definition": "23:59-to-23:59 server time; derived from UTC using provisional EU-DST model" if args.input_kind == "deals" else "caller-supplied",
            "volume_definition": "sum of opening plus closing deal lots",
        }
        output = Path(args.out)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(json.dumps({"status": "OK", "days": len(volumes), "out": str(output)}))
        return 0
    except (OSError, ValueError, ArithmeticError, OverflowError) as exc:
        print(json.dumps({"status": "FAILED", "error": str(exc)}))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
