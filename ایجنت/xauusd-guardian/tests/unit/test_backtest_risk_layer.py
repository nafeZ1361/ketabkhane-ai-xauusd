"""Tests for the risk, currency and resampling layers of the backtester.

The original engine had no stop, no intrabar fill and no M1 ingestion; these
tests pin the behaviour that closed those gaps. They are additive: the legacy
signal-only path is still covered by ``test_backtest.py`` and must keep passing
unchanged, which is the proof that the new layer is opt-in.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest

from guardian.contracts.market import MarketBar, Timeframe
from guardian.domain.backtest import (
    BacktestError,
    BacktestSpec,
    atr,
    resample_m1_to_m5,
    run_backtest,
    validate_m5_alignment,
)

SYMBOL = "XAUUSD."
START = datetime(2026, 1, 5, tzinfo=timezone.utc)


def m5(closes: list[float] | None = None, *, spread: int = 2) -> list[MarketBar]:
    if closes is None:
        closes = (
            [float(150 - i) for i in range(50)]
            + [float(102 + i) for i in range(40)]
            + [float(141 - i) for i in range(40)]
            + [float(102 + i) for i in range(40)]
        )
    bars = []
    for index, close in enumerate(closes):
        bars.append(
            MarketBar(
                symbol=SYMBOL,
                timeframe=Timeframe.M5,
                time_utc=START + timedelta(minutes=5 * index),
                open=close,
                high=close + 1.0,
                low=close - 1.0,
                close=close,
                tick_volume=10,
                spread_points=spread,
                real_volume=0.0,
            )
        )
    return bars


def m1(count: int, *, start_minute: int = 0, base: float = 2000.0) -> list[MarketBar]:
    bars = []
    for index in range(count):
        price = base + index
        bars.append(
            MarketBar(
                symbol=SYMBOL,
                timeframe=Timeframe.M1,
                time_utc=START + timedelta(minutes=start_minute + index),
                open=price,
                high=price + 0.5,
                low=price - 0.5,
                close=price + 0.25,
                tick_volume=3,
                spread_points=10 + index,
                real_volume=1.0,
            )
        )
    return bars


def spec(**overrides: object) -> BacktestSpec:
    values: dict[str, object] = {
        "symbol": SYMBOL,
        "point_size": Decimal("0.01"),
        "slippage_points": Decimal("1"),
        "commission_per_round_trip": Decimal("0.03"),
    }
    values.update(overrides)
    return BacktestSpec(**values)  # type: ignore[arg-type]


# --- resampling -----------------------------------------------------------


def test_resampler_aligns_to_clock_not_to_first_bar() -> None:
    bars = m1(13, start_minute=2)
    output, report = resample_m1_to_m5(bars)
    assert [bar.time_utc.minute for bar in output] == [0, 5, 10]
    assert report.source_bars == 13
    assert report.output_bars == 3
    assert report.partial_buckets == 1
    assert report.gap_buckets == 0
    assert output[0].time_utc == START
    assert output[0].open == Decimal("2000")  # first open of the bucket
    assert output[0].close == Decimal("2002.25")  # last close of the bucket
    assert output[1].open == Decimal("2003")


def test_resampler_aggregates_range_volume_and_spread() -> None:
    bars = m1(5)
    output, _report = resample_m1_to_m5(bars)
    assert len(output) == 1
    bar = output[0]
    assert bar.high == max(item.high for item in bars)
    assert bar.low == min(item.low for item in bars)
    assert bar.tick_volume == sum(item.tick_volume for item in bars)
    assert bar.real_volume == Decimal("5.0")
    # conservative: the widest spread in the bucket, not the mean
    assert bar.spread_points == max(item.spread_points for item in bars)


def test_resampler_counts_missing_buckets_as_gaps() -> None:
    first = m1(5)
    second = m1(5, start_minute=15)
    output, report = resample_m1_to_m5(first + second)
    assert report.output_bars == 2
    assert report.gap_buckets == 2  # 00:05 and 00:10 are absent


def test_resampler_rejects_non_m1_and_disorder() -> None:
    with pytest.raises(BacktestError):
        resample_m1_to_m5(m5()[:5])
    bars = m1(3)
    with pytest.raises(BacktestError):
        resample_m1_to_m5(list(reversed(bars)))
    with pytest.raises(BacktestError):
        resample_m1_to_m5([])


def test_alignment_validator_reports_unaligned_and_uneven_spacing() -> None:
    assert validate_m5_alignment(m5()) == []
    unaligned = m5()[:3]
    unaligned[0] = MarketBar(
        symbol=SYMBOL,
        timeframe=Timeframe.M5,
        time_utc=START + timedelta(minutes=2),
        open=1,
        high=2,
        low=0.5,
        close=1.5,
        tick_volume=1,
        spread_points=1,
        real_volume=0,
    )
    problems = validate_m5_alignment(unaligned)
    assert problems and "not aligned" in problems[0]


# --- ATR ------------------------------------------------------------------


def test_atr_is_wilder_and_has_no_lookahead() -> None:
    bars = m5([100.0] * 20)
    values = atr(bars, 5)
    assert len(values) == 20
    assert values[:5] == [None] * 5
    # every true range is 2.0 (high-low), so the average is 2.0 throughout
    assert values[5] == Decimal("2.0")
    assert values[-1] == Decimal("2.0")


def test_atr_uses_previous_close_when_a_gap_widens_the_range() -> None:
    closes = [100.0] * 6 + [110.0]
    bars = m5(closes)
    values = atr(bars, 3)
    # last true range is max(high-low, |high-prev_close|, |low-prev_close|) = 11
    assert values is not None
    assert values[6] is not None and values[6] > Decimal("2")


def test_atr_rejects_bad_period() -> None:
    with pytest.raises(BacktestError):
        atr(m5(), 1)
    with pytest.raises(BacktestError):
        atr(m5(), True)  # type: ignore[arg-type]


# --- stop loss and take profit -------------------------------------------


def test_stop_loss_uses_the_bar_range_and_reports_the_level() -> None:
    bars = m5()
    stops = spec(stop_atr_period=5, stop_atr_multiple=Decimal("0.2"), take_profit_atr_multiple=Decimal("50"))
    result = run_backtest(bars, stops)
    assert result.trades, "expected at least one trade"
    stopped = [trade for trade in result.trades if trade.exit_reason == "STOP_LOSS"]
    assert stopped, "a 0.2*ATR stop inside a 2.0 range must be hit"
    trade = stopped[0]
    assert trade.stop_price is not None
    assert trade.bars_held >= 0
    # exit is the stop level less slippage (1 point * 0.01), unless it gapped
    assert trade.exit_price <= trade.stop_price
    assert trade.net_pnl_price_units < Decimal("0")


def test_stop_and_target_levels_derive_from_the_signal_bar_only() -> None:
    bars = m5()
    stops = spec(stop_atr_period=5, stop_atr_multiple=Decimal("2"), take_profit_atr_multiple=Decimal("3"))
    result = run_backtest(bars, stops)
    values = atr(bars, 5)
    for trade in result.trades:
        if trade.stop_price is None:
            continue
        # locate the signal bar: the entry fills on the next bar's open
        entry_index = next(
            index for index, bar in enumerate(bars) if bar.time_utc == trade.entry_time_utc
        )
        signal_index = entry_index - 1
        distance = values[signal_index] * Decimal("2")
        signal_bid_close = Decimal(str(bars[signal_index].close))
        expected = (
            signal_bid_close - distance
            if trade.side.value == "LONG"
            else signal_bid_close
            + Decimal(bars[signal_index].spread_points) * Decimal("0.01")
            + distance
        )
        assert trade.stop_price == expected


def test_target_can_close_a_trade_in_profit() -> None:
    bars = m5()
    targets = spec(
        stop_atr_period=5,
        stop_atr_multiple=Decimal("5"),
        take_profit_atr_multiple=Decimal("0.1"),
    )
    result = run_backtest(bars, targets)
    taken = [trade for trade in result.trades if trade.exit_reason == "TAKE_PROFIT"]
    assert taken, "a 0.2*ATR target inside a 2.0 range must be reached"
    assert taken[0].take_profit_price is not None


def test_stops_are_opt_in_and_leave_the_legacy_path_untouched() -> None:
    bars = m5()
    legacy = run_backtest(bars, spec())
    assert all(trade.exit_reason in {"OPPOSITE_SIGNAL", "END_OF_DATA"} for trade in legacy.trades)
    assert all(trade.stop_price is None for trade in legacy.trades)


def test_stop_configuration_must_be_complete() -> None:
    with pytest.raises(BacktestError):
        spec(stop_atr_period=5, stop_atr_multiple=Decimal("1"))
    with pytest.raises(BacktestError):
        spec(stop_atr_period=1, stop_atr_multiple=Decimal("1"), take_profit_atr_multiple=Decimal("1"))
    with pytest.raises(BacktestError):
        spec(stop_atr_period=5, stop_atr_multiple=Decimal("0"), take_profit_atr_multiple=Decimal("1"))


# --- USD layer ------------------------------------------------------------


def test_contract_size_converts_price_units_to_usd() -> None:
    bars = m5()
    plain = run_backtest(bars, spec())
    usd = run_backtest(bars, spec(contract_size=Decimal("100"), lots=Decimal("1")))
    assert plain.net_pnl_usd is None
    assert usd.net_pnl_usd is not None
    assert usd.net_pnl_usd == plain.net_pnl_price_units * Decimal("100")
    for trade in usd.trades:
        assert trade.net_pnl_usd == trade.net_pnl_price_units * Decimal("100")


def test_lots_scale_the_usd_result_and_must_be_positive() -> None:
    bars = m5()
    one = run_backtest(bars, spec(contract_size=Decimal("100"), lots=Decimal("1")))
    half = run_backtest(bars, spec(contract_size=Decimal("100"), lots=Decimal("0.5")))
    assert one.net_pnl_usd is not None and half.net_pnl_usd is not None
    assert half.net_pnl_usd == one.net_pnl_usd * Decimal("0.5")
    with pytest.raises(BacktestError):
        spec(lots=Decimal("0"))


def test_risk_layer_is_deterministic() -> None:
    stops = spec(
        stop_atr_period=5,
        stop_atr_multiple=Decimal("0.5"),
        take_profit_atr_multiple=Decimal("1.5"),
        contract_size=Decimal("100"),
    )
    first = run_backtest(m5(), stops)
    second = run_backtest(m5(), stops)
    assert first.content_sha256 == second.content_sha256
    assert first.as_dict()["metrics"]["net_pnl_usd"] == second.as_dict()["metrics"]["net_pnl_usd"]


def test_result_documents_the_risk_and_currency_layers() -> None:
    stops = spec(
        stop_atr_period=5,
        stop_atr_multiple=Decimal("0.5"),
        take_profit_atr_multiple=Decimal("1.5"),
        contract_size=Decimal("100"),
    )
    result = run_backtest(m5(), stops)
    with_levels = [trade.as_dict() for trade in result.trades if trade.stop_price is not None]
    assert with_levels, "the risk layer must record its stop and target on every trade"
    assert "stop_price" in with_levels[0]
    assert "take_profit_price" in with_levels[0]
    assert "net_pnl_usd" in with_levels[0]
    assert "bars_held" in with_levels[0]
    assert result.as_dict()["metrics"]["net_pnl_usd"] is not None

    legacy = run_backtest(m5(), spec())
    assert "net_pnl_usd" not in legacy.as_dict()["metrics"]
    assert "stop_price" not in legacy.trades[0].as_dict()
