"""Pure commission scenario calculator for XAUUSD.

This module never claims a scenario is the broker's verified DEMO schedule.
The published Standard schedule is represented as a provisional assumption
only; callers must preserve its source and effective-date metadata.
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Iterable, Mapping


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
