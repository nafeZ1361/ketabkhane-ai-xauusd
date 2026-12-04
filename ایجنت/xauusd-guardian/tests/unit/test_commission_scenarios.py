from decimal import Decimal

import pytest

from guardian.domain.commission_scenarios import (
    CommissionRule,
    aggregate_deal_volumes_by_broker_day,
    broker_day_for_utc,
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


def test_broker_day_uses_2359_cutoff_in_winter():
    from datetime import datetime, timezone

    before = datetime(2026, 12, 1, 21, 58, tzinfo=timezone.utc).timestamp()  # server 23:58
    at = datetime(2026, 12, 1, 21, 59, tzinfo=timezone.utc).timestamp()      # server 23:59
    assert broker_day_for_utc(before) == "2026-11-30"
    assert broker_day_for_utc(at) == "2026-12-01"


def test_broker_day_uses_eu_summer_offset():
    from datetime import datetime, timezone

    at = datetime(2026, 8, 1, 20, 59, tzinfo=timezone.utc).timestamp()  # server 23:59
    assert broker_day_for_utc(at) == "2026-08-01"


def test_open_and_close_deals_are_summed_as_two_sided_volume():
    from datetime import datetime, timezone

    stamp = datetime(2026, 12, 1, 12, 0, tzinfo=timezone.utc).timestamp()
    volumes = aggregate_deal_volumes_by_broker_day([
        {"time_utc_epoch": stamp, "volume_lots": "1.0"},
        {"time_utc_epoch": stamp + 3600, "volume_lots": "1.0"},
    ])
    assert volumes == {"2026-11-30": Decimal("2.0")}


def test_deal_aggregation_rejects_missing_or_negative_fields():
    with pytest.raises(ValueError):
        aggregate_deal_volumes_by_broker_day([{"time_utc_epoch": 1}])
    with pytest.raises(ValueError):
        aggregate_deal_volumes_by_broker_day([{"time_utc_epoch": 1, "volume_lots": "-1"}])
