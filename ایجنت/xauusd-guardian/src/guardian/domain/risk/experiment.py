"""Deterministic, offline-only modular risk experiment harness.

Consumes already-computed per-trade R outcomes from a stop-defined strategy
backtest. It never loads market/account data, connects to a broker, or places
orders. Synthetic fixtures validate mechanics; they are not performance evidence.
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Mapping, Sequence

ZERO = Decimal("0")
ONE = Decimal("1")


class RiskExperimentError(ValueError):
    """Raised for invalid or non-reproducible experiment inputs."""


def _decimal(name: str, value: object) -> Decimal:
    if not isinstance(value, Decimal) or not value.is_finite():
        raise RiskExperimentError(f"{name} must be a finite Decimal")
    return value


@dataclass(frozen=True, slots=True)
class AdaptiveRules:
    high_volatility_multiplier: Decimal = Decimal("0.50")
    low_confidence_multiplier: Decimal = Decimal("0.50")
    drawdown_multiplier: Decimal = Decimal("0.50")
    loss_streak_multiplier: Decimal = Decimal("0.50")
    minimum_signal_confidence: Decimal = Decimal("0.70")
    drawdown_trigger: Decimal = Decimal("0.05")
    loss_streak_trigger: int = 2

    def __post_init__(self) -> None:
        for name in (
            "high_volatility_multiplier", "low_confidence_multiplier",
            "drawdown_multiplier", "loss_streak_multiplier",
            "minimum_signal_confidence", "drawdown_trigger",
        ):
            value = _decimal(name, getattr(self, name))
            if not (ZERO < value <= ONE):
                raise RiskExperimentError(f"{name} must be in (0, 1]")
        if not isinstance(self.loss_streak_trigger, int) or isinstance(self.loss_streak_trigger, bool) or self.loss_streak_trigger < 1:
            raise RiskExperimentError("loss_streak_trigger must be a positive int")


@dataclass(frozen=True, slots=True)
class TradeOutcome:
    """One completed trade measured in R, before the separately modeled cost_r.

    R is the trade P/L divided by its original planned stop-risk amount.
    Values below -1 are allowed to represent gap/slippage loss beyond the stop.
    concurrent_reserved_risk is the cash risk already reserved by other open
    positions immediately before this candidate trade.
    """
    r_multiple: Decimal
    cost_r: Decimal = ZERO
    concurrent_reserved_risk: Decimal = ZERO
    signal_confidence: Decimal = ONE
    high_volatility: bool = False

    def __post_init__(self) -> None:
        _decimal("r_multiple", self.r_multiple)
        if _decimal("cost_r", self.cost_r) < ZERO:
            raise RiskExperimentError("cost_r must be non-negative")
        if _decimal("concurrent_reserved_risk", self.concurrent_reserved_risk) < ZERO:
            raise RiskExperimentError("concurrent_reserved_risk must be non-negative")
        confidence = _decimal("signal_confidence", self.signal_confidence)
        if not (ZERO <= confidence <= ONE):
            raise RiskExperimentError("signal_confidence must be in [0, 1]")
        if not isinstance(self.high_volatility, bool):
            raise RiskExperimentError("high_volatility must be bool")


@dataclass(frozen=True, slots=True)
class RiskExperimentSpec:
    initial_equity: Decimal
    risk_fraction: Decimal | None = Decimal("0.0025")
    fixed_trade_loss_cap: Decimal | None = None
    aggregate_risk_fraction: Decimal | None = None
    adaptive: AdaptiveRules | None = None

    def __post_init__(self) -> None:
        if _decimal("initial_equity", self.initial_equity) <= ZERO:
            raise RiskExperimentError("initial_equity must be positive")
        if self.risk_fraction is None and self.fixed_trade_loss_cap is None:
            raise RiskExperimentError("at least one per-trade cap is required")
        if self.risk_fraction is not None:
            fraction = _decimal("risk_fraction", self.risk_fraction)
            if not (ZERO < fraction < ONE):
                raise RiskExperimentError("risk_fraction must be in (0, 1)")
        if self.fixed_trade_loss_cap is not None and _decimal("fixed_trade_loss_cap", self.fixed_trade_loss_cap) <= ZERO:
            raise RiskExperimentError("fixed_trade_loss_cap must be positive")
        if self.aggregate_risk_fraction is not None:
            aggregate = _decimal("aggregate_risk_fraction", self.aggregate_risk_fraction)
            if not (ZERO < aggregate <= ONE):
                raise RiskExperimentError("aggregate_risk_fraction must be in (0, 1]")


@dataclass(frozen=True, slots=True)
class TradeDecision:
    index: int
    accepted: bool
    reason: str
    equity_before: Decimal
    risk_budget: Decimal
    adaptive_multiplier: Decimal
    net_pnl: Decimal


@dataclass(frozen=True, slots=True)
class RiskExperimentResult:
    initial_equity: Decimal
    final_equity: Decimal
    net_pnl: Decimal
    return_fraction: Decimal
    max_drawdown: Decimal
    profit_factor: Decimal | None
    expectancy: Decimal
    accepted_trades: int
    skipped_trades: int
    wins: int
    losses: int
    max_consecutive_losses: int
    reached_50pct_ruin_boundary: bool
    decisions: tuple[TradeDecision, ...]

    def as_dict(self) -> dict[str, object]:
        def fmt(value: Decimal | None) -> str | None:
            return None if value is None else format(value, "f")
        return {
            "initial_equity": fmt(self.initial_equity),
            "final_equity": fmt(self.final_equity),
            "net_pnl": fmt(self.net_pnl),
            "return_fraction": fmt(self.return_fraction),
            "max_drawdown": fmt(self.max_drawdown),
            "profit_factor": fmt(self.profit_factor),
            "expectancy": fmt(self.expectancy),
            "accepted_trades": self.accepted_trades,
            "skipped_trades": self.skipped_trades,
            "wins": self.wins,
            "losses": self.losses,
            "max_consecutive_losses": self.max_consecutive_losses,
            "ruin_boundary_50pct": self.reached_50pct_ruin_boundary,
        }


def _risk_budget(equity: Decimal, spec: RiskExperimentSpec) -> Decimal:
    caps = []
    if spec.risk_fraction is not None:
        caps.append(equity * spec.risk_fraction)
    if spec.fixed_trade_loss_cap is not None:
        caps.append(spec.fixed_trade_loss_cap)
    return min(caps)


def _adaptive_multiplier(
    trade: TradeOutcome,
    spec: RiskExperimentSpec,
    *,
    drawdown: Decimal,
    loss_streak: int,
) -> Decimal:
    rules = spec.adaptive
    if rules is None:
        return ONE
    multipliers = [ONE]
    if trade.high_volatility:
        multipliers.append(rules.high_volatility_multiplier)
    if trade.signal_confidence < rules.minimum_signal_confidence:
        multipliers.append(rules.low_confidence_multiplier)
    if drawdown >= rules.drawdown_trigger:
        multipliers.append(rules.drawdown_multiplier)
    if loss_streak >= rules.loss_streak_trigger:
        multipliers.append(rules.loss_streak_multiplier)
    return min(multipliers)


def run_experiment(
    outcomes: Sequence[TradeOutcome],
    spec: RiskExperimentSpec,
) -> RiskExperimentResult:
    """Replay outcomes with the selected independent risk controls."""
    if not isinstance(spec, RiskExperimentSpec):
        raise RiskExperimentError("spec must be RiskExperimentSpec")
    if isinstance(outcomes, (str, bytes)) or not isinstance(outcomes, Sequence) or not outcomes:
        raise RiskExperimentError("outcomes must be a non-empty sequence")
    if any(not isinstance(item, TradeOutcome) for item in outcomes):
        raise RiskExperimentError("every outcome must be TradeOutcome")

    equity = spec.initial_equity
    peak = equity
    max_drawdown = ZERO
    gross_profit = ZERO
    gross_loss = ZERO
    accepted = skipped = wins = losses = streak = max_streak = 0
    ruin_boundary_hit = False
    decisions: list[TradeDecision] = []

    for index, trade in enumerate(outcomes):
        before = equity
        drawdown = (peak - equity) / peak if peak > ZERO else ONE
        multiplier = _adaptive_multiplier(trade, spec, drawdown=drawdown, loss_streak=streak)
        risk = _risk_budget(equity, spec) * multiplier
        reason = "ACCEPTED"
        if spec.aggregate_risk_fraction is not None:
            aggregate_cap = equity * spec.aggregate_risk_fraction
            if trade.concurrent_reserved_risk + risk > aggregate_cap:
                reason = "AGGREGATE_RISK_CAP"
        if reason == "AGGREGATE_RISK_CAP":
            skipped += 1
            decisions.append(TradeDecision(index, False, reason, before, risk, multiplier, ZERO))
            continue

        net_pnl = risk * (trade.r_multiple - trade.cost_r)
        equity += net_pnl
        accepted += 1
        if net_pnl > ZERO:
            gross_profit += net_pnl
            wins += 1
            streak = 0
        elif net_pnl < ZERO:
            gross_loss += -net_pnl
            losses += 1
            streak += 1
            max_streak = max(max_streak, streak)
        else:
            streak = 0
        peak = max(peak, equity)
        current_drawdown = (peak - equity) / peak if peak > ZERO else ONE
        max_drawdown = max(max_drawdown, current_drawdown)
        if equity <= spec.initial_equity * Decimal("0.50"):
            ruin_boundary_hit = True
        decisions.append(TradeDecision(index, True, reason, before, risk, multiplier, net_pnl))

    net = equity - spec.initial_equity
    profit_factor = None if gross_loss == ZERO else gross_profit / gross_loss
    return RiskExperimentResult(
        initial_equity=spec.initial_equity,
        final_equity=equity,
        net_pnl=net,
        return_fraction=net / spec.initial_equity,
        max_drawdown=max_drawdown,
        profit_factor=profit_factor,
        expectancy=(net / Decimal(accepted)) if accepted else ZERO,
        accepted_trades=accepted,
        skipped_trades=skipped,
        wins=wins,
        losses=losses,
        max_consecutive_losses=max_streak,
        reached_50pct_ruin_boundary=ruin_boundary_hit,
        decisions=tuple(decisions),
    )


def compare_scenarios(
    outcomes: Sequence[TradeOutcome],
    scenarios: Mapping[str, RiskExperimentSpec],
) -> dict[str, RiskExperimentResult]:
    if not isinstance(scenarios, Mapping) or not scenarios:
        raise RiskExperimentError("scenarios must be a non-empty mapping")
    if any(not isinstance(name, str) or not name.strip() for name in scenarios):
        raise RiskExperimentError("scenario names must be non-empty strings")
    return {name: run_experiment(outcomes, spec) for name, spec in scenarios.items()}
