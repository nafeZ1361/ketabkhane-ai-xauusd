"""Export explicit lot-sized deal legs from an offline backtest report.

The backtest itself uses one abstract unit and does not infer lots. A separate
CSV must explicitly map each zero-based trade_index to volume_lots. This tool
creates one opening and one closing deal per backtest trade; it does not fetch
account history, estimate lot sizes, or calculate broker fees.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path


def _load_trade_lots(path: Path) -> dict[int, Decimal]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames or not {"trade_index", "volume_lots"}.issubset(reader.fieldnames):
            raise ValueError("lot map requires trade_index,volume_lots columns")
        rows = list(reader)
    result: dict[int, Decimal] = {}
    for row in rows:
        raw_index = (row.get("trade_index") or "").strip()
        raw_volume = (row.get("volume_lots") or "").strip()
        try:
            index = int(raw_index)
            volume = Decimal(raw_volume)
        except (TypeError, ValueError, InvalidOperation) as exc:
            raise ValueError("invalid trade_index or volume_lots") from exc
        if index < 0 or str(index) != raw_index:
            raise ValueError("trade_index must be a non-negative integer")
        if index in result:
            raise ValueError(f"duplicate trade_index: {index}")
        if not volume.is_finite() or volume <= 0:
            raise ValueError(f"volume_lots for trade {index} must be positive and finite")
        result[index] = volume
    return result


def _utc_epoch(value: object, field: str, index: int) -> int:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"trade {index} missing {field}")
    try:
        moment = datetime.fromisoformat(value)
    except ValueError as exc:
        raise ValueError(f"trade {index} has invalid {field}") from exc
    if moment.tzinfo is None or moment.utcoffset() is None:
        raise ValueError(f"trade {index} {field} must include a UTC offset")
    moment = moment.astimezone(timezone.utc)
    if moment.microsecond:
        raise ValueError(f"trade {index} {field} must have whole-second precision")
    return int(moment.timestamp())


def export_deals(report_path: Path, lots_path: Path, output_path: Path) -> int:
    report = json.loads(report_path.read_text(encoding="utf-8"))
    trades = report.get("result", {}).get("trades")
    if not isinstance(trades, list):
        raise ValueError("backtest report must contain result.trades array")
    lots = _load_trade_lots(lots_path)
    expected = set(range(len(trades)))
    actual = set(lots)
    if actual != expected:
        missing = sorted(expected - actual)
        extra = sorted(actual - expected)
        raise ValueError(f"lot map trade indices mismatch; missing={missing}, extra={extra}")

    rows: list[tuple[int, int, str, Decimal]] = []
    for index, trade in enumerate(trades):
        if not isinstance(trade, dict):
            raise ValueError(f"trade {index} must be an object")
        entry = _utc_epoch(trade.get("entry_time_utc"), "entry_time_utc", index)
        exit_ = _utc_epoch(trade.get("exit_time_utc"), "exit_time_utc", index)
        if exit_ < entry:
            raise ValueError(f"trade {index} exits before entry")
        volume = lots[index]
        rows.append((entry, index, "OPEN", volume))
        rows.append((exit_, index, "CLOSE", volume))

    rows.sort(key=lambda item: (item[0], item[1], item[2]))
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(("time_utc_epoch", "volume_lots", "trade_index", "deal_leg"))
        for epoch, index, leg, volume in rows:
            writer.writerow((epoch, format(volume, "f"), index, leg))
    return len(trades)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Export explicit backtest trade lots as UTC commission deal legs")
    parser.add_argument("--backtest-report", required=True, type=Path)
    parser.add_argument("--trade-lots", required=True, type=Path, help="CSV: zero-based trade_index,volume_lots")
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args(argv)
    try:
        count = export_deals(args.backtest_report, args.trade_lots, args.out)
        print(json.dumps({"status": "OK", "trades": count, "deal_rows": count * 2, "out": str(args.out)}))
        return 0
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(json.dumps({"status": "FAILED", "error": str(exc)}))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
