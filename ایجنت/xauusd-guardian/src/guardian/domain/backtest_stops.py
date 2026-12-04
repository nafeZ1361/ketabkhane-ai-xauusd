"""Experimental ATR-SMA stop backtest; offline and read-only.

This is a separate research engine. It does not change the accepted EMA
reference backtest, connect to MT5, read account data, or place orders.
All P/L and R values are per one abstract price-unit position, not USD.
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from datetime import timedelta, timezone
from typing import Sequence

from guardian.contracts.market import MarketBar
from guardian.contracts.signals import Direction, SignalError
from guardian.domain.backtest import BacktestError, BacktestSpec, _canonical_bars
from guardian.domain.risk.experiment import TradeOutcome
from guardian.domain.strategy.ema_cross import evaluate as evaluate_ema

ZERO = Decimal("0")


@dataclass(frozen=True, slots=True)
class StopBacktestSpec:
    market: BacktestSpec
    atr_period: int = 14
    atr_multiple: Decimal = Decimal("1.5")

    def __post_init__(self) -> None:
        if not isinstance(self.market, BacktestSpec):
            raise BacktestError("market must be BacktestSpec")
        if isinstance(self.atr_period, bool) or not isinstance(self.atr_period, int) or self.atr_period < 2:
            raise BacktestError("atr_period must be an integer >= 2")
        if not isinstance(self.atr_multiple, Decimal) or not self.atr_multiple.is_finite() or self.atr_multiple <= ZERO:
            raise BacktestError("atr_multiple must be a positive finite Decimal")


@dataclass(frozen=True, slots=True)
class StopBacktestTrade:
    side: Direction
    entry_time_utc: object
    exit_time_utc: object
    entry_bid: Decimal
    exit_quote: Decimal
    stop_price: Decimal
    initial_risk_price: Decimal
    gross_r_multiple: Decimal
    cost_r: Decimal
    net_r_multiple: Decimal
    exit_reason: str

    def as_dict(self) -> dict[str, str]:
        return {
            "side": self.side.value,
            "entry_time_utc": self.entry_time_utc.astimezone(timezone.utc).isoformat(),
            "exit_time_utc": self.exit_time_utc.astimezone(timezone.utc).isoformat(),
            "entry_bid": format(self.entry_bid, "f"),
            "exit_quote": format(self.exit_quote, "f"),
            "stop_price": format(self.stop_price, "f"),
            "initial_risk_price": format(self.initial_risk_price, "f"),
            "gross_r_multiple": format(self.gross_r_multiple, "f"),
            "cost_r": format(self.cost_r, "f"),
            "net_r_multiple": format(self.net_r_multiple, "f"),
            "exit_reason": self.exit_reason,
        }

    def to_risk_outcome(self) -> TradeOutcome:
        return TradeOutcome(r_multiple=self.gross_r_multiple, cost_r=self.cost_r)


@dataclass(frozen=True, slots=True)
class StopBacktestResult:
    trades: tuple[StopBacktestTrade, ...]
    bars_seen: int
    signals_seen: int
    input_sha256: str
    content_sha256: str

    def as_dict(self) -> dict[str, object]:
        return {
            "engine": "ema_cross_v1_atr_sma_stop_experimental",
            "bars_seen": self.bars_seen,
            "signals_seen": self.signals_seen,
            "trade_count": len(self.trades),
            "trades": [trade.as_dict() for trade in self.trades],
            "input_sha256": self.input_sha256,
            "content_sha256": self.content_sha256,
            "limitations": [
                "one abstract unit; not account-currency P/L or lot sizing",
                "ATR is a simple rolling mean of true range, not Wilder smoothing",
                "OHLC stop sequencing is conservative but cannot reconstruct tick path",
                "no swap, market impact, variable commission, or broker-specific stop rules",
                "synthetic fixtures prove mechanics only, not profitability",
            ],
        }


def _atr_sma(bars: Sequence[MarketBar], index: int, period: int) -> Decimal:
    """ATR-SMA ending on the closed signal bar; never reads a future bar."""
    if isinstance(period, bool) or not isinstance(period, int) or period < 2:
        raise BacktestError("ATR period must be an integer >= 2")
    if isinstance(index, bool) or not isinstance(index, int) or index < 0:
        raise BacktestError("ATR index must be a non-negative integer")
    if index >= len(bars):
        raise BacktestError("ATR index is outside available bars")
    if index < period:
        raise BacktestError("insufficient closed bars for ATR")
    ranges: list[Decimal] = []
    for i in range(index - period + 1, index + 1):
        high = Decimal(str(bars[i].high))
        low = Decimal(str(bars[i].low))
        previous_close = Decimal(str(bars[i - 1].close))
        ranges.append(max(high - low, abs(high - previous_close), abs(low - previous_close)))
    value = sum(ranges, ZERO) / Decimal(period)
    if not value.is_finite() or value <= ZERO:
        raise BacktestError("ATR must be positive and finite")
    return value


def run_stop_backtest(bars: Sequence[MarketBar], spec: StopBacktestSpec) -> StopBacktestResult:
    """Replay closed M5 bars, next-bar entries, ATR stop, and adverse costs.

    BID OHLC convention:
    - long stop triggers on BID low; gap fills at BID open when below stop
    - short stop triggers on ASK high (BID high + bar spread); gap uses ASK open
    - stop fills are worsened by slippage
    - entry spread for longs and exit spread for shorts are booked as costs
    """
    if not isinstance(spec, StopBacktestSpec):
        raise BacktestError("spec must be StopBacktestSpec")
    _canonical, input_digest = _canonical_bars(bars, spec.market)
    end = bars[-1].time_utc + timedelta(minutes=5)
    try:
        signals = evaluate_ema(bars, strategy_id=spec.market.strategy_id, now=end)
    except SignalError as exc:
        raise BacktestError(f"strategy rejected historical bars: {exc}") from exc
    signal_map = {s.bar_time_utc.astimezone(timezone.utc): s.direction for s in signals}
    point = spec.market.point_size
    slip = spec.market.slippage_points * point
    commission = spec.market.commission_per_round_trip
    trades: list[StopBacktestTrade] = []
    position: dict[str, object] | None = None
    pending: tuple[Direction, Decimal] | None = None

    def finish(bar: MarketBar, quote: Decimal, reason: str, *, spread_points: int) -> None:
        nonlocal position
        assert position is not None
        side = position["side"]
        entry_bid = position["entry_bid"]
        risk = position["risk"]
        if side is Direction.LONG:
            gross = (quote - entry_bid) / risk
            spread_cost = ZERO
            adverse_exit = quote - slip
            exit_quote = adverse_exit
        else:
            gross = (entry_bid - quote) / risk
            spread_cost = Decimal(spread_points) * point
            adverse_exit = quote + spread_cost + slip
            exit_quote = adverse_exit
        entry_spread_cost = position["entry_spread_cost"]
        costs = (entry_spread_cost + spread_cost + (Decimal(2) * slip) + commission) / risk
        net = gross - costs
        exit_time = bar.time_utc.astimezone(timezone.utc)
        if reason in ("STOP_INTRABAR", "END_OF_DATA"):
            exit_time += timedelta(minutes=5)
        trades.append(StopBacktestTrade(
            side=side,
            entry_time_utc=position["entry_time"],
            exit_time_utc=exit_time,
            entry_bid=entry_bid,
            exit_quote=exit_quote,
            stop_price=position["stop"],
            initial_risk_price=risk,
            gross_r_multiple=gross,
            cost_r=costs,
            net_r_multiple=net,
            exit_reason=reason,
        ))
        position = None

    for index, bar in enumerate(bars):
        bid_open = Decimal(str(bar.open))
        bid_high = Decimal(str(bar.high))
        bid_low = Decimal(str(bar.low))
        spread = Decimal(bar.spread_points) * point
        # A signal from the previous closed bar is executed at this bar's open.
        if pending is not None:
            direction, atr = pending
            if position is not None and position["side"] is not direction:
                finish(bar, bid_open, "OPPOSITE_SIGNAL_OPEN", spread_points=bar.spread_points)
            if position is None:
                if direction is Direction.LONG:
                    entry_spread = spread
                    stop = bid_open + entry_spread - (atr * spec.atr_multiple)
                    risk = atr * spec.atr_multiple
                else:
                    entry_spread = ZERO
                    stop = bid_open + (atr * spec.atr_multiple)
                    risk = atr * spec.atr_multiple
                if risk <= ZERO or stop <= ZERO:
                    raise BacktestError("computed stop/risk is invalid")
                position = {
                    "side": direction,
                    "entry_time": bar.time_utc.astimezone(timezone.utc),
                    "entry_bid": bid_open,
                    "entry_spread_cost": entry_spread,
                    "stop": stop,
                    "risk": risk,
                }
            pending = None

        # Stop is checked on the entry bar too; open gaps are filled at the worse open.
        if position is not None:
            side = position["side"]
            stop = position["stop"]
            if side is Direction.LONG:
                if bid_open <= stop:
                    finish(bar, bid_open, "STOP_GAP", spread_points=bar.spread_points)
                elif bid_low <= stop:
                    finish(bar, stop, "STOP_INTRABAR", spread_points=bar.spread_points)
            else:
                ask_open = bid_open + spread
                ask_high = bid_high + spread
                if ask_open >= stop:
                    finish(bar, bid_open, "STOP_GAP", spread_points=bar.spread_points)
                elif ask_high >= stop:
                    finish(bar, stop - spread, "STOP_INTRABAR", spread_points=bar.spread_points)

        # Signal becomes actionable only after this bar closes.
        direction = signal_map.get(bar.time_utc.astimezone(timezone.utc))
        if direction in (Direction.LONG, Direction.SHORT) and index + 1 < len(bars):
            pending = (direction, _atr_sma(bars, index, spec.atr_period))

    if position is not None:
        last = bars[-1]
        quote = Decimal(str(last.close))
        finish(last, quote, "END_OF_DATA", spread_points=last.spread_points)

    payload = {
        "spec": {
            "symbol": spec.market.symbol,
            "strategy": spec.market.strategy_id,
            "atr_period": spec.atr_period,
            "atr_multiple": format(spec.atr_multiple, "f"),
            "point_size": format(point, "f"),
            "slippage_points": format(spec.market.slippage_points, "f"),
            "commission_per_round_trip": format(commission, "f"),
        },
        "input_sha256": input_digest,
        "trades": [trade.as_dict() for trade in trades],
    }
    import hashlib, json
    digest = hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    return StopBacktestResult(tuple(trades), len(bars), len(signals), input_digest, digest)
