from dataclasses import replace
from decimal import Decimal as D

from scripts.phase12_capital_management import (
    CapitalAllocation,
    CapitalSnapshot,
    DENY,
    REVIEW_ONLY,
    SYNTHETIC_SOURCE,
    calculate_capital_budget,
)


def fixtures():
    snapshot = CapitalSnapshot(
        balance=D("10000"),
        currency="USD",
        captured_at_utc="2026-12-03T10:00:00Z",
    )
    allocation = CapitalAllocation(
        allocation=D("6000"),
        currency="USD",
        reserved=D("1250"),
        policy_id="synthetic-policy-v1",
    )
    return snapshot, allocation


def calculate(snapshot=None, allocation=None, **kwargs):
    s, a = fixtures()
    return calculate_capital_budget(
        snapshot or s,
        allocation or a,
        now_utc=kwargs.get("now_utc", "2026-12-03T10:01:00Z"),
        max_age_seconds=kwargs.get("max_age_seconds", 300),
    )


def test_budget_is_bounded_by_account_balance_and_owner_allocation():
    result = calculate()
    assert result.status == REVIEW_ONLY
    assert result.effective_budget == D("6000")
    assert result.available_allocation == D("4750")


def test_account_balance_is_the_binding_cap_when_lower():
    s, a = fixtures()
    result = calculate(snapshot=replace(s, balance=D("4000")))
    assert result.effective_budget == D("4000")
    assert result.available_allocation == D("2750")


def test_equal_balance_and_allocation():
    s, a = fixtures()
    result = calculate(snapshot=replace(s, balance=D("6000")))
    assert result.effective_budget == D("6000")


def test_zero_reservation_leaves_full_effective_budget():
    s, a = fixtures()
    result = calculate(allocation=replace(a, reserved=D("0")))
    assert result.available_allocation == D("6000")


def test_fully_reserved_budget_has_zero_available_allocation():
    s, a = fixtures()
    result = calculate(allocation=replace(a, reserved=D("6000")))
    assert result.available_allocation == D("0")


def test_reserved_above_owner_allocation_denied():
    s, a = fixtures()
    result = calculate(allocation=replace(a, reserved=D("6001")))
    assert result.status == DENY
    assert result.reason == "RESERVED_EXCEEDS_OWNER_ALLOCATION"


def test_currency_mismatch_denied():
    s, a = fixtures()
    result = calculate(allocation=replace(a, currency="EUR"))
    assert result.reason == "CAPITAL_CURRENCY_MISMATCH"


def test_missing_currency_denied():
    s, a = fixtures()
    result = calculate(snapshot=replace(s, currency=" "))
    assert result.reason == "ACCOUNT_CURRENCY_MISSING"


def test_unapproved_or_live_source_marker_denied():
    s, a = fixtures()
    result = calculate(snapshot=replace(s, source="BROKER_ACCOUNT_BALANCE"))
    assert result.reason == "CAPITAL_SOURCE_NOT_OFFLINE_FIXTURE"


def test_stale_snapshot_denied():
    s, a = fixtures()
    result = calculate(snapshot=replace(s, captured_at_utc="2026-12-03T09:00:00Z"))
    assert result.reason == "CAPITAL_SNAPSHOT_STALE"


def test_future_snapshot_denied():
    s, a = fixtures()
    result = calculate(snapshot=replace(s, captured_at_utc="2026-12-03T10:02:00Z"))
    assert result.reason == "CAPITAL_SNAPSHOT_TIME_INVALID"


def test_naive_timestamp_denied():
    s, a = fixtures()
    result = calculate(snapshot=replace(s, captured_at_utc="2026-12-03T10:00:00"))
    assert result.reason == "CAPITAL_SNAPSHOT_TIME_INVALID"


def test_float_balance_denied():
    s, a = fixtures()
    result = calculate(snapshot=replace(s, balance=10000.0))
    assert result.reason == "ACCOUNT_BALANCE_INVALID"


def test_boolean_is_not_valid_max_age():
    result = calculate(max_age_seconds=True)
    assert result.reason == "CAPITAL_MAX_AGE_INVALID"


def test_nonpositive_balance_denied():
    s, a = fixtures()
    result = calculate(snapshot=replace(s, balance=D("0")))
    assert result.reason == "ACCOUNT_BALANCE_INVALID"


def test_nan_allocation_denied():
    s, a = fixtures()
    result = calculate(allocation=replace(a, allocation=D("NaN")))
    assert result.reason == "OWNER_ALLOCATION_INVALID"


def test_negative_reserved_denied():
    s, a = fixtures()
    result = calculate(allocation=replace(a, reserved=D("-1")))
    assert result.reason == "RESERVED_ALLOCATION_INVALID"


def test_empty_policy_id_denied():
    s, a = fixtures()
    result = calculate(allocation=replace(a, policy_id=" "))
    assert result.reason == "CAPITAL_POLICY_ID_MISSING"


def test_valid_calculation_never_grants_trade_permission():
    result = calculate()
    assert result.status == REVIEW_ONLY
    assert result.status not in {"PASS", "ALLOW", "AUTHORIZED", "EXECUTE"}


def test_missing_snapshot_denied():
    _, a = fixtures()
    result = calculate_capital_budget(
        None, a, now_utc="2026-12-03T10:01:00Z", max_age_seconds=300
    )
    assert result.status == DENY
    assert result.reason == "CAPITAL_SNAPSHOT_INVALID"


def test_source_constant_is_explicitly_synthetic():
    assert SYNTHETIC_SOURCE == "SYNTHETIC_OFFLINE_FIXTURE"
