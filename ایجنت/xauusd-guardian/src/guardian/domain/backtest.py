"""Deterministic offline backtest for the accepted EMA 20/50 M5 reference strategy.

The engine consumes caller-supplied historical bars only. OHLC values are BID
prices, matching Mt5MarketAdapter.rates(); spread, slippage and commission are
explicit inputs. No broker, account, order, network or persistence access.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from typing import Mapping, Sequence

from guardian.contracts.market import MarketBar, Timeframe
from guardian.contracts.signals import Direction, SignalError
from guardian.domain.strategy.ema_cross import SPEC as EMA_SPEC, evaluate as evaluate_ema

ZERO = Decimal("0")
ONE = Decimal("1")
M5 = Timeframe.M5


class BacktestError(ValueError):
    """Raised when historical input or a backtest specification is unsafe."""


def _decimal(name: str, value: object) -> Decimal:
    if not isinstance(value, Decimal):
        raise BacktestError(f"{name} must be Decimal")
    if not value.is_finite():
        raise BacktestError(f"{name} must be finite")
    return value


def _price(name: str, value: object) -> Decimal:
    if isinstance(value, bool) or not isinstance(value, (int, float, Decimal)):
        raise BacktestError(f"{name} must be numeric")
    try:
        result = Decimal(str(value))
    except Exception as exc:
        raise BacktestError(f"{name} is invalid") from exc
    if not result.is_finite() or result <= ZERO:
        raise BacktestError(f"{name} must be positive and finite")
    return result


@dataclass(frozen=True, slots=True)
class BacktestSpec:
    """All non-market assumptions required to reproduce one simulation."""

    symbol: str
    point_size: Decimal
    slippage_points: Decimal
    commission_per_round_trip: Decimal
    strategy_id: str = EMA_SPEC.id
    strategy_version: str = EMA_SPEC.version
    timeframe: Timeframe = M5

    def __post_init__(self) -> None:
        if not isinstance(self.symbol, str) or not self.symbol.strip():
            raise BacktestError("symbol is required")
        if self.strategy_id != EMA_SPEC.id or self.strategy_version != EMA_SPEC.version:
            raise BacktestError("only the registered ema_cross_v1 strategy is supported")
        if self.timeframe is not M5:
            raise BacktestError("only M5 bars are supported")
        _decimal("point_size", self.point_size)
        _decimal("slippage_points", self.slippage_points)
        _decimal("commission_per_round_trip", self.commission_per_round_trip)
        if self.point_size <= ZERO:
            raise BacktestError("point_size must be positive")
        if self.slippage_points < ZERO:
            raise BacktestError("slippage_points must be non-negative")
        if self.commission_per_round_trip < ZERO:
            raise BacktestError("commission_per_round_trip must be non-negative")


@dataclass(frozen=True, slots=True)
class BacktestTrade:
    side: Direction
    entry_time_utc: datetime
    exit_time_utc: datetime
    entry_price: Decimal
    exit_price: Decimal
    gross_pnl_price_units: Decimal
    commission_price_units: Decimal
    net_pnl_price_units: Decimal
    exit_reason: str

    def as_dict(self) -> dict[str, str]:
        return {
            "side": self.side.value,
            "entry_time_utc": self.entry_time_utc.astimezone(timezone.utc).isoformat(),
            "exit_time_utc": self.exit_time_utc.astimezone(timezone.utc).isoformat(),
            "entry_price": format(self.entry_price, "f"),
            "exit_price": format(self.exit_price, "f"),
            "gross_pnl_price_units": format(self.gross_pnl_price_units, "f"),
            "commission_price_units": format(self.commission_price_units, "f"),
            "net_pnl_price_units": format(self.net_pnl_price_units, "f"),
            "exit_reason": self.exit_reason,
        }


@dataclass(frozen=True, slots=True)
class BacktestResult:
    symbol: str
    strategy_id: str
    strategy_version: str
    timeframe: str
    bars_seen: int
    signals_seen: int
    trades: tuple[BacktestTrade, ...]
    input_sha256: str
    gross_pnl_price_units: Decimal
    net_pnl_price_units: Decimal
    wins: int
    losses: int
    breakeven: int
    win_rate: Decimal
    expectancy_price_units: Decimal
    profit_factor: Decimal | None
    max_drawdown_price_units: Decimal
    content_sha256: str

    def as_dict(self) -> dict[str, object]:
        return {
            "symbol": self.symbol,
            "strategy": {"id": self.strategy_id, "version": self.strategy_version},
            "timeframe": self.timeframe,
            "bars_seen": self.bars_seen,
            "signals_seen": self.signals_seen,
            "trades": [trade.as_dict() for trade in self.trades],
            "metrics": {
                "gross_pnl_price_units": format(self.gross_pnl_price_units, "f"),
                "net_pnl_price_units": format(self.net_pnl_price_units, "f"),
                "trade_count": len(self.trades),
                "wins": self.wins,
                "losses": self.losses,
                "breakeven": self.breakeven,
                "win_rate": format(self.win_rate, "f"),
                "expectancy_price_units": format(self.expectancy_price_units, "f"),
                "profit_factor": None if self.profit_factor is None else format(self.profit_factor, "f"),
                "max_drawdown_price_units": format(self.max_drawdown_price_units, "f"),
            },
            "input_sha256": self.input_sha256,
            "content_sha256": self.content_sha256,
            "units_notice": (
                "P&L, expectancy and drawdown are raw price units per one abstract unit; "
                "they are not account-currency profit, percentage returns or R-multiples."
            ),
        }


def _bar_values(bar: MarketBar, index: int, spec: BacktestSpec) -> tuple[Decimal, Decimal, Decimal, Decimal]:
    if not isinstance(bar, MarketBar):
        raise BacktestError(f"bars[{index}] must be MarketBar")
    if bar.symbol != spec.symbol:
        raise BacktestError(f"bars[{index}] symbol mismatch")
    if bar.timeframe is not M5:
        raise BacktestError(f"bars[{index}] timeframe must be M5")
    moment = bar.time_utc
    if not isinstance(moment, datetime) or moment.tzinfo is None or moment.utcoffset() is None:
        raise BacktestError(f"bars[{index}] timestamp must be timezone-aware")
    if isinstance(bar.spread_points, bool) or not isinstance(bar.spread_points, int) or bar.spread_points < 0:
        raise BacktestError(f"bars[{index}] spread_points must be a non-negative integer")
    if isinstance(bar.tick_volume, bool) or not isinstance(bar.tick_volume, int) or bar.tick_volume < 0:
        raise BacktestError(f"bars[{index}] tick_volume must be a non-negative integer")
    try:
        real_volume = Decimal(str(bar.real_volume))
    except Exception as exc:
        raise BacktestError(f"bars[{index}] real_volume is invalid") from exc
    if not real_volume.is_finite() or real_volume < ZERO:
        raise BacktestError(f"bars[{index}] real_volume must be finite and non-negative")
    opening = _price(f"bars[{index}].open", bar.open)
    high = _price(f"bars[{index}].high", bar.high)
    low = _price(f"bars[{index}].low", bar.low)
    close = _price(f"bars[{index}].close", bar.close)
    if high < max(opening, close, low) or low > min(opening, close, high):
        raise BacktestError(f"bars[{index}] OHLC relationship is invalid")
    return opening, high, low, close


def _canonical_bars(bars: Sequence[MarketBar], spec: BacktestSpec) -> tuple[list[dict[str, str]], str]:
    if isinstance(bars, (str, bytes)) or not isinstance(bars, Sequence):
        raise BacktestError("bars must be an ordered sequence")
    if len(bars) < EMA_SPEC.warmup_bars:
        raise BacktestError(f"insufficient bars: need {EMA_SPEC.warmup_bars}, got {len(bars)}")
    canonical: list[dict[str, str]] = []
    previous: datetime | None = None
    for index, bar in enumerate(bars):
        opening, high, low, close = _bar_values(bar, index, spec)
        moment = bar.time_utc.astimezone(timezone.utc)
        if previous is not None and moment <= previous:
            raise BacktestError("bars must be strictly increasing; sorting is forbidden")
        previous = moment
        canonical.append({
            "symbol": bar.symbol,
            "timeframe": bar.timeframe.value,
            "time_utc": moment.isoformat(),
            "open": format(opening, "f"),
            "high": format(high, "f"),
            "low": format(low, "f"),
            "close": format(close, "f"),
            "spread_points": str(bar.spread_points),
            "tick_volume": str(bar.tick_volume),
            "real_volume": format(Decimal(str(bar.real_volume)), "f"),
        })
    raw = json.dumps(canonical, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return canonical, hashlib.sha256(raw).hexdigest()


def canonical_digest(payload: Mapping[str, object]) -> str:
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def run_backtest(bars: Sequence[MarketBar], spec: BacktestSpec) -> BacktestResult:
    """Run one sequential, next-bar-fill simulation over closed historical M5 bars."""
    if not isinstance(spec, BacktestSpec):
        raise BacktestError("spec must be BacktestSpec")
    canonical_bars, input_digest = _canonical_bars(bars, spec)
    moment = bars[-1].time_utc.astimezone(timezone.utc) + timedelta(minutes=M5.minutes)
    try:
        signals = evaluate_ema(bars, strategy_id=spec.strategy_id, now=moment)
    except SignalError as exc:
        raise BacktestError(f"strategy rejected historical bars: {exc}") from exc
    signal_by_time = {signal.bar_time_utc.astimezone(timezone.utc): signal.direction for signal in signals}

    trades: list[BacktestTrade] = []
    position: dict[str, object] | None = None
    slippage = spec.slippage_points * spec.point_size

    def bid_price(bar: MarketBar, field: str) -> Decimal:
        return _price(f"{field}", getattr(bar, field))

    def buy_fill(bar: MarketBar, field: str) -> Decimal:
        result = bid_price(bar, field) + Decimal(bar.spread_points) * spec.point_size + slippage
        if result <= ZERO:
            raise BacktestError("buy fill must be positive")
        return result

    def sell_fill(bar: MarketBar, field: str) -> Decimal:
        result = bid_price(bar, field) - slippage
        if result <= ZERO:
            raise BacktestError("slippage would produce a non-positive sell fill")
        return result

    def close_position(bar: MarketBar, field: str, reason: str) -> None:
        nonlocal position
        if position is None:
            return
        side = position["side"]
        exit_price = sell_fill(bar, field) if side is Direction.LONG else buy_fill(bar, field)
        entry_price = position["entry_price"]
        gross = exit_price - entry_price if side is Direction.LONG else entry_price - exit_price
        commission = spec.commission_per_round_trip
        trades.append(BacktestTrade(
            side=side,
            entry_time_utc=position["entry_time_utc"],
            exit_time_utc=bar.time_utc.astimezone(timezone.utc) + (timedelta(minutes=M5.minutes) if field == "close" else timedelta(0)),
            entry_price=entry_price,
            exit_price=exit_price,
            gross_pnl_price_units=gross,
            commission_price_units=commission,
            net_pnl_price_units=gross - commission,
            exit_reason=reason,
        ))
        position = None

    for index, bar in enumerate(bars):
        direction = signal_by_time.get(bar.time_utc.astimezone(timezone.utc))
        if direction not in (Direction.LONG, Direction.SHORT) or index + 1 >= len(bars):
            continue
        next_bar = bars[index + 1]
        if position is not None:
            if position["side"] is direction:
                continue
            close_position(next_bar, "open", "OPPOSITE_SIGNAL")
        entry_price = buy_fill(next_bar, "open") if direction is Direction.LONG else sell_fill(next_bar, "open")
        position = {
            "side": direction,
            "entry_time_utc": next_bar.time_utc.astimezone(timezone.utc),
            "entry_price": entry_price,
        }

    if position is not None:
        close_position(bars[-1], "close", "END_OF_DATA")

    gross_total = sum((trade.gross_pnl_price_units for trade in trades), ZERO)
    net_total = sum((trade.net_pnl_price_units for trade in trades), ZERO)
    wins = sum(trade.net_pnl_price_units > ZERO for trade in trades)
    losses = sum(trade.net_pnl_price_units < ZERO for trade in trades)
    breakeven = len(trades) - wins - losses
    win_rate = Decimal(wins) / Decimal(len(trades)) if trades else ZERO
    expectancy = net_total / Decimal(len(trades)) if trades else ZERO
    gross_wins = sum((trade.net_pnl_price_units for trade in trades if trade.net_pnl_price_units > ZERO), ZERO)
    gross_losses = sum((trade.net_pnl_price_units for trade in trades if trade.net_pnl_price_units < ZERO), ZERO)
    profit_factor = gross_wins / abs(gross_losses) if gross_losses < ZERO else None
    cumulative = ZERO
    peak = ZERO
    max_drawdown = ZERO
    for trade in trades:
        cumulative += trade.net_pnl_price_units
        peak = max(peak, cumulative)
        max_drawdown = max(max_drawdown, peak - cumulative)

    body: dict[str, object] = {
        "symbol": spec.symbol,
        "strategy": {"id": spec.strategy_id, "version": spec.strategy_version},
        "timeframe": spec.timeframe.value,
        "bars_seen": len(bars),
        "signals_seen": len(signals),
        "trades": [trade.as_dict() for trade in trades],
        "metrics": {
            "gross_pnl_price_units": format(gross_total, "f"),
            "net_pnl_price_units": format(net_total, "f"),
            "trade_count": len(trades),
            "wins": wins,
            "losses": losses,
            "breakeven": breakeven,
            "win_rate": format(win_rate, "f"),
            "expectancy_price_units": format(expectancy, "f"),
            "profit_factor": None if profit_factor is None else format(profit_factor, "f"),
            "max_drawdown_price_units": format(max_drawdown, "f"),
        },
        "input_sha256": input_digest,
        "spec": {
            "point_size": format(spec.point_size, "f"),
            "slippage_points": format(spec.slippage_points, "f"),
            "commission_per_round_trip": format(spec.commission_per_round_trip, "f"),
            "fill_convention": "MT5 BID OHLC; buys pay BID+spread+slippage; sells receive BID-slippage",
        },
    }
    digest = canonical_digest(body)
    return BacktestResult(
        symbol=spec.symbol,
        strategy_id=spec.strategy_id,
        strategy_version=spec.strategy_version,
        timeframe=spec.timeframe.value,
        bars_seen=len(bars),
        signals_seen=len(signals),
        trades=tuple(trades),
        input_sha256=input_digest,
        gross_pnl_price_units=gross_total,
        net_pnl_price_units=net_total,
        wins=wins,
        losses=losses,
        breakeven=breakeven,
        win_rate=win_rate,
        expectancy_price_units=expectancy,
        profit_factor=profit_factor,
        max_drawdown_price_units=max_drawdown,
        content_sha256=digest,
    )
