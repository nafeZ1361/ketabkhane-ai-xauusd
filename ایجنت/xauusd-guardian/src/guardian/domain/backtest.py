"""Deterministic offline backtest for the accepted EMA 20/50 M5 reference strategy.

The engine consumes caller-supplied historical bars only. OHLC values are BID
prices, matching Mt5MarketAdapter.rates(); spread, slippage and commission are
explicit inputs. No broker, account, order, network or persistence access.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, replace
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from typing import Mapping, Sequence

from guardian.contracts.market import MarketBar, Timeframe
from guardian.contracts.signals import Direction, SignalError
from guardian.domain.strategy.ema_cross import SPEC as EMA_SPEC, evaluate as evaluate_ema

ZERO = Decimal("0")
ONE = Decimal("1")
M5 = Timeframe.M5
M1 = Timeframe.M1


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
    # Optional risk layer. Left as None the engine reproduces the original
    # signal-only behaviour exactly, so historical results stay reproducible.
    stop_atr_period: int | None = None
    stop_atr_multiple: Decimal | None = None
    take_profit_atr_multiple: Decimal | None = None
    # Optional currency layer: XAUUSD is quoted per troy ounce and one standard
    # lot is 100 oz. Without contract_size every figure stays in price units.
    contract_size: Decimal | None = None
    lots: Decimal = ONE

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
        stop_given = self.stop_atr_period is not None or self.stop_atr_multiple is not None
        if stop_given:
            if (
                self.stop_atr_period is None
                or self.stop_atr_multiple is None
                or self.take_profit_atr_multiple is None
            ):
                raise BacktestError(
                    "stop_atr_period, stop_atr_multiple and take_profit_atr_multiple must be set together"
                )
            if isinstance(self.stop_atr_period, bool) or not isinstance(self.stop_atr_period, int):
                raise BacktestError("stop_atr_period must be an integer")
            if self.stop_atr_period < 2:
                raise BacktestError("stop_atr_period must be >= 2")
            _decimal("stop_atr_multiple", self.stop_atr_multiple)
            _decimal("take_profit_atr_multiple", self.take_profit_atr_multiple)
            if self.stop_atr_multiple <= ZERO:
                raise BacktestError("stop_atr_multiple must be positive")
            if self.take_profit_atr_multiple <= ZERO:
                raise BacktestError("take_profit_atr_multiple must be positive")
        if self.contract_size is not None:
            _decimal("contract_size", self.contract_size)
            if self.contract_size <= ZERO:
                raise BacktestError("contract_size must be positive")
        _decimal("lots", self.lots)
        if self.lots <= ZERO:
            raise BacktestError("lots must be positive")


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
    stop_price: Decimal | None = None
    take_profit_price: Decimal | None = None
    bars_held: int = 0
    net_pnl_usd: Decimal | None = None

    def as_dict(self) -> dict[str, str]:
        payload = {
            "side": self.side.value,
            "entry_time_utc": self.entry_time_utc.astimezone(timezone.utc).isoformat(),
            "exit_time_utc": self.exit_time_utc.astimezone(timezone.utc).isoformat(),
            "entry_price": format(self.entry_price, "f"),
            "exit_price": format(self.exit_price, "f"),
            "gross_pnl_price_units": format(self.gross_pnl_price_units, "f"),
            "commission_price_units": format(self.commission_price_units, "f"),
            "net_pnl_price_units": format(self.net_pnl_price_units, "f"),
            "exit_reason": self.exit_reason,
            "bars_held": str(self.bars_held),
        }
        if self.stop_price is not None:
            payload["stop_price"] = format(self.stop_price, "f")
        if self.take_profit_price is not None:
            payload["take_profit_price"] = format(self.take_profit_price, "f")
        if self.net_pnl_usd is not None:
            payload["net_pnl_usd"] = format(self.net_pnl_usd, "f")
        return payload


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
    net_pnl_usd: Decimal | None = None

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
                **({"net_pnl_usd": format(self.net_pnl_usd, "f")} if self.net_pnl_usd is not None else {}),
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


def atr(bars: Sequence[MarketBar], period: int) -> list[Decimal | None]:
    """Wilder's Average True Range over completed bars.

    ``result[i]`` is the ATR known *at the close of bar i*, computed only from
    bars 0..i. The first usable value appears at index ``period``; earlier
    entries are ``None``. No look-ahead: a caller deciding on bar i may read
    ``result[i]`` and nothing later.
    """

    if isinstance(period, bool) or not isinstance(period, int) or period < 2:
        raise BacktestError("atr period must be an integer >= 2")
    values: list[Decimal | None] = [None] * len(bars)
    if len(bars) < period + 1:
        return values
    trs: list[Decimal] = []
    for index in range(1, len(bars)):
        high = _price(f"bars[{index}].high", bars[index].high)
        low = _price(f"bars[{index}].low", bars[index].low)
        previous_close = _price(f"bars[{index - 1}].close", bars[index - 1].close)
        trs.append(max(high - low, abs(high - previous_close), abs(low - previous_close)))
    average = sum(trs[:period], ZERO) / Decimal(period)
    values[period] = average
    for index in range(period + 1, len(bars)):
        average = (average * Decimal(period - 1) + trs[index - 1]) / Decimal(period)
        values[index] = average
    return values


@dataclass(frozen=True, slots=True)
class ResampleReport:
    source_bars: int
    output_bars: int
    partial_buckets: int
    gap_buckets: int
    first_bucket_utc: datetime | None
    last_bucket_utc: datetime | None
    dropped_bars: int

    def as_dict(self) -> dict[str, object]:
        return {
            "source_bars": self.source_bars,
            "output_bars": self.output_bars,
            "partial_buckets": self.partial_buckets,
            "gap_buckets": self.gap_buckets,
            "first_bucket_utc": self.first_bucket_utc.isoformat() if self.first_bucket_utc else None,
            "last_bucket_utc": self.last_bucket_utc.isoformat() if self.last_bucket_utc else None,
            "dropped_bars": self.dropped_bars,
        }


def resample_m1_to_m5(bars: Sequence[MarketBar]) -> tuple[tuple[MarketBar, ...], ResampleReport]:
    """Aggregate strictly increasing M1 bars into 5-minute bars by clock floor.

    Buckets are aligned to the wall clock (:00, :05, :10 ...), not to the first
    bar of the series: an export starting at 00:02 still produces the correct
    00:00 close at 00:04. OHLC takes first open, max high, min low, last close;
    volumes are summed; the bucket spread is the *maximum* spread seen, which is
    the conservative choice for cost modelling. A bucket with fewer than five
    source bars is reported as partial and kept; a missing bucket is counted as
    a gap and also kept absent — the engine must see the hole rather than a
    silently stitched series.
    """

    if isinstance(bars, (str, bytes)) or not isinstance(bars, Sequence):
        raise BacktestError("bars must be an ordered sequence")
    if not bars:
        raise BacktestError("no bars to resample")

    buckets: dict[datetime, list[MarketBar]] = {}
    previous: datetime | None = None
    for index, bar in enumerate(bars):
        if not isinstance(bar, MarketBar):
            raise BacktestError(f"bars[{index}] must be MarketBar")
        if bar.timeframe is not M1:
            raise BacktestError(f"bars[{index}] timeframe must be M1")
        moment = bar.time_utc
        if not isinstance(moment, datetime) or moment.tzinfo is None:
            raise BacktestError(f"bars[{index}] timestamp must be timezone-aware")
        moment = moment.astimezone(timezone.utc)
        if previous is not None and moment <= previous:
            raise BacktestError("source bars must be strictly increasing; sorting is forbidden")
        previous = moment
        floor = moment.replace(minute=moment.minute - (moment.minute % 5), second=0, microsecond=0)
        buckets.setdefault(floor, []).append(bar)

    ordered = sorted(buckets)
    output: list[MarketBar] = []
    partial = 0
    dropped = 0
    for floor in ordered:
        group = buckets[floor]
        if len(group) < 5:
            partial += 1
        if len(group) > 5:
            dropped += len(group) - 5
        highs = [_price("high", bar.high) for bar in group]
        lows = [_price("low", bar.low) for bar in group]
        output.append(
            MarketBar(
                symbol=group[0].symbol,
                timeframe=M5,
                time_utc=floor,
                open=_price("open", group[0].open),
                high=max(highs),
                low=min(lows),
                close=_price("close", group[-1].close),
                spread_points=max(bar.spread_points for bar in group),
                tick_volume=sum(bar.tick_volume for bar in group),
                real_volume=sum(Decimal(str(bar.real_volume)) for bar in group),
            )
        )

    gap_buckets = 0
    for earlier, later in zip(ordered, ordered[1:]):
        expected = int((later - earlier).total_seconds() // 300)
        if expected > 1:
            gap_buckets += expected - 1

    report = ResampleReport(
        source_bars=len(bars),
        output_bars=len(output),
        partial_buckets=partial,
        gap_buckets=gap_buckets,
        first_bucket_utc=ordered[0] if ordered else None,
        last_bucket_utc=ordered[-1] if ordered else None,
        dropped_bars=dropped,
    )
    return tuple(output), report


def validate_m5_alignment(bars: Sequence[MarketBar]) -> list[str]:
    """Return the M5 bucket-alignment and spacing problems of a bar series."""

    problems: list[str] = []
    previous: datetime | None = None
    for index, bar in enumerate(bars):
        moment = bar.time_utc.astimezone(timezone.utc)
        if moment.minute % 5 or moment.second or moment.microsecond:
            problems.append(f"bars[{index}] is not aligned to a 5-minute boundary: {moment.isoformat()}")
        if previous is not None:
            minutes = int((moment - previous).total_seconds() // 60)
            if minutes % 5:
                problems.append(f"bars[{index}] spacing is {minutes} minutes, not a multiple of 5")
        previous = moment
    return problems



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
    atr_values = atr(bars, spec.stop_atr_period) if spec.stop_atr_period is not None else [None] * len(bars)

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

    def record_exit(exit_price: Decimal, exit_time_utc: datetime, bar_index: int, reason: str) -> None:
        """Book the open position at a costed exit price and close it."""

        nonlocal position
        if position is None:
            return
        side = position["side"]
        entry_price = position["entry_price"]
        gross = exit_price - entry_price if side is Direction.LONG else entry_price - exit_price
        commission = spec.commission_per_round_trip
        trades.append(BacktestTrade(
            side=side,
            entry_time_utc=position["entry_time_utc"],
            exit_time_utc=exit_time_utc,
            entry_price=entry_price,
            exit_price=exit_price,
            gross_pnl_price_units=gross,
            commission_price_units=commission,
            net_pnl_price_units=gross - commission,
            exit_reason=reason,
            stop_price=position["stop_price"],
            take_profit_price=position["take_profit_price"],
            bars_held=max(0, bar_index - int(position["entry_index"])),
        ))
        position = None

    def close_position(bar: MarketBar, field: str, reason: str, bar_index: int) -> None:
        if position is None:
            return
        side = position["side"]
        exit_price = sell_fill(bar, field) if side is Direction.LONG else buy_fill(bar, field)
        exit_time = bar.time_utc.astimezone(timezone.utc) + (
            timedelta(minutes=M5.minutes) if field == "close" else timedelta(0)
        )
        record_exit(exit_price, exit_time, bar_index, reason)

    def stop_or_target(bar: MarketBar) -> tuple[str, Decimal] | None:
        """Intrabar stop/target resolution for the open position.

        The bar's own range decides. A gap through the level fills at the bar's
        open, not at the level, which is what a real stop order would receive.
        When one bar contains both the stop and the target the stop wins: the
        engine may not assume the favourable path.
        """

        if position is None:
            return None
        side = position["side"]
        stop = position["stop_price"]
        target = position["take_profit_price"]
        if stop is None or target is None:
            return None
        high = _price("high", bar.high)
        low = _price("low", bar.low)
        opening = _price("open", bar.open)
        if side is Direction.LONG:
            # Long exits sell at BID; stop/target levels are BID levels.
            if opening <= stop:
                return "STOP_LOSS", sell_at(opening)
            if low <= stop:
                return "STOP_LOSS", sell_at(stop)
            if opening >= target:
                return "TAKE_PROFIT", sell_at(opening)
            if high >= target:
                return "TAKE_PROFIT", sell_at(target)
            return None

        # Short exits buy at ASK. Convert this bar's BID OHLC using its recorded
        # spread before checking triggers; fill at the ASK level plus slippage.
        spread = Decimal(bar.spread_points) * spec.point_size
        ask_open, ask_high, ask_low = opening + spread, high + spread, low + spread
        if ask_open >= stop:
            return "STOP_LOSS", buy_at(ask_open)
        if ask_high >= stop:
            return "STOP_LOSS", buy_at(stop)
        if ask_open <= target:
            return "TAKE_PROFIT", buy_at(ask_open)
        if ask_low <= target:
            return "TAKE_PROFIT", buy_at(target)
        return None

    def buy_at(price: Decimal) -> Decimal:
        result = price + slippage
        if result <= ZERO:
            raise BacktestError("buy fill must be positive")
        return result

    def sell_at(price: Decimal) -> Decimal:
        result = price - slippage
        if result <= ZERO:
            raise BacktestError("slippage would produce a non-positive sell fill")
        return result

    for index, bar in enumerate(bars):
        # 1. Manage the open position against this bar's range. The entry bar
        #    itself is skipped: a position cannot be stopped out by the range
        #    that created it, and pretending otherwise would require intrabar
        #    tick ordering the data does not have.
        if position is not None and index > int(position["entry_index"]):
            hit = stop_or_target(bar)
            if hit is not None:
                reason, exit_price = hit
                record_exit(exit_price, bar.time_utc.astimezone(timezone.utc), index, reason)

        # 2. Act on a signal closed at this bar; fill at the next bar's open.
        direction = signal_by_time.get(bar.time_utc.astimezone(timezone.utc))
        if direction not in (Direction.LONG, Direction.SHORT) or index + 1 >= len(bars):
            continue
        next_bar = bars[index + 1]
        if position is not None:
            if position["side"] is direction:
                continue
            close_position(next_bar, "open", "OPPOSITE_SIGNAL", index + 1)
        entry_price = buy_fill(next_bar, "open") if direction is Direction.LONG else sell_fill(next_bar, "open")
        stop_price: Decimal | None = None
        target_price: Decimal | None = None
        if spec.stop_atr_period is not None:
            known = atr_values[index]
            if known is not None and known > ZERO and spec.stop_atr_multiple is not None and spec.take_profit_atr_multiple is not None:
                signal_close = _price(f"bars[{index}].close", bar.close)
                distance = known * spec.stop_atr_multiple
                target_distance = known * spec.take_profit_atr_multiple
                if direction is Direction.LONG:
                    # Long exits are executed at BID, so levels use signal BID.
                    stop_price = signal_close - distance
                    target_price = signal_close + target_distance
                else:
                    # Short exits are executed at ASK. Anchor levels to the
                    # signal bar's ASK close, not its BID close, so the ATR
                    # distance is measured in the same quote space as triggers.
                    signal_ask_close = signal_close + Decimal(bar.spread_points) * spec.point_size
                    stop_price = signal_ask_close + distance
                    target_price = signal_ask_close - target_distance
                if stop_price <= ZERO or target_price <= ZERO:
                    raise BacktestError("ATR stop or target would be non-positive")
        position = {
            "side": direction,
            "entry_time_utc": next_bar.time_utc.astimezone(timezone.utc),
            "entry_price": entry_price,
            "entry_index": index + 1,
            "stop_price": stop_price,
            "take_profit_price": target_price,
        }

    if position is not None:
        close_position(bars[-1], "close", "END_OF_DATA", len(bars) - 1)

    if spec.contract_size is not None:
        multiplier = spec.contract_size * spec.lots
        trades = [
            replace(trade, net_pnl_usd=trade.net_pnl_price_units * multiplier) for trade in trades
        ]
    net_usd_total = (
        sum((trade.net_pnl_usd for trade in trades if trade.net_pnl_usd is not None), ZERO)
        if spec.contract_size is not None
        else None
    )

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
            **({"net_pnl_usd": format(net_usd_total, "f")} if net_usd_total is not None else {}),
        },
        "risk_layer": {
            "stop_atr_period": spec.stop_atr_period,
            "stop_atr_multiple": None if spec.stop_atr_multiple is None else format(spec.stop_atr_multiple, "f"),
            "take_profit_atr_multiple": None if spec.take_profit_atr_multiple is None else format(spec.take_profit_atr_multiple, "f"),
            "intrabar_fills": "stop/target use the bar range; a gap fills at the bar open; stop wins ties",
        },
        "currency_layer": {
            "contract_size": None if spec.contract_size is None else format(spec.contract_size, "f"),
            "lots": format(spec.lots, "f"),
            "note": "net_pnl_usd = net_pnl_price_units * contract_size * lots; still excludes swap",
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
        net_pnl_usd=net_usd_total,
    )
