"""Deterministic, research-only historical backtest engine (Phase 6).

This module is pure with respect to the broker and filesystem. It consumes validated
closed bars and explicit assumptions; it never creates or submits an order.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from typing import Sequence

from guardian.contracts.market import MarketBar, QualityStatus, Timeframe
from guardian.contracts.schemas import SCHEMA_VERSION
from guardian.contracts.signals import Direction, SignalError
from guardian.domain.market.quality import check_bar, validate_bars
from guardian.domain.market.session import SessionCalendar
from guardian.domain.risk import RiskError, RiskSpec, position_size
from guardian.domain.strategy import ema_cross

ZERO = Decimal("0")
ONE = Decimal("1")
TWO = Decimal("2")
STRATEGY_ID = "ema_cross_v1"


class BacktestError(ValueError):
    """Raised when a backtest cannot be completed without guessing."""


def _decimal(name: str, value: object, *, positive: bool = False, non_negative: bool = False) -> Decimal:
    if not isinstance(value, Decimal) or not value.is_finite():
        raise BacktestError(f"{name} must be a finite Decimal")
    if positive and value <= ZERO:
        raise BacktestError(f"{name} must be positive")
    if non_negative and value < ZERO:
        raise BacktestError(f"{name} must be non-negative")
    return value


def _aware_utc(name: str, value: datetime) -> datetime:
    if not isinstance(value, datetime) or value.tzinfo is None:
        raise BacktestError(f"{name} must be timezone-aware")
    try:
        offset = value.utcoffset()
    except (TypeError, ValueError, OverflowError) as exc:
        raise BacktestError(f"{name} must have a valid UTC offset") from exc
    if offset is None:
        raise BacktestError(f"{name} must have a valid UTC offset")
    return value.astimezone(timezone.utc)


def _s(value: Decimal) -> str:
    return format(value, "f")


def _dt(value: datetime) -> str:
    return value.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


@dataclass(frozen=True, slots=True)
class BacktestSpec:
    symbol: str
    timeframe: Timeframe
    as_of_utc: datetime
    source_revision: str
    initial_equity: Decimal
    risk_spec: RiskSpec
    point_size: Decimal
    stop_points: Decimal
    reward_multiple: Decimal
    spread_stress_points: Decimal
    slippage_points: Decimal
    fee_per_lot_per_side: Decimal
    strategy_id: str = STRATEGY_ID

    def __post_init__(self) -> None:
        if not isinstance(self.symbol, str) or not self.symbol.strip():
            raise BacktestError("symbol is required")
        if self.timeframe is not Timeframe.M5:
            raise BacktestError("Phase 6 v1 supports M5 only")
        if self.strategy_id != STRATEGY_ID:
            raise BacktestError(f"unsupported strategy: {self.strategy_id!r}")
        if not isinstance(self.risk_spec, RiskSpec):
            raise BacktestError("risk_spec must be the accepted RiskSpec contract")
        _aware_utc("as_of_utc", self.as_of_utc)
        if not isinstance(self.source_revision, str) or not re.fullmatch(r"(?:[0-9a-f]{40}|[0-9a-f]{64})", self.source_revision):
            raise BacktestError("source_revision must be a full 40- or 64-character hexadecimal Git commit SHA")
        _decimal("initial_equity", self.initial_equity, positive=True)
        _decimal("point_size", self.point_size, positive=True)
        _decimal("stop_points", self.stop_points, positive=True)
        _decimal("reward_multiple", self.reward_multiple, positive=True)
        _decimal("spread_stress_points", self.spread_stress_points, non_negative=True)
        _decimal("slippage_points", self.slippage_points, non_negative=True)
        _decimal("fee_per_lot_per_side", self.fee_per_lot_per_side, non_negative=True)


@dataclass(frozen=True, slots=True)
class TradeRecord:
    direction: str
    signal_time_utc: str
    entry_time_utc: str
    exit_time_utc: str
    entry_mid_price: str
    entry_fill_price: str
    exit_mid_price: str
    exit_fill_price: str
    stop_price: str
    target_price: str
    lots: str
    risk_amount: str
    gross_pnl: str
    spread_slippage_cost: str
    fees: str
    net_pnl: str
    realized_loss: str
    exit_reason: str
    exposure_bars: int

    def as_dict(self) -> dict[str, object]:
        return {
            "direction": self.direction,
            "signal_time_utc": self.signal_time_utc,
            "entry_time_utc": self.entry_time_utc,
            "exit_time_utc": self.exit_time_utc,
            "entry_mid_price": self.entry_mid_price,
            "entry_fill_price": self.entry_fill_price,
            "exit_mid_price": self.exit_mid_price,
            "exit_fill_price": self.exit_fill_price,
            "stop_price": self.stop_price,
            "target_price": self.target_price,
            "lots": self.lots,
            "risk_amount": self.risk_amount,
            "gross_pnl": self.gross_pnl,
            "spread_slippage_cost": self.spread_slippage_cost,
            "fees": self.fees,
            "net_pnl": self.net_pnl,
            "realized_loss": self.realized_loss,
            "exit_reason": self.exit_reason,
            "exposure_bars": self.exposure_bars,
        }


@dataclass(frozen=True, slots=True)
class EquityPoint:
    time_utc: str
    realized_equity: str

    def as_dict(self) -> dict[str, str]:
        return {"time_utc": self.time_utc, "realized_equity": self.realized_equity}


@dataclass(frozen=True, slots=True)
class BacktestResult:
    strategy_id: str
    symbol: str
    timeframe: str
    as_of_utc: str
    source_revision: str
    bars_count: int
    data_sha256: str
    assumptions: dict[str, str]
    trades: tuple[TradeRecord, ...]
    equity_curve: tuple[EquityPoint, ...]
    metrics: dict[str, str | int | None]
    report_sha256: str

    def as_dict(self, *, include_digest: bool = True) -> dict[str, object]:
        payload: dict[str, object] = {
            "schema_version": 1,
            "strategy_id": self.strategy_id,
            "symbol": self.symbol,
            "timeframe": self.timeframe,
            "as_of_utc": self.as_of_utc,
            "source_revision": self.source_revision,
            "bars_count": self.bars_count,
            "data_sha256": self.data_sha256,
            "assumptions": dict(self.assumptions),
            "trades": [trade.as_dict() for trade in self.trades],
            "equity_curve": [point.as_dict() for point in self.equity_curve],
            "metrics": dict(self.metrics),
        }
        if include_digest:
            payload["report_sha256"] = self.report_sha256
        return payload


@dataclass(slots=True)
class _Position:
    direction: Direction
    signal_time: datetime
    entry_bar_time: datetime
    entry_index: int
    entry_mid: Decimal
    entry_fill: Decimal
    stop_price: Decimal
    target_price: Decimal
    lots: Decimal
    risk_amount: Decimal


def _bar_digest(bars: Sequence[MarketBar]) -> str:
    lines = []
    for bar in bars:
        lines.append("|".join((
            bar.symbol, bar.timeframe.value, _dt(bar.time_utc),
            repr(bar.open), repr(bar.high), repr(bar.low), repr(bar.close),
            str(bar.tick_volume), str(bar.spread_points), repr(bar.real_volume),
            str(bar.schema_version),
        )))
    return hashlib.sha256(("\n".join(lines) + "\n").encode("utf-8")).hexdigest()


def _canonical_digest(payload: dict[str, object]) -> str:
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def _price(value: float, name: str) -> Decimal:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise BacktestError(f"{name} must be numeric OHLC")
    try:
        result = Decimal(str(value))
    except Exception as exc:
        raise BacktestError(f"{name} is invalid") from exc
    if not result.is_finite() or result <= ZERO:
        raise BacktestError(f"{name} must be finite and positive")
    return result


def _spread_points(bar: MarketBar, stress: Decimal) -> Decimal:
    if type(bar.spread_points) is not int or bar.spread_points < 0:
        raise BacktestError("bar spread_points must be a non-negative integer")
    return Decimal(bar.spread_points) + stress


def _fill_price(
    mid: Decimal, direction: Direction, *, entry: bool, spread_points: Decimal,
    point_size: Decimal, slippage_points: Decimal,
) -> Decimal:
    # Positive adjustment means a buy; negative means a sell.
    buy = (direction is Direction.LONG and entry) or (direction is Direction.SHORT and not entry)
    adjustment = (spread_points / TWO + slippage_points) * point_size
    return mid + adjustment if buy else mid - adjustment


def _close_position(
    position: _Position, bar: MarketBar, exit_mid: Decimal, reason: str,
    exposure_bars: int, spec: BacktestSpec,
) -> tuple[TradeRecord, Decimal]:
    spread = _spread_points(bar, spec.spread_stress_points)
    exit_fill = _fill_price(
        exit_mid, position.direction, entry=False, spread_points=spread,
        point_size=spec.point_size, slippage_points=spec.slippage_points,
    )
    sign = ONE if position.direction is Direction.LONG else Decimal("-1")
    value = spec.risk_spec.value_per_point_lot
    gross = sign * (exit_mid - position.entry_mid) / spec.point_size * value * position.lots
    price_pnl = sign * (exit_fill - position.entry_fill) / spec.point_size * value * position.lots
    costs = gross - price_pnl
    fees = spec.fee_per_lot_per_side * position.lots * TWO
    net = price_pnl - fees
    trade = TradeRecord(
        direction=position.direction.value,
        signal_time_utc=_dt(position.signal_time),
        entry_time_utc=_dt(position.entry_bar_time),
        exit_time_utc=_dt(bar.time_utc),
        entry_mid_price=_s(position.entry_mid),
        entry_fill_price=_s(position.entry_fill),
        exit_mid_price=_s(exit_mid),
        exit_fill_price=_s(exit_fill),
        stop_price=_s(position.stop_price),
        target_price=_s(position.target_price),
        lots=_s(position.lots),
        risk_amount=_s(position.risk_amount),
        gross_pnl=_s(gross),
        spread_slippage_cost=_s(costs),
        fees=_s(fees),
        net_pnl=_s(net),
        realized_loss=_s(max(ZERO, -net)),
        exit_reason=reason,
        exposure_bars=exposure_bars,
    )
    return trade, net


def _gap_hit(position: _Position, bar: MarketBar) -> tuple[Decimal, str] | None:
    opening = _price(bar.open, "open")
    if position.direction is Direction.LONG:
        if opening <= position.stop_price:
            return opening, "STOP_GAP"
        if opening >= position.target_price:
            return position.target_price, "TAKE_PROFIT"
    else:
        if opening >= position.stop_price:
            return opening, "STOP_GAP"
        if opening <= position.target_price:
            return position.target_price, "TAKE_PROFIT"
    return None


def _intrabar_hit(position: _Position, bar: MarketBar) -> tuple[Decimal, str] | None:
    high = _price(bar.high, "high")
    low = _price(bar.low, "low")
    if position.direction is Direction.LONG:
        stop_hit, target_hit = low <= position.stop_price, high >= position.target_price
    else:
        stop_hit, target_hit = high >= position.stop_price, low <= position.target_price
    if stop_hit:
        return position.stop_price, "STOP_LOSS"
    if target_hit:
        return position.target_price, "TAKE_PROFIT"
    return None


def _levels_hit(position: _Position, bar: MarketBar) -> tuple[Decimal, str] | None:
    # Gap handling is checked before intrabar range; stop wins when both levels
    # are touched within the same bar.
    return _gap_hit(position, bar) or _intrabar_hit(position, bar)


def run_backtest(bars: Sequence[MarketBar], spec: BacktestSpec) -> BacktestResult:
    """Run one deterministic EMA-cross simulation over a strict closed-bar series."""
    if not isinstance(spec, BacktestSpec):
        raise BacktestError("spec must be a BacktestSpec")
    if isinstance(bars, (str, bytes)) or not isinstance(bars, Sequence) or not bars:
        raise BacktestError("bars must be a non-empty sequence")
    series = list(bars)
    if any(not isinstance(bar, MarketBar) for bar in series):
        raise BacktestError("every input must be a MarketBar")
    if len(series) < ema_cross.SLOW:
        raise BacktestError(f"insufficient bars: need {ema_cross.SLOW}, got {len(series)}")

    previous: datetime | None = None
    for index, bar in enumerate(series):
        if bar.symbol != spec.symbol or bar.timeframe is not spec.timeframe:
            raise BacktestError("all bars must match the configured symbol and timeframe")
        stamp = _aware_utc("bar.time_utc", bar.time_utc)
        if previous is not None and stamp <= previous:
            raise BacktestError("duplicate or reversed bar timestamps are forbidden")
        previous = stamp
        if stamp + timedelta(minutes=bar.timeframe.minutes) > _aware_utc("as_of_utc", spec.as_of_utc):
            raise BacktestError(f"forming bar at index {index} is forbidden")
        for field_name in ("open", "high", "low", "close"):
            _price(getattr(bar, field_name), field_name)
        if check_bar(bar) is not None:
            raise BacktestError(f"invalid OHLC at index {index}: {check_bar(bar)}")
        if type(bar.tick_volume) is not int or bar.tick_volume < 0:
            raise BacktestError(f"invalid tick_volume at index {index}")
        if isinstance(bar.real_volume, bool) or not isinstance(bar.real_volume, (int, float)):
            raise BacktestError(f"invalid real_volume at index {index}")
        if not math.isfinite(float(bar.real_volume)) or bar.real_volume < 0:
            raise BacktestError(f"invalid real_volume at index {index}")
        if type(bar.schema_version) is not int or bar.schema_version != SCHEMA_VERSION:
            raise BacktestError(f"unsupported schema_version at index {index}")
        _spread_points(bar, spec.spread_stress_points)

    last_close = series[-1].time_utc + timedelta(minutes=spec.timeframe.minutes)
    if _aware_utc("as_of_utc", spec.as_of_utc) < last_close:
        raise BacktestError("as_of_utc precedes the final bar close")

    calendar = SessionCalendar()
    for index, bar in enumerate(series):
        midpoint = bar.time_utc + timedelta(minutes=bar.timeframe.minutes / 2)
        if not calendar.is_open(midpoint):
            raise BacktestError(f"bar falls outside the declared market session at index {index}")
    quality = validate_bars(
        series, calendar=calendar, now_utc=last_close,
        gap_tolerance_bars=0, stale_after_bars=2,
    )
    if quality.status is not QualityStatus.OK:
        raise BacktestError("bar quality is not OK: " + ";".join(quality.reasons))

    try:
        signals = ema_cross.evaluate(series, strategy_id=spec.strategy_id, now=_aware_utc("as_of_utc", spec.as_of_utc))
    except (SignalError, ValueError, ArithmeticError) as exc:
        raise BacktestError(f"strategy evaluation failed: {exc}") from exc
    signal_by_time = {signal.bar_time_utc: signal for signal in signals}

    equity = spec.initial_equity
    peak = equity
    max_drawdown = ZERO
    trades: list[TradeRecord] = []
    curve: list[EquityPoint] = [EquityPoint(_dt(series[0].time_utc), _s(equity))]
    position: _Position | None = None

    for index, bar in enumerate(series):
        was_open = position is not None
        previous_signal = signal_by_time.get(series[index - 1].time_utc) if index > 0 else None
        closed_this_bar = False

        if position is not None:
            # At the bar open, an adverse stop gap has priority. Otherwise an
            # already-known opposite signal exits at that open before intrabar
            # high/low information is consumed.
            hit = _gap_hit(position, bar)
            if hit is None and previous_signal is not None and previous_signal.direction not in (Direction.FLAT, position.direction):
                hit = (_price(bar.open, "open"), "OPPOSITE_SIGNAL")
            if hit is None:
                hit = _intrabar_hit(position, bar)
            if hit is not None:
                trade, pnl = _close_position(position, bar, hit[0], hit[1], index - position.entry_index + 1, spec)
                trades.append(trade)
                equity += pnl
                position = None
                closed_this_bar = True

        if position is None and not was_open and not closed_this_bar and previous_signal is not None:
            if previous_signal.direction in (Direction.LONG, Direction.SHORT):
                try:
                    lots = position_size(equity, spec.stop_points, spec.risk_spec)
                except RiskError as exc:
                    raise BacktestError(f"risk sizing refused the trade: {exc}") from exc
                mid = _price(bar.open, "open")
                spread = _spread_points(bar, spec.spread_stress_points)
                fill = _fill_price(
                    mid, previous_signal.direction, entry=True, spread_points=spread,
                    point_size=spec.point_size, slippage_points=spec.slippage_points,
                )
                risk_amount = equity * spec.risk_spec.risk_fraction
                if previous_signal.direction is Direction.LONG:
                    stop_price = fill - spec.stop_points * spec.point_size
                    target_price = fill + spec.stop_points * spec.reward_multiple * spec.point_size
                else:
                    stop_price = fill + spec.stop_points * spec.point_size
                    target_price = fill - spec.stop_points * spec.reward_multiple * spec.point_size
                if stop_price <= ZERO or target_price <= ZERO:
                    raise BacktestError("configured stop/target produces a non-positive price")
                position = _Position(
                    direction=previous_signal.direction,
                    signal_time=previous_signal.bar_time_utc,
                    entry_bar_time=bar.time_utc,
                    entry_index=index,
                    entry_mid=mid,
                    entry_fill=fill,
                    stop_price=stop_price,
                    target_price=target_price,
                    lots=lots,
                    risk_amount=risk_amount,
                )
                hit = _levels_hit(position, bar)
                if hit is not None:
                    trade, pnl = _close_position(position, bar, hit[0], hit[1], 1, spec)
                    trades.append(trade)
                    equity += pnl
                    position = None

        if position is not None and index == len(series) - 1:
            trade, pnl = _close_position(
                position, bar, _price(bar.close, "close"), "END_OF_DATA",
                index - position.entry_index + 1, spec,
            )
            trades.append(trade)
            equity += pnl
            position = None

        if equity > peak:
            peak = equity
        if peak > ZERO:
            drawdown = (peak - equity) / peak
            if drawdown > max_drawdown:
                max_drawdown = drawdown
        curve.append(EquityPoint(_dt(bar.time_utc + timedelta(minutes=spec.timeframe.minutes)), _s(equity)))

    wins = [Decimal(trade.net_pnl) for trade in trades if Decimal(trade.net_pnl) > ZERO]
    losses = [Decimal(trade.net_pnl) for trade in trades if Decimal(trade.net_pnl) < ZERO]
    net_profit = equity - spec.initial_equity
    gross_profit = sum(wins, ZERO)
    gross_loss = abs(sum(losses, ZERO))
    profit_factor = _s(gross_profit / gross_loss) if gross_loss else None
    metrics: dict[str, str | int | None] = {
        "trade_count": len(trades),
        "wins": len(wins),
        "losses": len(losses),
        "breakeven": len(trades) - len(wins) - len(losses),
        "win_rate": _s(Decimal(len(wins)) / Decimal(len(trades))) if trades else "0",
        "initial_equity": _s(spec.initial_equity),
        "final_equity": _s(equity),
        "net_profit": _s(net_profit),
        "return_fraction": _s(net_profit / spec.initial_equity),
        "gross_profit_after_costs": _s(gross_profit),
        "gross_loss_after_costs": _s(gross_loss),
        "total_realized_loss": _s(gross_loss),
        "max_trade_realized_loss": _s(max((Decimal(t.realized_loss) for t in trades), default=ZERO)),
        "profit_factor": profit_factor,
        "max_realized_drawdown_fraction": _s(max_drawdown),
        "exposure_bars": sum(trade.exposure_bars for trade in trades),
        "exposure_fraction": _s(Decimal(sum(t.exposure_bars for t in trades)) / Decimal(len(series))),
    }
    assumptions = {
        "strategy_id": spec.strategy_id,
        "strategy_version": ema_cross.SPEC.version,
        "execution": "signal_on_bar_close_entry_next_available_bar_open",
        "max_open_positions": "1",
        "same_bar_reversal": "false",
        "point_size": _s(spec.point_size),
        "stop_points": _s(spec.stop_points),
        "reward_multiple": _s(spec.reward_multiple),
        "spread_stress_points": _s(spec.spread_stress_points),
        "slippage_points": _s(spec.slippage_points),
        "fee_per_lot_per_side": _s(spec.fee_per_lot_per_side),
        "spread_source": "observed_bar_spread_plus_explicit_stress",
        "spread_and_slippage": "half_spread_plus_slippage_adverse_on_each_side",
        "stop_target_collision": "stop_first",
        "gap_stop_fill": "bar_open",
        "gap_target_fill": "target_level_no_favorable_gap_improvement",
        "equity_curve": "realized_equity_by_bar",
        "drawdown": "realized_equity_drawdown",
        "sizing_equity": "synthetic_initial_equity_plus_realized_pnl",
        "initial_equity": _s(spec.initial_equity),
        "risk_fraction": _s(spec.risk_spec.risk_fraction),
        "value_per_point_lot": _s(spec.risk_spec.value_per_point_lot),
        "lot_step": _s(spec.risk_spec.lot_step),
        "min_lot": _s(spec.risk_spec.min_lot),
        "max_lot": _s(spec.risk_spec.max_lot),
        "account_data": "not_accessed",
    }
    payload: dict[str, object] = {
        "schema_version": 1,
        "strategy_id": spec.strategy_id,
        "symbol": spec.symbol,
        "timeframe": spec.timeframe.value,
        "as_of_utc": _dt(spec.as_of_utc),
        "source_revision": spec.source_revision,
        "bars_count": len(series),
        "data_sha256": _bar_digest(series),
        "assumptions": assumptions,
        "trades": [trade.as_dict() for trade in trades],
        "equity_curve": [point.as_dict() for point in curve],
        "metrics": metrics,
    }
    digest = _canonical_digest(payload)
    return BacktestResult(
        strategy_id=spec.strategy_id,
        symbol=spec.symbol,
        timeframe=spec.timeframe.value,
        as_of_utc=_dt(spec.as_of_utc),
        source_revision=spec.source_revision,
        bars_count=len(series),
        data_sha256=_bar_digest(series),
        assumptions=assumptions,
        trades=tuple(trades),
        equity_curve=tuple(curve),
        metrics=metrics,
        report_sha256=digest,
    )


def render_markdown_report(result: BacktestResult) -> str:
    """Stable Markdown view of a result; no generated-at timestamp."""
    lines = [
        "# Guardian Phase 6 Backtest Report",
        "",
        f"- Strategy: {result.strategy_id}",
        f"- Symbol/timeframe: {result.symbol} / {result.timeframe}",
        f"- As of (UTC): {result.as_of_utc}",
        f"- Source revision: {result.source_revision}",
        f"- Bars: {result.bars_count}",
        f"- Data SHA-256: {result.data_sha256}",
        f"- Report SHA-256: {result.report_sha256}",
        "",
        "## Assumptions",
        "",
    ]
    lines.extend(f"- {key}: {value}" for key, value in sorted(result.assumptions.items()))
    lines.extend(["", "## Metrics", ""])
    lines.extend(f"- {key}: {value}" for key, value in sorted(result.metrics.items()))
    lines.extend(["", "## Trade ledger", "", "| # | Direction | Entry UTC | Exit UTC | Lots | Net PnL | Exit |", "|---:|---|---|---|---:|---:|---|"])
    for index, trade in enumerate(result.trades, 1):
        lines.append(
            f"| {index} | {trade.direction} | {trade.entry_time_utc} | {trade.exit_time_utc} | "
            f"{trade.lots} | {trade.net_pnl} | {trade.exit_reason} |"
        )
    lines.append("")
    return "\n".join(lines)
