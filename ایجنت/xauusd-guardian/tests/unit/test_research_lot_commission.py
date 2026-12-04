"""Tests for the fixed-lot map and commission sensitivity helpers."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest

from scripts import research_lot_commission as lab

from guardian.contracts.market import MarketBar, Timeframe


def bars(count: int = 200) -> list[MarketBar]:
    start = datetime(2026, 1, 5, tzinfo=timezone.utc)
    closes = (
        [float(150 - i) for i in range(50)]
        + [float(102 + i) for i in range(40)]
        + [float(141 - i) for i in range(40)]
        + [float(102 + i) for i in range(40)]
        + [float(120) for _ in range(count - 170)]
    )
    return [
        MarketBar(
            symbol="XAUUSD.",
            timeframe=Timeframe.M5,
            time_utc=start + timedelta(minutes=5 * index),
            open=close,
            high=close + 1.0,
            low=close - 1.0,
            close=close,
            tick_volume=10,
            spread_points=2,
            real_volume=0.0,
        )
        for index, close in enumerate(closes)
    ]


def test_usd_conversion_uses_contract_size_and_lots() -> None:
    # 1.00 price unit on 100 oz at 0.01 lot = 1.00 USD
    assert lab.usd(Decimal("1"), Decimal("100"), Decimal("0.01")) == Decimal("1.00")
    # 0.25 price units on the same size = 0.25 USD
    assert lab.usd(Decimal("0.25"), Decimal("100"), Decimal("0.01")) == Decimal("0.25")
    # a full lot scales by 100
    assert lab.usd(Decimal("0.25"), Decimal("100"), Decimal("1")) == Decimal("25.00")


def test_spec_carries_the_requested_costs() -> None:
    spec = lab.build_spec(Decimal("0"), point_size=Decimal("0.01"), slippage_points=Decimal("1"))
    assert spec.point_size == Decimal("0.01")
    assert spec.slippage_points == Decimal("1")
    assert spec.commission_per_round_trip == Decimal("0")


def test_commission_sweep_is_ordered_and_starts_at_zero() -> None:
    assert lab.COMMISSION_SWEEP[0] == Decimal("0")
    assert list(lab.COMMISSION_SWEEP) == sorted(lab.COMMISSION_SWEEP)
    assert len(set(lab.COMMISSION_SWEEP)) == len(lab.COMMISSION_SWEEP)


def test_levels_keep_the_trade_count_constant() -> None:
    series = bars()
    levels, count = lab.run_levels(
        series,
        point_size=Decimal("0.01"),
        slippage_points=Decimal("1"),
        contract_size=Decimal("100"),
        lots=Decimal("0.01"),
    )
    assert len(levels) == len(lab.COMMISSION_SWEEP)
    assert {level["trades"] for level in levels} == {count}
    # a higher commission can never improve the net result
    nets = [Decimal(level["net_pnl_price_units"]) for level in levels]
    assert nets == sorted(nets, reverse=True)


def test_net_moves_by_exactly_the_commission_delta() -> None:
    series = bars()
    levels, count = lab.run_levels(
        series,
        point_size=Decimal("0.01"),
        slippage_points=Decimal("1"),
        contract_size=Decimal("100"),
        lots=Decimal("0.01"),
    )
    zero = Decimal(levels[0]["net_pnl_price_units"])
    for level in levels[1:]:
        commission = Decimal(level["commission_per_round_trip_price_units"])
        expected = zero - commission * count
        assert Decimal(level["net_pnl_price_units"]) == expected


def test_lot_map_accumulates_and_records_the_size() -> None:
    from guardian.domain.backtest import run_backtest

    series = bars()
    result = run_backtest(series, lab.build_spec(Decimal("0"), point_size=Decimal("0.01"), slippage_points=Decimal("1")))
    rows = lab.lot_map(result, contract_size=Decimal("100"), lots=Decimal("0.01"))
    assert len(rows) == len(result.trades)
    if rows:
        assert rows[0]["lots"] == "0.01"
        total = sum(Decimal(row["usd"]) for row in rows)
        assert Decimal(rows[-1]["cumulative_usd"]) == total


def test_markdown_reports_the_provisional_status() -> None:
    payload = {
        "db": "x.sqlite3",
        "bars": 2,
        "first_utc": "2026-01-05T00:00:00+00:00",
        "last_utc": "2026-01-05T00:05:00+00:00",
        "contract_size": "100",
        "lots": "0.01",
        "levels": [
            {
                "commission_per_round_trip_price_units": "0",
                "commission_per_round_trip_usd_at_lots": "0.00",
                "trades": 1,
                "net_pnl_price_units": "1.0",
                "net_pnl_usd_at_lots": "1.00",
                "expectancy_usd_at_lots": "1.00",
                "max_drawdown_usd_at_lots": "0.00",
            }
        ],
        "lot_map": [
            {
                "trade": 1,
                "side": "LONG",
                "entry_time_utc": "a",
                "exit_time_utc": "b",
                "price_units": "1.0",
                "usd": "1.00",
                "cumulative_usd": "1.00",
                "exit_reason": "OPPOSITE_SIGNAL",
            }
        ],
    }
    text = lab.markdown(payload)
    assert "Commission sensitivity" in text
    assert "unverified" in text
    assert "0.01" in text
    assert "provisional" in text.lower()
