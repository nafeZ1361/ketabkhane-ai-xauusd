"""Generate an explicit research-only per-trade lot map from an offline backtest.

No defaults are supplied. Fixed sizing requires an explicit fixed lot value.
Risk sizing requires explicit synthetic/research capital, risk percentage,
contract size and broker lot constraints. This tool never reads account data
or activates a trading policy.
"""
from __future__ import annotations

import argparse
import csv
import json
from decimal import Decimal, InvalidOperation, ROUND_FLOOR
from pathlib import Path
from typing import Any


def decimal_arg(raw: str) -> Decimal:
    try:
        value = Decimal(raw)
    except InvalidOperation as exc:
        raise argparse.ArgumentTypeError("must be a decimal number") from exc
    if not value.is_finite():
        raise argparse.ArgumentTypeError("must be finite")
    return value


def _positive(name: str, value: Decimal) -> Decimal:
    if not value.is_finite() or value <= 0:
        raise ValueError(f"{name} must be positive and finite")
    return value


def _load_trades(report_path: Path) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    report = json.loads(report_path.read_text(encoding="utf-8"))
    result = report.get("result")
    if not isinstance(result, dict) or not isinstance(result.get("trades"), list):
        raise ValueError("backtest report must contain result.trades array")
    return report, result["trades"]


def _fixed_lots(trades: list[dict[str, Any]], lots: Decimal) -> list[Decimal]:
    _positive("fixed_lots", lots)
    return [lots for _ in trades]


def _risk_lots(
    trades: list[dict[str, Any]],
    capital_usd: Decimal,
    risk_percent: Decimal,
    contract_size: Decimal,
    lot_step: Decimal,
    min_lots: Decimal,
    max_lots: Decimal,
) -> list[Decimal]:
    for name, value in (
        ("capital_usd", capital_usd),
        ("risk_percent", risk_percent),
        ("contract_size", contract_size),
        ("lot_step", lot_step),
        ("min_lots", min_lots),
        ("max_lots", max_lots),
    ):
        _positive(name, value)
    if risk_percent > 100:
        raise ValueError("risk_percent must be <= 100")
    if min_lots > max_lots:
        raise ValueError("min_lots must be <= max_lots")
    risk_budget = capital_usd * risk_percent / Decimal("100")
    result: list[Decimal] = []
    for index, trade in enumerate(trades):
        try:
            entry = Decimal(str(trade["entry_price"]))
            stop_raw = trade.get("stop_price")
            if stop_raw is None:
                raise ValueError("missing stop_price")
            stop = Decimal(str(stop_raw))
        except (KeyError, InvalidOperation, TypeError) as exc:
            raise ValueError(f"trade {index} lacks valid entry_price/stop_price for risk sizing") from exc
        if not entry.is_finite() or not stop.is_finite() or entry <= 0 or stop <= 0:
            raise ValueError(f"trade {index} has invalid entry/stop price")
        distance = abs(entry - stop)
        if distance <= 0:
            raise ValueError(f"trade {index} has zero stop distance")
        raw_lots = risk_budget / (distance * contract_size)
        stepped = (raw_lots / lot_step).to_integral_value(rounding=ROUND_FLOOR) * lot_step
        if stepped < min_lots:
            raise ValueError(
                f"trade {index} calculated lots {stepped} below min_lots {min_lots}; refusing to round up"
            )
        if stepped > max_lots:
            raise ValueError(
                f"trade {index} calculated lots {stepped} above max_lots {max_lots}; refusing to clamp"
            )
        result.append(stepped)
    return result


def generate_lot_map(
    report_path: Path,
    output_path: Path,
    metadata_path: Path,
    mode: str,
    parameters: dict[str, Decimal],
) -> int:
    report, trades = _load_trades(report_path)
    if mode == "fixed":
        lots = _fixed_lots(trades, parameters["fixed_lots"])
    elif mode == "risk":
        lots = _risk_lots(trades, **parameters)
    else:
        raise ValueError("mode must be fixed or risk")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(("trade_index", "volume_lots"))
        for index, volume in enumerate(lots):
            writer.writerow((index, format(volume, "f")))

    metadata = {
        "status": "RESEARCH_ONLY_NOT_AN_APPROVED_TRADING_POLICY",
        "mode": mode,
        "source_report_content_sha256": report.get("content_sha256"),
        "source_trade_count": len(trades),
        "parameters": {key: format(value, "f") for key, value in parameters.items()},
        "sizing_formula": (
            "fixed lots per trade" if mode == "fixed"
            else "floor((capital_usd * risk_percent / 100) / (abs(entry_price - stop_price) * contract_size), lot_step)"
        ),
        "constraints": [
            "No account, balance, equity, margin, position, deal or history data is read.",
            "All inputs are explicit research assumptions; none is an approved Guardian risk policy.",
            "Risk sizing requires a valid stop_price on every trade and does not model commission, swap, slippage beyond the backtest fills, or gap risk in the sizing budget.",
            "Contract size and lot constraints must be verified against the applicable broker symbol specification before interpreting results.",
            "No automatic min-lot round-up or max-lot clamping is performed.",
        ],
        "lot_map_path": str(output_path),
    }
    metadata_path.parent.mkdir(parents=True, exist_ok=True)
    metadata_path.write_text(json.dumps(metadata, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return len(lots)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Generate an explicit research-only backtest lot map.")
    parser.add_argument("--backtest-report", required=True, type=Path)
    parser.add_argument("--mode", required=True, choices=("fixed", "risk"))
    parser.add_argument("--out", required=True, type=Path, help="trade_index,volume_lots CSV")
    parser.add_argument("--metadata-out", required=True, type=Path)
    parser.add_argument("--fixed-lots", type=decimal_arg)
    parser.add_argument("--capital-usd", type=decimal_arg)
    parser.add_argument("--risk-percent", type=decimal_arg)
    parser.add_argument("--contract-size", type=decimal_arg)
    parser.add_argument("--lot-step", type=decimal_arg)
    parser.add_argument("--min-lots", type=decimal_arg)
    parser.add_argument("--max-lots", type=decimal_arg)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.mode == "fixed":
            if args.fixed_lots is None or any(value is not None for value in (
                args.capital_usd, args.risk_percent, args.contract_size,
                args.lot_step, args.min_lots, args.max_lots,
            )):
                raise ValueError("fixed mode requires only --fixed-lots")
            parameters = {"fixed_lots": args.fixed_lots}
        else:
            if args.fixed_lots is not None or any(value is None for value in (
                args.capital_usd, args.risk_percent, args.contract_size,
                args.lot_step, args.min_lots, args.max_lots,
            )):
                raise ValueError(
                    "risk mode requires --capital-usd, --risk-percent, --contract-size, "
                    "--lot-step, --min-lots and --max-lots; --fixed-lots is forbidden"
                )
            parameters = {
                "capital_usd": args.capital_usd,
                "risk_percent": args.risk_percent,
                "contract_size": args.contract_size,
                "lot_step": args.lot_step,
                "min_lots": args.min_lots,
                "max_lots": args.max_lots,
            }
        count = generate_lot_map(
            args.backtest_report, args.out, args.metadata_out, args.mode, parameters
        )
        print(json.dumps({
            "status": "OK",
            "classification": "RESEARCH_ONLY_NOT_AN_APPROVED_TRADING_POLICY",
            "mode": args.mode,
            "trades": count,
            "lot_map": str(args.out),
            "metadata": str(args.metadata_out),
        }, sort_keys=True))
        return 0
    except (OSError, ValueError, json.JSONDecodeError, ArithmeticError) as exc:
        print(json.dumps({"status": "FAILED", "error": str(exc)}, sort_keys=True))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
