from __future__ import annotations

import ast
import hashlib
import json
import sqlite3
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path

import pytest

from guardian.application.backtest_service import BacktestService
from guardian.contracts.market import MarketBar, Timeframe
from guardian.contracts.signals import Direction, Signal
from guardian.domain.backtest import (
    BacktestError,
    BacktestSpec,
    render_markdown_report,
    run_backtest,
)
from guardian.domain.risk import RiskSpec


ROOT = Path(__file__).resolve().parents[2]
START = datetime(2026, 11, 4, 12, 0, tzinfo=timezone.utc)
AS_OF = START + timedelta(minutes=5 * 120)


def make_bars(count: int = 120) -> list[MarketBar]:
    result = []
    for index in range(count):
        close = 4000.0 + index if index < 60 else 4060.0 - 0.5 * (index - 60)
        result.append(
            MarketBar(
                symbol="XAUUSD.",
                timeframe=Timeframe.M5,
                time_utc=START + timedelta(minutes=5 * index),
                open=close,
                high=close + 1.0,
                low=close - 1.0,
                close=close,
                tick_volume=10,
                spread_points=20,
                real_volume=0.0,
            )
        )
    return result


def make_spec(**overrides) -> BacktestSpec:
    values = dict(
        symbol="XAUUSD.",
        timeframe=Timeframe.M5,
        as_of_utc=AS_OF,
        source_revision="1e0c761e419acb1bad4ebe43d0eb01432f09d514",
        initial_equity=Decimal("10000"),
        risk_spec=RiskSpec(
            risk_fraction=Decimal("0.01"),
            value_per_point_lot=Decimal("1"),
            lot_step=Decimal("0.01"),
            min_lot=Decimal("0.01"),
            max_lot=Decimal("10"),
        ),
        point_size=Decimal("0.01"),
        stop_points=Decimal("300"),
        reward_multiple=Decimal("2"),
        spread_stress_points=Decimal("0"),
        slippage_points=Decimal("1"),
        fee_per_lot_per_side=Decimal("0"),
    )
    values.update(overrides)
    return BacktestSpec(**values)


def test_backtest_is_deterministic_and_report_digest_matches():
    bars = make_bars()
    first = run_backtest(bars, make_spec())
    second = run_backtest(bars, make_spec())
    assert first.as_dict() == second.as_dict()
    assert first.report_sha256 == second.report_sha256
    assert len(first.data_sha256) == 64
    assert first.report_sha256 == first.as_dict()["report_sha256"]
    canonical = json.dumps(first.as_dict(include_digest=False), sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    assert hashlib.sha256(canonical.encode("utf-8")).hexdigest() == first.report_sha256
    assert render_markdown_report(first) == render_markdown_report(second)


def test_signal_entry_occurs_at_next_bar_open():
    result = run_backtest(make_bars(), make_spec())
    assert result.trades, "fixture must produce at least one completed trade"
    for trade in result.trades:
        signal_time = datetime.fromisoformat(trade.signal_time_utc.replace("Z", "+00:00"))
        entry_time = datetime.fromisoformat(trade.entry_time_utc.replace("Z", "+00:00"))
        assert entry_time == signal_time + timedelta(minutes=5)


def test_trade_costs_and_risk_sizing_are_explicit():
    result = run_backtest(make_bars(), make_spec(spread_stress_points=Decimal("5")))
    assert result.trades
    trade = result.trades[0]
    assert Decimal(trade.lots) > 0
    assert Decimal(trade.risk_amount) == Decimal("100")
    assert Decimal(trade.spread_slippage_cost) > 0
    assert Decimal(trade.realized_loss) >= 0
    assert "spread_stress_points" in result.assumptions
    assert result.assumptions["sizing_equity"] == "synthetic_initial_equity_plus_realized_pnl"


def test_cost_stress_changes_report_and_does_not_improve_net_pnl():
    base = run_backtest(make_bars(), make_spec())
    stressed = run_backtest(make_bars(), make_spec(spread_stress_points=Decimal("10")))
    assert base.report_sha256 != stressed.report_sha256
    assert sum(Decimal(t.net_pnl) for t in stressed.trades) <= sum(
        Decimal(t.net_pnl) for t in base.trades
    )


def test_forming_bar_is_rejected():
    with pytest.raises(BacktestError, match="forming"):
        run_backtest(
            make_bars(),
            make_spec(as_of_utc=AS_OF - timedelta(minutes=1)),
        )


def test_duplicate_and_reversed_timestamps_are_rejected():
    bars = make_bars()
    with pytest.raises(BacktestError, match="duplicate or reversed"):
        run_backtest(bars[:20] + [bars[19]] + bars[20:], make_spec())
    reversed_bars = make_bars()
    reversed_bars[20], reversed_bars[21] = reversed_bars[21], reversed_bars[20]
    with pytest.raises(BacktestError, match="duplicate or reversed"):
        run_backtest(reversed_bars, make_spec())


def test_missing_expected_bar_fails_closed():
    bars = make_bars()
    del bars[75]
    with pytest.raises(BacktestError, match="quality is not OK"):
        run_backtest(bars, make_spec())


def test_invalid_ohlc_fails_closed():
    bars = make_bars()
    bars[75] = replace(bars[75], high=bars[75].low - 1)
    with pytest.raises(BacktestError, match="invalid OHLC"):
        run_backtest(bars, make_spec())


def test_unsupported_market_schema_is_rejected():
    bars = make_bars()
    bars[75] = replace(bars[75], schema_version=1)
    with pytest.raises(BacktestError, match="unsupported schema_version"):
        run_backtest(bars, make_spec())


def test_negative_volume_is_rejected():
    bars = make_bars()
    bars[75] = replace(bars[75], tick_volume=-1)
    with pytest.raises(BacktestError, match="tick_volume"):
        run_backtest(bars, make_spec())


def test_bars_inside_market_closure_are_rejected():
    shifted = [
        replace(bar, time_utc=bar.time_utc + timedelta(hours=5))
        for bar in make_bars()
    ]
    with pytest.raises(BacktestError, match="outside the declared market session"):
        run_backtest(
            shifted,
            make_spec(as_of_utc=AS_OF + timedelta(hours=5)),
        )


def test_risk_sizing_below_minimum_blocks_complete_run():
    with pytest.raises(BacktestError, match="risk sizing refused"):
        run_backtest(make_bars(), make_spec(initial_equity=Decimal("1")))


def test_unsupported_timeframe_and_invalid_costs_are_rejected():
    with pytest.raises(BacktestError, match="M5 only"):
        make_spec(timeframe=Timeframe.M1)
    with pytest.raises(BacktestError, match="non-negative"):
        make_spec(slippage_points=Decimal("-1"))


def test_quarantined_feed_runs_are_excluded_by_read_only_service():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.execute("CREATE TABLE feed_runs (run_id TEXT PRIMARY KEY, status TEXT NOT NULL)")
    conn.execute(
        "CREATE TABLE bars (symbol TEXT, timeframe TEXT, time_utc TEXT, open REAL, high REAL, "
        "low REAL, close REAL, tick_volume INTEGER, spread_points INTEGER, real_volume REAL, run_id TEXT)"
    )
    conn.execute("INSERT INTO feed_runs (run_id, status) VALUES ('q-run', 'QUARANTINED')")
    for bar in make_bars():
        conn.execute(
            "INSERT INTO bars VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            (
                bar.symbol, bar.timeframe.value, bar.time_utc.isoformat(), bar.open, bar.high,
                bar.low, bar.close, bar.tick_volume, bar.spread_points, bar.real_volume, "q-run",
            ),
        )
    conn.commit()
    with pytest.raises(BacktestError, match="no non-quarantined"):
        BacktestService(conn).load_bars(symbol="XAUUSD.", timeframe=Timeframe.M5)
    conn.close()


def test_backtest_production_sources_have_no_broker_or_order_surface():
    paths = [
        ROOT / "src" / "guardian" / "domain" / "backtest.py",
        ROOT / "src" / "guardian" / "application" / "backtest_service.py",
        ROOT / "scripts" / "backtest.py",
    ]
    forbidden = {
        "MetaTrader5", "mt5", "order_send", "order_check", "order_modify",
        "order_close", "account_info", "positions_get", "orders_get",
        "history_deals_get", "initialize",
    }
    for path in paths:
        text = path.read_text(encoding="utf-8-sig")
        tree = ast.parse(text, filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node, ast.Name):
                assert node.id not in forbidden, (path.name, node.id)
            if isinstance(node, ast.Attribute):
                assert node.attr not in forbidden, (path.name, node.attr)
            if isinstance(node, ast.Import):
                assert all(alias.name.split(".")[0] != "MetaTrader5" for alias in node.names)
            if isinstance(node, ast.ImportFrom):
                assert (node.module or "").split(".")[0] != "MetaTrader5"
        assert "guardian.adapters" not in text

def test_sqlite_adapter_preserves_ingestion_order_and_rejects_reversed_rows():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.execute("CREATE TABLE feed_runs (run_id TEXT PRIMARY KEY, status TEXT NOT NULL)")
    conn.execute(
        "CREATE TABLE bars (symbol TEXT, timeframe TEXT, time_utc TEXT, open REAL, high REAL, "
        "low REAL, close REAL, tick_volume INTEGER, spread_points INTEGER, real_volume REAL, run_id TEXT)"
    )
    conn.executemany(
        "INSERT INTO bars VALUES (?,?,?,?,?,?,?,?,?,?,?)",
        [
            (
                bar.symbol, bar.timeframe.value, bar.time_utc.isoformat(), bar.open, bar.high,
                bar.low, bar.close, bar.tick_volume, bar.spread_points, bar.real_volume, "clean-run",
            )
            for bar in reversed(make_bars())
        ],
    )
    conn.commit()
    with pytest.raises(BacktestError, match="duplicate or reversed"):
        BacktestService(conn).run(make_spec())
    conn.close()

def test_abbreviated_source_revision_is_rejected():
    with pytest.raises(BacktestError, match="full 40- or 64-character"):
        make_spec(source_revision="1e0c761")


def test_boolean_ohlc_is_rejected_even_without_trade_execution_on_that_bar():
    bars = make_bars()
    bars[75] = replace(bars[75], open=True, high=True, low=True, close=True)
    with pytest.raises(BacktestError, match="must be numeric OHLC"):
        run_backtest(bars, make_spec())



def _forced_signal(bar: MarketBar, direction: Direction) -> Signal:
    return Signal(
        symbol=bar.symbol,
        timeframe=bar.timeframe.value,
        bar_time_utc=bar.time_utc,
        direction=direction,
        strength=Decimal("1"),
        strategy_id="ema_cross_v1",
        reason_code="TEST_FORCED",
    )


def test_same_bar_stop_target_collision_is_stop_first(monkeypatch):
    bars = make_bars()
    bars[60] = replace(
        bars[60], open=4000.0, high=4010.0, low=3990.0, close=4000.0
    )
    signal = _forced_signal(bars[59], Direction.LONG)
    monkeypatch.setattr(
        "guardian.domain.backtest.ema_cross.evaluate",
        lambda *_args, **_kwargs: [signal],
    )

    result = run_backtest(bars, make_spec())

    assert result.trades
    trade = result.trades[0]
    assert trade.exit_reason == "STOP_LOSS"
    assert trade.exit_mid_price == trade.stop_price


def test_long_stop_gap_fills_at_adverse_bar_open(monkeypatch):
    bars = make_bars()
    bars[60] = replace(
        bars[60], open=4000.0, high=4001.0, low=3999.0, close=4000.0
    )
    bars[61] = replace(
        bars[61], open=3990.0, high=3991.0, low=3989.0, close=3990.0
    )
    signal = _forced_signal(bars[59], Direction.LONG)
    monkeypatch.setattr(
        "guardian.domain.backtest.ema_cross.evaluate",
        lambda *_args, **_kwargs: [signal],
    )

    result = run_backtest(bars, make_spec())

    assert result.trades
    trade = result.trades[0]
    assert trade.exit_reason == "STOP_GAP"
    assert trade.exit_mid_price == "3990.0"
    assert Decimal(trade.exit_mid_price) < Decimal(trade.stop_price)


def test_opposite_closed_bar_signal_exits_at_current_open_before_intrabar(monkeypatch):
    bars = make_bars()
    bars[60] = replace(
        bars[60], open=4000.0, high=4001.0, low=3999.0, close=4000.0
    )
    bars[61] = replace(
        bars[61], open=4001.0, high=4002.0, low=4000.0, close=4001.0
    )
    signals = [
        _forced_signal(bars[59], Direction.LONG),
        _forced_signal(bars[60], Direction.SHORT),
    ]
    monkeypatch.setattr(
        "guardian.domain.backtest.ema_cross.evaluate",
        lambda *_args, **_kwargs: signals,
    )

    result = run_backtest(bars, make_spec())

    assert result.trades
    trade = result.trades[0]
    assert trade.exit_reason == "OPPOSITE_SIGNAL"
    assert trade.exit_mid_price == "4001.0"
    assert trade.exit_time_utc == bars[61].time_utc.isoformat().replace("+00:00", "Z")
