"""Fixed 0.01-lot map and commission sensitivity for the reference backtest.

Two derived artifacts, both explicitly *research* outputs:

1. **Lot map** - every reference trade converted to account currency at a fixed
   ``0.01`` lot using the verified contract size (100 oz) and tick value. The map
   is a lookup table, not an optimisation: one size for every trade, no
   compounding, no equity-relative sizing.
2. **Commission sensitivity** - the same trades under several round-trip
   commission levels, because the broker's DEMO commission schedule is not
   verified. The engine's ``commission_per_round_trip`` is expressed in price
   units per abstract unit, so the levels are swept in those units and the USD
   equivalent at 0.01 lot is reported next to each.

The trade *count* must be identical across commission levels - commission is
deducted at exit and cannot change entries. That invariant is asserted, not
assumed; a differing count would mean the engine is not deterministic.

Usage::

    python scripts/research_lot_commission.py --db data/research/xauusd_research.sqlite3 \
        --out artifacts/research/lot_commission
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))  # so `scripts.backtest` resolves when run as a file

from guardian.domain.backtest import BacktestSpec, run_backtest  # noqa: E402

SCHEMA = "guardian.research.lot_commission.v1"
DEFAULT_CONTRACT_SIZE = Decimal("100")  # troy ounces per lot, verified from symbol_info
DEFAULT_LOTS = Decimal("0.01")

#: Round-trip commission in price units per abstract unit. 0 is the reference run;
#: the rest exist only to show how much the answer moves when the schedule is unknown.
COMMISSION_SWEEP = (
    Decimal("0"),
    Decimal("0.005"),
    Decimal("0.01"),
    Decimal("0.02"),
    Decimal("0.05"),
)


def usd(price_units: Decimal, contract_size: Decimal, lots: Decimal) -> Decimal:
    """Convert price units per abstract unit into account currency at a fixed size."""

    return price_units * contract_size * lots


def build_spec(commission: Decimal, *, point_size: Decimal, slippage_points: Decimal) -> BacktestSpec:
    return BacktestSpec(
        symbol="XAUUSD.",
        point_size=point_size,
        slippage_points=slippage_points,
        commission_per_round_trip=commission,
    )


def run_levels(bars, *, point_size: Decimal, slippage_points: Decimal, contract_size: Decimal, lots: Decimal):
    levels = []
    counts = set()
    for commission in COMMISSION_SWEEP:
        result = run_backtest(bars, build_spec(commission, point_size=point_size, slippage_points=slippage_points))
        counts.add(len(result.trades))
        levels.append(
            {
                "commission_per_round_trip_price_units": format(commission, "f"),
                "commission_per_round_trip_usd_at_lots": format(
                    usd(commission, contract_size, lots), "f"
                ),
                "trades": len(result.trades),
                "net_pnl_price_units": format(result.net_pnl_price_units, "f"),
                "net_pnl_usd_at_lots": format(
                    usd(result.net_pnl_price_units, contract_size, lots), "f"
                ),
                "expectancy_usd_at_lots": format(
                    usd(result.expectancy_price_units, contract_size, lots), "f"
                ),
                "max_drawdown_usd_at_lots": format(
                    usd(result.max_drawdown_price_units, contract_size, lots), "f"
                ),
                "content_sha256": result.content_sha256,
            }
        )
    if len(counts) != 1:
        raise SystemExit(f"trade count changed across commission levels: {sorted(counts)}")
    return levels, counts.pop()


def lot_map(result, *, contract_size: Decimal, lots: Decimal) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    cumulative = Decimal("0")
    for index, trade in enumerate(result.trades, start=1):
        value = usd(trade.net_pnl_price_units, contract_size, lots)
        cumulative += value
        rows.append(
            {
                "trade": index,
                "side": trade.side.value,
                "entry_time_utc": trade.entry_time_utc.isoformat(),
                "exit_time_utc": trade.exit_time_utc.isoformat(),
                "entry_price": format(trade.entry_price, "f"),
                "exit_price": format(trade.exit_price, "f"),
                "price_units": format(trade.net_pnl_price_units, "f"),
                "lots": format(lots, "f"),
                "usd": format(value, "f"),
                "cumulative_usd": format(cumulative, "f"),
                "exit_reason": trade.exit_reason,
            }
        )
    return rows


def markdown(payload: dict) -> str:
    reference = payload["levels"][0]
    lines = [
        "# Reference backtest — fixed 0.01 lot map and commission sensitivity",
        "",
        f"- Source database: `{payload['db']}`",
        f"- Bars: {payload['bars']} M5 bars, {payload['first_utc']} → {payload['last_utc']}",
        f"- Fixed size: {payload['lots']} lot, contract size {payload['contract_size']} oz",
        f"- Reference run commission: {reference['commission_per_round_trip_price_units']} (price units)",
        "",
        "## Commission sensitivity",
        "",
        "| commission (price units) | USD at 0.01 lot | trades | net (price units) | net USD | expectancy USD | max DD USD |",
        "|---|---|---|---|---|---|---|",
    ]
    for level in payload["levels"]:
        lines.append(
            "| {c} | {cu} | {t} | {n} | {nu} | {e} | {d} |".format(
                c=level["commission_per_round_trip_price_units"],
                cu=level["commission_per_round_trip_usd_at_lots"],
                t=level["trades"],
                n=level["net_pnl_price_units"],
                nu=level["net_pnl_usd_at_lots"],
                e=level["expectancy_usd_at_lots"],
                d=level["max_drawdown_usd_at_lots"],
            )
        )
    lines += [
        "",
        "## Lot map (first and last trades)",
        "",
        "| # | side | entry (UTC) | exit (UTC) | price units | USD | cumulative USD | exit reason |",
        "|---|---|---|---|---|---|---|---|",
    ]
    sample = payload["lot_map"][:5] + payload["lot_map"][-5:] if len(payload["lot_map"]) > 10 else payload["lot_map"]
    for row in sample:
        lines.append(
            f"| {row['trade']} | {row['side']} | {row['entry_time_utc']} | {row['exit_time_utc']} | "
            f"{row['price_units']} | {row['usd']} | {row['cumulative_usd']} | {row['exit_reason']} |"
        )
    lines += [
        "",
        f"The full map is in `lot_map.json` ({len(payload['lot_map'])} rows).",
        "",
        "## Provisional status",
        "",
        "- The broker's DEMO commission schedule is **unverified**; these levels are a sweep, not a quote.",
        "- The published Standard XAUUSD tier (0 USD per lot per side at ≤10 lots daily two-sided volume,",
        "  else 5 USD per lot per side on the whole day) is *not* applied here as a fact. At 0.01 lot per",
        "  trade the two-sided daily volume stays far below 10 lots, so that published rule would imply 0",
        "  commission — recorded as a provisional observation only, pending broker confirmation for the DEMO server.",
        "- The server-time rule is unverified, so day-boundary and session-dependent figures stay provisional.",
        "",
    ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Fixed lot map and commission sensitivity")
    parser.add_argument("--db", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--point-size", default="0.01")
    parser.add_argument("--slippage-points", default="1")
    parser.add_argument("--contract-size", default=str(DEFAULT_CONTRACT_SIZE))
    parser.add_argument("--lots", default=str(DEFAULT_LOTS))
    args = parser.parse_args(argv)

    from scripts.backtest import _load_bars  # the documented loader, reused unchanged

    bars = _load_bars(Path(args.db), "XAUUSD.")
    if not bars:
        raise SystemExit("no M5 bars in the database")
    contract_size = Decimal(args.contract_size)
    lots = Decimal(args.lots)
    levels, trade_count = run_levels(
        bars,
        point_size=Decimal(args.point_size),
        slippage_points=Decimal(args.slippage_points),
        contract_size=contract_size,
        lots=lots,
    )
    reference = run_backtest(
        bars,
        build_spec(Decimal("0"), point_size=Decimal(args.point_size), slippage_points=Decimal(args.slippage_points)),
    )
    payload = {
        "schema": SCHEMA,
        "built_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "db": str(Path(args.db)),
        "bars": len(bars),
        "first_utc": bars[0].time_utc.isoformat(),
        "last_utc": bars[-1].time_utc.isoformat(),
        "contract_size": format(contract_size, "f"),
        "lots": format(lots, "f"),
        "trade_count_reference": trade_count,
        "levels": levels,
        "lot_map": lot_map(reference, contract_size=contract_size, lots=lots),
        "provisional": [
            "commission schedule for the DEMO server is unverified",
            "server-time rule is unverified, so broker-day figures are provisional",
        ],
    }

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "lot_commission.json").write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    (out / "lot_map.json").write_text(json.dumps(payload["lot_map"], indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    (out / "lot_commission.md").write_text(markdown(payload) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"trades": trade_count, "levels": len(levels), "out": str(out)}, indent=2))
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
