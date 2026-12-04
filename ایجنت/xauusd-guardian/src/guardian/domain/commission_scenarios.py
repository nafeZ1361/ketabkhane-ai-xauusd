"""Pure commission scenario calculator for XAUUSD.

This module never claims a scenario is the broker's verified DEMO schedule.
The published Standard schedule is represented as a provisional assumption
only; callers must preserve its source and effective-date metadata.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import timedelta
from decimal import Decimal
import math
from typing import Iterable, Mapping

from guardian.domain.market.broker_clock import BrokerClock


@dataclass(frozen=True, slots=True)
class CommissionRule:
    rule_id: str
    threshold_two_sided_lots: Decimal
    rate_per_lot_per_side: Decimal
    currency: str = "USD"
    evidence_state: str = "PROVISIONAL"
    effective_from: str = "2025-08-17"
    effective_to: str | None = None

    def __post_init__(self) -> None:
        if self.threshold_two_sided_lots < 0 or self.rate_per_lot_per_side < 0:
            raise ValueError("threshold and rate must be non-negative")
        if self.currency != "USD":
            raise ValueError("only USD rules are supported by this scenario model")


@dataclass(frozen=True, slots=True)
class DailyCommission:
    broker_day: str
    two_sided_volume_lots: Decimal
    charged: bool
    commission_usd: Decimal


def calculate_daily_commission(
    broker_day: str,
    two_sided_volume_lots: Decimal,
    rule: CommissionRule,
) -> DailyCommission:
    """Apply the threshold to total opening+closing volume.

    At/below threshold: zero. Above threshold: rate applies to the entire
    two-sided daily volume (not merely the excess), matching the published
    Standard-account wording.
    """
    volume = Decimal(two_sided_volume_lots)
    if not volume.is_finite() or volume < 0:
        raise ValueError("daily volume must be finite and non-negative")
    charged = volume > rule.threshold_two_sided_lots
    amount = volume * rule.rate_per_lot_per_side if charged else Decimal("0")
    return DailyCommission(broker_day, volume, charged, amount)


def broker_day_for_utc(time_utc_epoch: int | float, clock: BrokerClock | None = None) -> str:
    """Map a UTC deal timestamp to the broker's 23:59→23:59 accounting day.

    Uses the configured EU-DST display-clock model only for grouping. Historical
    server DST applicability remains provisional and must be recorded as such.
    """
    epoch = float(time_utc_epoch)
    if not math.isfinite(epoch) or epoch <= 0:
        raise ValueError("deal UTC epoch must be finite and positive")
    broker_time = (clock or BrokerClock()).to_server(epoch)
    cutoff = broker_time.replace(hour=23, minute=59, second=0, microsecond=0)
    day = broker_time.date() if broker_time >= cutoff else broker_time.date() - timedelta(days=1)
    return day.isoformat()


def aggregate_deal_volumes_by_broker_day(
    deals: Iterable[Mapping[str, object]],
    clock: BrokerClock | None = None,
) -> dict[str, Decimal]:
    """Sum opening+closing deal lots into broker days from UTC deal timestamps."""
    totals: dict[str, Decimal] = {}
    for deal in deals:
        if "time_utc_epoch" not in deal or "volume_lots" not in deal:
            raise ValueError("each deal requires time_utc_epoch and volume_lots")
        try:
            epoch = float(deal["time_utc_epoch"])
            volume = Decimal(str(deal["volume_lots"]))
        except (TypeError, ValueError, ArithmeticError) as exc:
            raise ValueError("invalid deal timestamp or volume") from exc
        if not volume.is_finite() or volume < 0:
            raise ValueError("deal volume must be finite and non-negative")
        day = broker_day_for_utc(epoch, clock)
        totals[day] = totals.get(day, Decimal("0")) + volume
    return dict(sorted(totals.items()))


def scenario_report(
    daily_volumes: Mapping[str, Decimal],
    rules: Iterable[CommissionRule],
) -> dict:
    """Compare explicit rules independently; never select a 'true' rule."""
    output = []
    for rule in rules:
        days = [
            calculate_daily_commission(day, volume, rule)
            for day, volume in sorted(daily_volumes.items())
        ]
        output.append({
            "rule_id": rule.rule_id,
            "evidence_state": rule.evidence_state,
            "effective_from": rule.effective_from,
            "effective_to": rule.effective_to,
            "currency": rule.currency,
            "threshold_two_sided_lots": str(rule.threshold_two_sided_lots),
            "rate_per_lot_per_side": str(rule.rate_per_lot_per_side),
            "daily": [
                {
                    "broker_day": item.broker_day,
                    "two_sided_volume_lots": str(item.two_sided_volume_lots),
                    "charged": item.charged,
                    "commission": str(item.commission_usd),
                }
                for item in days
            ],
            "total_commission": str(sum((item.commission_usd for item in days), Decimal("0"))),
        })
    return {
        "schema": "guardian.commission_scenarios.v1",
        "selection": "NONE; scenarios are not broker confirmation",
        "rules": output,
    }


def published_standard_provisional_rule() -> CommissionRule:
    return CommissionRule(
        rule_id="aron_standard_xauusd_published_from_2025-08-17",
        threshold_two_sided_lots=Decimal("10"),
        rate_per_lot_per_side=Decimal("5"),
        evidence_state="PROVISIONAL_DEMO_APPLICABILITY_UNVERIFIED",
        effective_from="2025-08-17",
    )
