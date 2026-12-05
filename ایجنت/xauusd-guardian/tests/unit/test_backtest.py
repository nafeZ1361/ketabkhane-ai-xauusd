from __future__ import annotations

import ast
import inspect
import sqlite3
from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest

from guardian.contracts.market import MarketBar, Timeframe
from guardian.contracts.signals import Direction
from guardian.domain.backtest import BacktestError, BacktestSpec, run_backtest
from guardian.domain.strategy.ema_cross import evaluate as evaluate_ema


def make_bars(closes: list[float] | None = None, *, symbol: str = "XAUUSD.") -> list[MarketBar]:
    if closes is None:
        closes = (
            [float(150 - i) for i in range(50)]
            + [float(102 + i) for i in range(40)]
            + [float(141 - i) for i in range(40)]
            + [float(102 + i) for i in range(40)]
        )
    start = datetime(2026, 1, 5, tzinfo=timezone.utc)
    bars = []
    for index, close in enumerate(closes):
        moment = start + timedelta(minutes=5 * index)
        bars.append(MarketBar(
            symbol=symbol,
            timeframe=Timeframe.M5,
            time_utc=moment,
            open=close,
            high=close + 1.0,
            low=close - 1.0,
            close=close,
            tick_volume=10,
            spread_points=2,
            real_volume=0.0,
        ))
    return bars


def make_spec(**overrides: object) -> BacktestSpec:
    values: dict[str, object] = {
        "symbol": "XAUUSD.",
        "point_size": Decimal("0.01"),
        "slippage_points": Decimal("1"),
        "commission_per_round_trip": Decimal("0.03"),
    }
    values.update(overrides)
    return BacktestSpec(**values)  # type: ignore[arg-type]


def test_backtest_is_deterministic_and_hashes_identical_input() -> None:
    bars, spec = make_bars(), make_spec()
    first = run_backtest(bars, spec)
    second = run_backtest(bars, spec)
    assert first.content_sha256 == second.content_sha256
    assert first.input_sha256 == second.input_sha256
    assert [trade.as_dict() for trade in first.trades] == [trade.as_dict() for trade in second.trades]


def test_only_next_bar_open_can_fill_a_signal() -> None:
    bars = make_bars()
    result = run_backtest(bars, make_spec())
    signals = evaluate_ema(bars, now=bars[-1].time_utc + timedelta(minutes=5))
    signal_times = {signal.bar_time_utc for signal in signals}
    bar_times = {bar.time_utc for bar in bars}
    assert result.trades
    for trade in result.trades:
        assert trade.entry_time_utc in bar_times
        assert any(signal_time + timedelta(minutes=5) == trade.entry_time_utc for signal_time in signal_times)


def test_buy_fill_pays_full_recorded_bid_ask_spread_and_slippage() -> None:
    bars = make_bars()
    result = run_backtest(bars, make_spec())
    long_trade = next(trade for trade in result.trades if trade.side is Direction.LONG)
    entry_bar = next(bar for bar in bars if bar.time_utc == long_trade.entry_time_utc)
    expected = Decimal(str(entry_bar.open)) + Decimal(entry_bar.spread_points) * Decimal("0.01") + Decimal("0.01")
    assert long_trade.entry_price == expected


def test_short_entry_is_bid_less_adverse_slippage() -> None:
    bars = make_bars()
    result = run_backtest(bars, make_spec())
    short_trade = next(trade for trade in result.trades if trade.side is Direction.SHORT)
    entry_bar = next(bar for bar in bars if bar.time_utc == short_trade.entry_time_utc)
    expected = Decimal(str(entry_bar.open)) - Decimal("0.01")
    assert short_trade.entry_price == expected


def test_commission_is_deducted_once_per_completed_trade() -> None:
    result = run_backtest(make_bars(), make_spec())
    assert result.trades
    for trade in result.trades:
        assert trade.gross_pnl_price_units - trade.net_pnl_price_units == Decimal("0.03")
        assert trade.commission_price_units == Decimal("0.03")


def test_opposite_signal_closes_and_reverses_position() -> None:
    result = run_backtest(make_bars(), make_spec())
    assert any(trade.exit_reason == "OPPOSITE_SIGNAL" for trade in result.trades)
    assert any(trade.side is Direction.LONG for trade in result.trades)
    assert any(trade.side is Direction.SHORT for trade in result.trades)


def test_open_position_is_closed_at_final_bar_close() -> None:
    result = run_backtest(make_bars(), make_spec())
    assert result.trades[-1].exit_reason == "END_OF_DATA"
    assert result.trades[-1].exit_time_utc == make_bars()[-1].time_utc + timedelta(minutes=5)


def test_final_bar_signal_cannot_open_a_new_trade() -> None:
    bars = make_bars()
    result = run_backtest(bars, make_spec())
    signals = evaluate_ema(bars, now=bars[-1].time_utc + timedelta(minutes=5))
    if signals and signals[-1].bar_time_utc == bars[-1].time_utc:
        assert all(trade.entry_time_utc != bars[-1].time_utc + timedelta(minutes=5) for trade in result.trades)


def test_future_suffix_does_not_change_earlier_completed_trades() -> None:
    bars = make_bars()
    cutoff = 82
    prefix_result = run_backtest(bars[:cutoff], make_spec())
    full_result = run_backtest(bars, make_spec())
    prefix_completed = [trade.as_dict() for trade in prefix_result.trades if trade.exit_reason != "END_OF_DATA"]
    full_completed_before_cutoff = [
        trade.as_dict() for trade in full_result.trades
        if trade.exit_reason != "END_OF_DATA"
        and trade.exit_time_utc <= bars[cutoff - 1].time_utc + timedelta(minutes=5)
    ]
    assert prefix_completed == full_completed_before_cutoff


@pytest.mark.parametrize("overrides", [
    {"point_size": Decimal("0")},
    {"point_size": Decimal("-0.01")},
    {"slippage_points": Decimal("-1")},
    {"commission_per_round_trip": Decimal("-0.1")},
    {"point_size": 0.01},
])
def test_invalid_cost_specification_fails_closed(overrides: dict[str, object]) -> None:
    with pytest.raises(BacktestError):
        make_spec(**overrides)


def test_unknown_strategy_and_non_m5_are_rejected() -> None:
    with pytest.raises(BacktestError):
        make_spec(strategy_id="other")
    with pytest.raises(BacktestError):
        make_spec(timeframe=Timeframe.H1)


def test_insufficient_bars_are_rejected() -> None:
    with pytest.raises(BacktestError, match="insufficient"):
        run_backtest(make_bars([100.0] * 49), make_spec())


def test_wrong_symbol_is_rejected() -> None:
    with pytest.raises(BacktestError, match="symbol mismatch"):
        run_backtest(make_bars(symbol="XAUUSD"), make_spec())


def test_duplicate_or_reversed_timestamps_are_rejected() -> None:
    bars = make_bars()
    with pytest.raises(BacktestError, match="strictly increasing"):
        run_backtest([*bars[:50], bars[49], *bars[51:]], make_spec())
    with pytest.raises(BacktestError, match="strictly increasing"):
        run_backtest([bars[1], bars[0], *bars[2:]], make_spec())


def test_invalid_ohlc_and_nonfinite_volume_are_rejected() -> None:
    bars = make_bars()
    bad = list(bars)
    bad[0] = MarketBar(
        symbol="XAUUSD.", timeframe=Timeframe.M5, time_utc=bars[0].time_utc,
        open=100.0, high=99.0, low=98.0, close=100.0, spread_points=2,
    )
    with pytest.raises(BacktestError, match="OHLC"):
        run_backtest(bad, make_spec())

    bad = list(bars)
    bad[0] = MarketBar(
        symbol="XAUUSD.", timeframe=Timeframe.M5, time_utc=bars[0].time_utc,
        open=100.0, high=101.0, low=99.0, close=100.0, real_volume=float("nan"),
    )
    with pytest.raises(BacktestError, match="real_volume"):
        run_backtest(bad, make_spec())


def test_negative_spread_and_volume_are_rejected() -> None:
    bars = make_bars()
    bad = list(bars)
    bad[0] = MarketBar(
        symbol="XAUUSD.", timeframe=Timeframe.M5, time_utc=bars[0].time_utc,
        open=100.0, high=101.0, low=99.0, close=100.0, spread_points=-1,
    )
    with pytest.raises(BacktestError, match="spread_points"):
        run_backtest(bad, make_spec())

    bad = list(bars)
    bad[0] = MarketBar(
        symbol="XAUUSD.", timeframe=Timeframe.M5, time_utc=bars[0].time_utc,
        open=100.0, high=101.0, low=99.0, close=100.0, tick_volume=-1,
    )
    with pytest.raises(BacktestError, match="tick_volume"):
        run_backtest(bad, make_spec())


def test_no_crosses_produce_zero_trades_and_undefined_profit_factor() -> None:
    bars = make_bars([100.0] * 60)
    result = run_backtest(bars, make_spec())
    assert result.trades == ()
    assert result.net_pnl_price_units == Decimal("0")
    assert result.profit_factor is None


def test_report_metrics_are_consistent() -> None:
    result = run_backtest(make_bars(), make_spec())
    assert result.wins + result.losses + result.breakeven == len(result.trades)
    if result.trades:
        assert result.expectancy_price_units == result.net_pnl_price_units / Decimal(len(result.trades))
    assert result.max_drawdown_price_units >= Decimal("0")


def test_short_stop_trigger_uses_ask_high_including_spread(monkeypatch) -> None:
    from guardian.contracts.signals import Signal

    bars = make_bars([100.0] * 55)
    bars[52] = MarketBar(symbol="XAUUSD.", timeframe=Timeframe.M5,
        time_utc=bars[52].time_utc, open=100.0, high=101.0, low=99.5,
        close=100.0, spread_points=2)
    signal = Signal(symbol="XAUUSD.", timeframe="M5", bar_time_utc=bars[50].time_utc,
        direction=Direction.SHORT, strength=Decimal("1"),
        strategy_id="ema_cross_v1", reason_code="TEST_SHORT")
    monkeypatch.setattr("guardian.domain.backtest.evaluate_ema", lambda *_args, **_kwargs: [signal])
    result = run_backtest(bars, make_spec(stop_atr_period=14,
        stop_atr_multiple=Decimal("0.5"), take_profit_atr_multiple=Decimal("0.5"),
        commission_per_round_trip=Decimal("0")))
    assert result.trades[0].exit_reason == "STOP_LOSS"
    assert result.trades[0].stop_price == Decimal("101.02")
    assert result.trades[0].exit_price == Decimal("101.03")


def test_short_target_does_not_trigger_on_bid_low_alone(monkeypatch) -> None:
    from guardian.contracts.signals import Signal

    bars = make_bars([100.0] * 55)
    bars[50] = MarketBar(symbol="XAUUSD.", timeframe=Timeframe.M5,
        time_utc=bars[50].time_utc, open=100.0, high=101.0, low=99.0,
        close=100.0, spread_points=0)
    bars[52] = MarketBar(symbol="XAUUSD.", timeframe=Timeframe.M5,
        time_utc=bars[52].time_utc, open=100.0, high=100.5, low=98.99,
        close=100.0, spread_points=2)
    for index in (53, 54):
        bars[index] = MarketBar(symbol="XAUUSD.", timeframe=Timeframe.M5,
            time_utc=bars[index].time_utc, open=100.0, high=100.5, low=99.5,
            close=100.0, spread_points=2)
    signal = Signal(symbol="XAUUSD.", timeframe="M5", bar_time_utc=bars[50].time_utc,
        direction=Direction.SHORT, strength=Decimal("1"),
        strategy_id="ema_cross_v1", reason_code="TEST_SHORT")
    monkeypatch.setattr("guardian.domain.backtest.evaluate_ema", lambda *_args, **_kwargs: [signal])
    result = run_backtest(bars, make_spec(stop_atr_period=14,
        stop_atr_multiple=Decimal("0.5"), take_profit_atr_multiple=Decimal("0.5"),
        commission_per_round_trip=Decimal("0")))
    assert result.trades[0].exit_reason == "END_OF_DATA"



def test_short_stop_gap_uses_ask_open_and_adverse_slippage(monkeypatch) -> None:
    from guardian.contracts.signals import Signal

    bars = make_bars([100.0] * 55)
    # Signal bar 50 anchors the short stop at its ASK close + 0.5 * ATR.
    # Bar 52 opens above that stop even before adding its current spread.
    bars[52] = MarketBar(symbol="XAUUSD.", timeframe=Timeframe.M5,
        time_utc=bars[52].time_utc, open=101.10, high=101.50, low=100.80,
        close=101.20, spread_points=2)
    signal = Signal(symbol="XAUUSD.", timeframe="M5", bar_time_utc=bars[50].time_utc,
        direction=Direction.SHORT, strength=Decimal("1"),
        strategy_id="ema_cross_v1", reason_code="TEST_SHORT")
    monkeypatch.setattr("guardian.domain.backtest.evaluate_ema", lambda *_args, **_kwargs: [signal])
    result = run_backtest(bars, make_spec(stop_atr_period=14,
        stop_atr_multiple=Decimal("0.5"), take_profit_atr_multiple=Decimal("0.5"),
        commission_per_round_trip=Decimal("0")))

    trade = result.trades[0]
    assert trade.exit_reason == "STOP_LOSS"
    assert trade.stop_price == Decimal("101.02")
    # Gap fill is the current bar ASK open (101.12) plus one point slippage.
    assert trade.exit_price == Decimal("101.13")



def test_opposite_signal_bars_held_uses_actual_exit_bar(monkeypatch) -> None:
    from guardian.contracts.signals import Signal

    bars = make_bars([100.0] * 55)
    signals = [
        Signal(symbol="XAUUSD.", timeframe="M5", bar_time_utc=bars[50].time_utc,
            direction=Direction.LONG, strength=Decimal("1"),
            strategy_id="ema_cross_v1", reason_code="TEST_LONG"),
        Signal(symbol="XAUUSD.", timeframe="M5", bar_time_utc=bars[53].time_utc,
            direction=Direction.SHORT, strength=Decimal("1"),
            strategy_id="ema_cross_v1", reason_code="TEST_SHORT"),
    ]
    monkeypatch.setattr("guardian.domain.backtest.evaluate_ema", lambda *_args, **_kwargs: signals)
    result = run_backtest(bars, make_spec())
    assert result.trades[0].exit_reason == "OPPOSITE_SIGNAL"
    assert result.trades[0].bars_held == 3


def test_backtest_domain_has_no_broker_or_network_surface() -> None:
    from guardian.domain import backtest

    tree = ast.parse(inspect.getsource(backtest))
    forbidden = {"MetaTrader5", "order_send", "order_check", "account_info", "positions_get", "urlopen", "requests"}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            assert all(alias.name not in forbidden for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            assert node.module not in forbidden
        elif isinstance(node, ast.Attribute):
            assert node.attr not in forbidden
        elif isinstance(node, ast.Name):
            assert node.id not in forbidden


def test_cli_query_is_read_only_and_excludes_quarantined_runs() -> None:
    from scripts.backtest import _load_bars

    import tempfile
    from pathlib import Path

    with tempfile.TemporaryDirectory() as folder:
        db = Path(folder) / "fixture.sqlite3"
        conn = sqlite3.connect(db)
        conn.executescript("""
            CREATE TABLE feed_runs (run_id TEXT PRIMARY KEY, status TEXT NOT NULL);
            CREATE TABLE bars (
                symbol TEXT, timeframe TEXT, time_utc TEXT, open REAL, high REAL,
                low REAL, close REAL, tick_volume INTEGER, spread_points INTEGER,
                real_volume REAL, run_id TEXT
            );
            INSERT INTO feed_runs VALUES ('good', 'OK'), ('bad', 'QUARANTINED');
            INSERT INTO bars VALUES
                ('XAUUSD.', 'M5', '2026-01-05T00:00:00+00:00', 100, 101, 99, 100, 1, 2, 0, 'good'),
                ('XAUUSD.', 'M5', '2026-01-05T00:05:00+00:00', 100, 101, 99, 100, 1, 2, 0, 'bad');
        """)
        conn.commit()
        conn.close()
        loaded = _load_bars(db, "XAUUSD.")
        assert len(loaded) == 1
        assert loaded[0].time_utc == datetime(2026, 1, 5, tzinfo=timezone.utc)
        readonly = sqlite3.connect(f"file:{db.as_posix()}?mode=ro", uri=True)
        with pytest.raises(sqlite3.OperationalError):
            readonly.execute("UPDATE bars SET close = 101")
        readonly.close()
