from dataclasses import replace
from decimal import Decimal as D

from scripts.phase12_account_snapshot_contract import (
    AccountSnapshot,
    CashFlow,
    ClosedDeal,
    DENY,
    OpenPosition,
    PendingOrder,
    REVIEW_ONLY,
    SYNTHETIC_SOURCE,
    validate_account_snapshot,
)

NOW = "2026-12-03T10:01:00Z"
TEST_A04_SHA = "sha256:" + "a" * 64
DAY_START = "2026-12-03T00:00:00Z"


def fixtures():
    position = OpenPosition("p-1", "XAUUSD.", "BUY", D("0.10"), D("12"), D("8"))
    pending = PendingOrder("o-1", "XAUUSD.", "SELL", D("0.05"), D("4"))
    deal = ClosedDeal("d-1", "2026-12-03T09:30:00Z", D("30"), D("-1"), D("-0.5"), D("-0.5"))
    flows = (
        CashFlow("cf-1", "2026-12-03T08:00:00Z", "DEPOSIT", D("100")),
        CashFlow("cf-2", "2026-12-03T08:30:00Z", "WITHDRAWAL", D("20")),
        CashFlow("cf-3", "2026-12-02T18:00:00Z", "DEPOSIT", D("500")),
    )
    snapshot = AccountSnapshot(
        account_id="demo-123",
        server="AronMarkets-Demo",
        mode="DEMO",
        currency="USD",
        balance=D("3000"),
        equity=D("3012"),
        day_start_equity=D("2892"),
        day_peak_adjusted_equity=D("2932"),
        non_trading_equity_adjustment=D("0"),
        day_start_non_trading_equity_adjustment=D("0"),
        captured_at_utc=NOW,
        history_start_utc="2026-12-02T00:00:00Z",
        history_end_utc=NOW,
        history_complete=True,
        source=SYNTHETIC_SOURCE,
        authorization_record_sha256=TEST_A04_SHA,
        open_positions=(position,),
        pending_orders=(pending,),
        closed_deals=(deal,),
        cash_flows=flows,
    )
    return snapshot


def validate(snapshot=None, **kwargs):
    return validate_account_snapshot(
        snapshot or fixtures(),
        now_utc=kwargs.get("now_utc", NOW),
        day_start_utc=kwargs.get("day_start_utc", DAY_START),
        max_age_seconds=kwargs.get("max_age_seconds", 120),
        expected_account_id=kwargs.get("expected_account_id", "demo-123"),
        expected_server=kwargs.get("expected_server", "AronMarkets-Demo"),
        expected_symbol=kwargs.get("expected_symbol", "XAUUSD."),
        expected_currency=kwargs.get("expected_currency", "USD"),
        expected_authorization_record_sha256=kwargs.get(
            "expected_authorization_record_sha256", TEST_A04_SHA
        ),
    )


def test_valid_snapshot_reports_distinct_account_and_daily_values():
    result = validate()
    assert result.status == REVIEW_ONLY
    assert result.balance == D("3000")
    assert result.equity == D("3012")
    assert result.open_floating_pnl == D("12")
    assert result.closed_deal_net_pnl_today == D("28")
    assert result.net_daily_pnl_including_open == D("40")


def test_cash_flows_are_reported_separately_and_excluded_from_daily_pnl():
    result = validate()
    assert result.deposit_total == D("100")
    assert result.withdrawal_total == D("20")
    assert result.net_daily_pnl_including_open == D("40")


def test_open_and_pending_order_risk_are_both_aggregated():
    result = validate()
    assert result.open_position_risk == D("8")
    assert result.pending_order_risk == D("4")
    assert result.aggregate_reserved_risk == D("12")


def test_correlated_xauusd_positions_and_pending_orders_are_aggregated():
    s = fixtures()
    p2 = OpenPosition("p-2", "XAUUSD.", "SELL", D("0.03"), D("-2"), D("15"))
    o2 = PendingOrder("o-2", "XAUUSD.", "BUY", D("0.02"), D("9"))
    result = validate(replace(
        s,
        equity=D("3010"),
        open_positions=s.open_positions + (p2,),
        pending_orders=s.pending_orders + (o2,),
    ))
    assert result.status == REVIEW_ONLY
    assert result.open_position_risk == D("23")
    assert result.pending_order_risk == D("13")
    assert result.aggregate_reserved_risk == D("36")


def test_valid_result_never_authorizes_execution():
    assert validate().status == REVIEW_ONLY
    assert validate().status not in {"PASS", "ALLOW", "AUTHORIZED", "EXECUTE"}


def test_wrong_account_or_server_denied():
    assert validate(expected_account_id="other").reason == "ACCOUNT_SCOPE_MISMATCH"
    assert validate(expected_server="Other-Demo").reason == "ACCOUNT_SCOPE_MISMATCH"


def test_live_environment_denied():
    result = validate(replace(fixtures(), mode="LIVE"))
    assert result.status == DENY
    assert result.reason == "ENVIRONMENT_NOT_DEMO"


def test_real_broker_source_denied_in_offline_contract():
    assert validate(replace(fixtures(), source="BROKER")).reason == "SOURCE_NOT_SYNTHETIC_FIXTURE"


def test_stale_snapshot_denied():
    old = replace(fixtures(), captured_at_utc="2026-12-03T09:00:00Z")
    assert validate(old).reason == "ACCOUNT_SNAPSHOT_STALE"


def test_incomplete_history_denied():
    assert validate(replace(fixtures(), history_complete=False)).reason == "DEAL_HISTORY_INCOMPLETE"


def test_balance_equity_mismatch_denied():
    assert validate(replace(fixtures(), equity=D("3001"))).reason == "BALANCE_EQUITY_RECONCILIATION_FAILED"


def test_future_snapshot_denied():
    future = replace(fixtures(), captured_at_utc="2026-12-03T10:02:00Z")
    assert validate(future).reason == "TIMESTAMP_SCOPE_INVALID"


def test_missing_or_naive_timestamp_denied():
    assert validate(replace(fixtures(), captured_at_utc="")).reason == "TIMESTAMP_INVALID"
    assert validate(replace(fixtures(), captured_at_utc="2026-12-03T10:00:00")).reason == "TIMESTAMP_INVALID"


def test_duplicate_open_position_denied():
    s = fixtures()
    assert validate(replace(s, open_positions=s.open_positions * 2)).reason == "DUPLICATE_POSITION_ID"


def test_invalid_or_unknown_open_position_risk_denied():
    s = fixtures()
    bad = replace(s.open_positions[0], risk_to_stop=D("-1"))
    assert validate(replace(s, open_positions=(bad,))).reason == "OPEN_POSITION_INVALID"


def test_missing_stop_risk_denied_as_invalid():
    s = fixtures()
    bad = replace(s.open_positions[0], risk_to_stop=None)
    assert validate(replace(s, open_positions=(bad,))).reason == "OPEN_POSITION_INVALID"


def test_duplicate_pending_order_denied():
    s = fixtures()
    assert validate(replace(s, pending_orders=s.pending_orders * 2)).reason == "DUPLICATE_PENDING_ORDER_ID"


def test_pending_order_without_risk_denied():
    s = fixtures()
    bad = replace(s.pending_orders[0], risk_if_filled=None)
    assert validate(replace(s, pending_orders=(bad,))).reason == "PENDING_ORDER_INVALID"


def test_duplicate_closed_deal_denied():
    s = fixtures()
    assert validate(replace(s, closed_deals=s.closed_deals * 2)).reason == "DUPLICATE_CLOSED_DEAL_ID"


def test_closed_deal_costs_are_included_in_realized_pnl():
    result = validate()
    assert result.closed_deal_net_pnl_today == D("28")
    assert result.realized_loss_in_window == D("0")


def test_cumulative_realized_losses_are_not_offset_by_winning_deals():
    s = fixtures()
    losing = ClosedDeal("d-loss", "2026-12-03T09:40:00Z", D("-20"), D("-1"), D("0"), D("0"))
    winning = ClosedDeal("d-win", "2026-12-03T09:45:00Z", D("100"), D("-1"), D("0"), D("0"))
    result = validate(replace(s, closed_deals=(losing, winning)))
    assert result.closed_deal_net_pnl_today == D("78")
    assert result.realized_loss_in_window == D("21")


def test_invalid_cash_flow_type_denied():
    s = fixtures()
    bad = replace(s.cash_flows[0], kind="TRADING_PROFIT")
    assert validate(replace(s, cash_flows=(bad,))).reason == "CASH_FLOW_KIND_INVALID"


def test_cash_flow_does_not_accept_negative_amount():
    s = fixtures()
    bad = replace(s.cash_flows[0], amount=D("-100"))
    assert validate(replace(s, cash_flows=(bad,))).reason == "CASH_FLOW_AMOUNT_INVALID"


def test_wrong_currency_denied():
    assert validate(expected_currency="EUR").reason == "ACCOUNT_CURRENCY_OR_SYMBOL_SCOPE_MISMATCH"


def test_wrong_symbol_denied():
    assert validate(expected_symbol="XAUUSD").reason == "OPEN_POSITION_INVALID"


def test_boolean_max_age_denied():
    assert validate(max_age_seconds=True).reason == "MAX_AGE_INVALID"


def test_missing_history_start_before_day_boundary_denied():
    s = replace(fixtures(), history_start_utc="2026-12-03T00:30:00Z")
    assert validate(s).reason == "TIMESTAMP_SCOPE_INVALID"



def test_daily_pnl_uses_day_start_equity_and_excludes_prior_day_cash_flows():
    result = validate()
    assert result.net_daily_pnl_including_open == D("40")
    assert result.deposit_total == D("100")
    assert result.withdrawal_total == D("20")


def test_daily_pnl_excludes_change_in_non_trading_equity_adjustment():
    s = replace(
        fixtures(),
        equity=D("3022"),
        non_trading_equity_adjustment=D("10"),
    )
    result = validate(s)
    assert result.net_daily_pnl_including_open == D("40")


def test_daily_pnl_is_not_sum_of_closed_deal_and_current_floating_pnl():
    s = replace(fixtures(), day_start_equity=D("2902"))
    result = validate(s)
    assert result.closed_deal_net_pnl_today == D("28")
    assert result.open_floating_pnl == D("12")
    # Day-start equity attribution is authoritative; summing these components
    # would double-count P/L for positions carried across the day boundary.
    assert result.net_daily_pnl_including_open == D("30")
    assert result.closed_deal_net_pnl_today + result.open_floating_pnl == D("40")



def test_intraday_drawdown_tracks_adjusted_peak_to_current_equity():
    s = replace(fixtures(), day_peak_adjusted_equity=D("2952"))
    result = validate(s)
    assert result.net_daily_pnl_including_open == D("40")
    assert result.intraday_peak_to_current_drawdown == D("20")


def test_intraday_peak_must_not_be_below_current_or_day_start_equity():
    s = replace(fixtures(), day_peak_adjusted_equity=D("2920"))
    assert validate(s).reason == "DAY_PEAK_EQUITY_INCONSISTENT"


def test_invalid_day_start_equity_denied():
    s = replace(fixtures(), day_start_equity=D("-1"))
    assert validate(s).reason == "DAY_START_EQUITY_INVALID"


def test_history_cannot_extend_beyond_snapshot_capture():
    s = replace(fixtures(), history_end_utc="2026-12-03T10:01:01Z")
    assert validate(s).reason == "TIMESTAMP_SCOPE_INVALID"


def test_snapshot_must_bind_to_exact_a04_record_digest():
    assert validate(expected_authorization_record_sha256="sha256:" + "b" * 64).reason == (
        "ACCOUNT_DATA_AUTHORIZATION_PROVENANCE_MISMATCH"
    )


def test_partial_fill_counts_filled_position_and_unfilled_order_remainder():
    s = fixtures()
    filled = replace(
        s.open_positions[0], position_id="partial-filled",
        volume=D("0.04"), risk_to_stop=D("6"),
    )
    remaining = PendingOrder(
        "partial-remainder", "XAUUSD.", "BUY", D("0.06"), D("9")
    )
    result = validate(replace(s, open_positions=(filled,), pending_orders=(remaining,)))
    assert result.status == REVIEW_ONLY
    assert result.open_position_risk == D("6")
    assert result.pending_order_risk == D("9")
    assert result.aggregate_reserved_risk == D("15")


def test_correlated_xauusd_positions_are_summed_not_netted():
    s = fixtures()
    second = OpenPosition(
        "p-2", "XAUUSD.", "SELL", D("0.08"), D("0"), D("11")
    )
    result = validate(replace(s, open_positions=s.open_positions + (second,)))
    assert result.open_position_risk == D("19")
    assert result.pending_order_risk == D("4")
    assert result.aggregate_reserved_risk == D("23")


def test_carried_position_pnl_is_not_double_counted_in_daily_pnl():
    s = fixtures()
    carried = replace(s.open_positions[0], floating_pnl=D("-20"))
    closed = ClosedDeal(
        "d-today", "2026-12-03T09:30:00Z",
        D("102"), D("-1"), D("-1"), D("0"),
    )
    s = replace(
        s, balance=D("3025"), equity=D("3005"),
        day_start_equity=D("3000"), day_peak_adjusted_equity=D("3020"),
        open_positions=(carried,), closed_deals=(closed,), cash_flows=(),
    )
    result = validate(s)
    assert result.closed_deal_net_pnl_today == D("100")
    assert result.open_floating_pnl == D("-20")
    assert result.net_daily_pnl_including_open == D("5")

def test_day_start_after_snapshot_capture_is_denied():
    result = validate(day_start_utc="2026-12-03T10:01:01Z")
    assert result.status == DENY
    assert result.reason == "TIMESTAMP_SCOPE_INVALID"


def test_day_start_equal_to_snapshot_capture_is_valid():
    s = replace(
        fixtures(),
        day_start_equity=D("3012"),
        day_peak_adjusted_equity=D("3012"),
    )
    result = validate(s, day_start_utc=NOW)
    assert result.status == REVIEW_ONLY
    assert result.net_daily_pnl_including_open == D("0")
    assert result.deposit_total == D("0")
