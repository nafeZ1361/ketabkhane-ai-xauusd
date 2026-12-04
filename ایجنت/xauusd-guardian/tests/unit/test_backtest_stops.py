from __future__ import annotations

from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest

from guardian.contracts.market import MarketBar, Timeframe
from guardian.contracts.signals import Direction, Signal
from guardian.domain.backtest import BacktestError, BacktestSpec
from guardian.domain.backtest_stops import StopBacktestSpec, _atr_sma, run_stop_backtest


def bars_from(closes: list[float]) -> list[MarketBar]:
    start = datetime(2026, 1, 5, tzinfo=timezone.utc)
    return [
        MarketBar(
            symbol="XAUUSD.", timeframe=Timeframe.M5,
            time_utc=start + timedelta(minutes=5 * i),
            open=value, high=value + 1.0, low=value - 1.0, close=value,
            tick_volume=10, spread_points=2, real_volume=0.0,
        )
        for i, value in enumerate(closes)
    ]


def sample_bars() -> list[MarketBar]:
    closes = (
        [float(150 - i) for i in range(50)]
        + [float(102 + i) for i in range(40)]
        + [float(141 - i) for i in range(40)]
        + [float(102 + i) for i in range(40)]
    )
    return bars_from(closes)


def spec(**overrides: object) -> StopBacktestSpec:
    market_values: dict[str, object] = {
        "symbol": "XAUUSD.", "point_size": Decimal("0.01"),
        "slippage_points": Decimal("1"),
        "commission_per_round_trip": Decimal("0.03"),
    }
    market_values.update(overrides)
    return StopBacktestSpec(BacktestSpec(**market_values))


def test_stop_backtest_is_deterministic_and_emits_r_outcomes() -> None:
    bars = sample_bars()
    first = run_stop_backtest(bars, spec())
    second = run_stop_backtest(bars, spec())
    assert first.content_sha256 == second.content_sha256
    assert first.input_sha256 == second.input_sha256
    assert first.trades
    assert all(t.initial_risk_price > 0 for t in first.trades)
    assert all(t.cost_r >= 0 for t in first.trades)
    assert all(t.net_r_multiple == t.gross_r_multiple - t.cost_r for t in first.trades)
    assert all(t.to_risk_outcome().r_multiple == t.gross_r_multiple for t in first.trades)


def test_atr_uses_only_closed_prefix_and_is_positive() -> None:
    bars = sample_bars()
    value = _atr_sma(bars, 60, 14)
    changed_future = list(bars)
    changed_future[-1] = MarketBar(
        symbol="XAUUSD.", timeframe=Timeframe.M5,
        time_utc=bars[-1].time_utc, open=9999, high=10000, low=9998, close=9999,
        spread_points=2,
    )
    assert _atr_sma(changed_future, 60, 14) == value
    assert value > 0


def test_atr_rejects_insufficient_history() -> None:
    with pytest.raises(BacktestError, match="insufficient"):
        _atr_sma(sample_bars(), 10, 14)


def test_stop_backtest_rejects_bad_market_spec_and_data() -> None:
    with pytest.raises(BacktestError):
        StopBacktestSpec(BacktestSpec(
            symbol="XAUUSD.", point_size=Decimal("0.01"),
            slippage_points=Decimal("0"), commission_per_round_trip=Decimal("0"),
        ), atr_period=1)
    bars = sample_bars()
    with pytest.raises(BacktestError):
        run_stop_backtest(bars[:49], spec())


def test_stop_backtest_keeps_reference_backtest_separate() -> None:
    from guardian.domain import backtest
    assert hasattr(backtest, "run_backtest")
    assert not hasattr(backtest, "run_stop_backtest")


def test_atr_true_range_includes_previous_close_gaps() -> None:
    start = datetime(2026, 1, 5, tzinfo=timezone.utc)
    values = [
        MarketBar(symbol="XAUUSD.", timeframe=Timeframe.M5,
                  time_utc=start + timedelta(minutes=5 * i),
                  open=o, high=h, low=l, close=c, spread_points=2)
        for i, (o, h, l, c) in enumerate([
            (100, 101, 99, 100),
            (100, 102, 99, 101),
            (110, 111, 109, 110),
        ])
    ]
    # At index 2, the prior-close gap makes TR=10, not the candle range=2.
    assert _atr_sma(values, 2, 2) == Decimal("6.5")


def test_atr_rejects_invalid_period_and_zero_true_range() -> None:
    bars = bars_from([100.0] * 5)
    with pytest.raises(BacktestError):
        _atr_sma(bars, 2, 0)
    flat = [
        MarketBar(symbol="XAUUSD.", timeframe=Timeframe.M5,
                  time_utc=bars[i].time_utc, open=100, high=100, low=100, close=100)
        for i in range(5)
    ]
    with pytest.raises(BacktestError, match="positive"):
        _atr_sma(flat, 2, 2)


def test_stop_spec_rejects_non_decimal_and_nonpositive_atr_multiple() -> None:
    market = BacktestSpec(
        symbol="XAUUSD.", point_size=Decimal("0.01"),
        slippage_points=Decimal("1"),
        commission_per_round_trip=Decimal("0"),
    )
    with pytest.raises(BacktestError):
        StopBacktestSpec(market, atr_multiple=Decimal("0"))
    with pytest.raises(BacktestError):
        StopBacktestSpec(market, atr_multiple=1.5)  # type: ignore[arg-type]

def test_atr_rejects_out_of_range_index() -> None:
    with pytest.raises(BacktestError, match="outside"):
        _atr_sma(bars_from([100.0] * 5), 5, 2)


def test_long_stop_gap_uses_worse_next_open_fill(monkeypatch):
    bars = bars_from([100.0] * 55)
    bars[51] = MarketBar(
        symbol="XAUUSD.", timeframe=Timeframe.M5,
        time_utc=bars[51].time_utc, open=100.0, high=101.0, low=99.5, close=100.5,
        spread_points=2,
    )
    bars[52] = MarketBar(
        symbol="XAUUSD.", timeframe=Timeframe.M5,
        time_utc=bars[52].time_utc, open=98.5, high=99.0, low=98.0, close=98.5,
        spread_points=2,
    )
    signal = Signal(
        symbol="XAUUSD.", timeframe="M5", bar_time_utc=bars[50].time_utc,
        direction=Direction.LONG, strength=Decimal("1"),
        strategy_id="ema_cross_v1", reason_code="TEST_LONG",
    )
    monkeypatch.setattr(
        "guardian.domain.backtest_stops.evaluate_ema",
        lambda *_args, **_kwargs: [signal],
    )
    market = BacktestSpec(
        symbol="XAUUSD.", point_size=Decimal("0.01"),
        slippage_points=Decimal("1"),
        commission_per_round_trip=Decimal("0"),
    )
    result = run_stop_backtest(bars, StopBacktestSpec(market, atr_period=14, atr_multiple=Decimal("0.5")))
    trade = result.trades[0]
    assert trade.exit_reason == "STOP_GAP"
    assert trade.exit_quote == Decimal("98.49")
    assert trade.net_r_multiple < Decimal("-1")


def test_short_atr_stop_triggers_on_ask_high_not_bid_high(monkeypatch):
    bars = bars_from([100.0] * 55)
    bars[51] = MarketBar(
        symbol="XAUUSD.", timeframe=Timeframe.M5,
        time_utc=bars[51].time_utc, open=100.0, high=100.5, low=99.5, close=100.0,
        spread_points=2,
    )
    bars[52] = MarketBar(
        symbol="XAUUSD.", timeframe=Timeframe.M5,
        time_utc=bars[52].time_utc, open=100.0, high=100.99, low=99.5, close=100.0,
        spread_points=2,
    )
    for index in (53, 54):
        bars[index] = MarketBar(
            symbol="XAUUSD.", timeframe=Timeframe.M5,
            time_utc=bars[index].time_utc, open=100.0, high=100.5, low=99.5, close=100.0,
            spread_points=2,
        )
    signal = Signal(
        symbol="XAUUSD.", timeframe="M5", bar_time_utc=bars[50].time_utc,
        direction=Direction.SHORT, strength=Decimal("1"),
        strategy_id="ema_cross_v1", reason_code="TEST_SHORT",
    )
    monkeypatch.setattr(
        "guardian.domain.backtest_stops.evaluate_ema",
        lambda *_args, **_kwargs: [signal],
    )
    market = BacktestSpec(
        symbol="XAUUSD.", point_size=Decimal("0.01"),
        slippage_points=Decimal("1"),
        commission_per_round_trip=Decimal("0"),
    )
    result = run_stop_backtest(
        bars,
        StopBacktestSpec(market, atr_period=14, atr_multiple=Decimal("0.5")),
    )
    trade = result.trades[0]
    assert trade.exit_reason == "STOP_INTRABAR"
    assert trade.exit_quote == Decimal("101.01")
    assert trade.net_r_multiple == Decimal("-1.02")


def test_short_atr_stop_does_not_trigger_when_ask_high_stays_below_stop(monkeypatch):
    bars = bars_from([100.0] * 55)
    bars[51] = MarketBar(
        symbol="XAUUSD.", timeframe=Timeframe.M5,
        time_utc=bars[51].time_utc, open=100.0, high=100.5, low=99.5, close=100.0,
        spread_points=2,
    )
    bars[52] = MarketBar(
        symbol="XAUUSD.", timeframe=Timeframe.M5,
        time_utc=bars[52].time_utc, open=100.0, high=100.97, low=99.5, close=100.0,
        spread_points=2,
    )
    for index in (53, 54):
        bars[index] = MarketBar(
            symbol="XAUUSD.", timeframe=Timeframe.M5,
            time_utc=bars[index].time_utc, open=100.0, high=100.5, low=99.5, close=100.0,
            spread_points=2,
        )
    signal = Signal(
        symbol="XAUUSD.", timeframe="M5", bar_time_utc=bars[50].time_utc,
        direction=Direction.SHORT, strength=Decimal("1"),
        strategy_id="ema_cross_v1", reason_code="TEST_SHORT",
    )
    monkeypatch.setattr(
        "guardian.domain.backtest_stops.evaluate_ema",
        lambda *_args, **_kwargs: [signal],
    )
    market = BacktestSpec(
        symbol="XAUUSD.", point_size=Decimal("0.01"),
        slippage_points=Decimal("1"),
        commission_per_round_trip=Decimal("0"),
    )
    result = run_stop_backtest(
        bars,
        StopBacktestSpec(market, atr_period=14, atr_multiple=Decimal("0.5")),
    )
    assert result.trades[0].exit_reason == "END_OF_DATA"
