from decimal import Decimal

import pytest

from guardian.domain.backtest.commission_scenarios import (
    CommissionRule,
    calculate_daily_commission,
    published_standard_provisional_rule,
    scenario_report,
)


def test_at_threshold_is_free():
    result = calculate_daily_commission("2026-12-01", Decimal("10"), published_standard_provisional_rule())
    assert result.charged is False
    assert result.commission_usd == Decimal("0")


def test_above_threshold_charges_entire_two_sided_volume():
    result = calculate_daily_commission("2026-12-01", Decimal("10.2"), published_standard_provisional_rule())
    assert result.charged is True
    assert result.commission_usd == Decimal("51.0")


def test_one_lot_round_trip_is_two_lots_two_sided():
    result = calculate_daily_commission("2026-12-01", Decimal("12"), published_standard_provisional_rule())
    assert result.commission_usd == Decimal("60")


def test_negative_or_nonfinite_volume_rejected():
    rule = published_standard_provisional_rule()
    with pytest.raises(ValueError):
        calculate_daily_commission("2026-12-01", Decimal("-1"), rule)
    with pytest.raises(ValueError):
        calculate_daily_commission("2026-12-01", Decimal("NaN"), rule)


def test_report_keeps_rule_provisional_and_does_not_select_it():
    rule = published_standard_provisional_rule()
    report = scenario_report({"2026-12-01": Decimal("12")}, [rule])
    assert report["selection"] == "NONE; scenarios are not broker confirmation"
    assert report["rules"][0]["evidence_state"] == "PROVISIONAL_DEMO_APPLICABILITY_UNVERIFIED"
    assert report["rules"][0]["total_commission"] == "60"
