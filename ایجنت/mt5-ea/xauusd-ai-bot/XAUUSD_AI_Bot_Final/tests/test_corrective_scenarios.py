"""Corrective-scenario tests for PR #47 fixes.

SCOPE OF VALIDITY (applies to every test in this file): these are Python
simulations of the *documented semantics* of the MQL5 constructs used by
the EA (OrderCalcProfit sign convention, trade retcodes, DEAL_POSITION_ID /
POSITION_IDENTIFIER identity, calendar tri-state). They prove the EA's
*logic rules* (direction, sign, outcome interpretation, identity matching,
no-blind-retry, no-double-count) against those semantics. They do NOT
execute MQL5 against a broker/terminal. Real terminal behaviour requires
MetaEditor + Strategy Tester, which are unavailable in this sandbox and
remain BLOCKED/NOT_VERIFIED (see reports/TEST_REPORT.md).
"""
import math
from pathlib import Path

import pytest

# =========================================================================
# 1) OrderCalcProfit direction & sign (corrective order 1)
#    Documented semantics: profit of a position closed at close_price.
#    BUY:  (close - open) * contract * volume
#    SELL: (open - close) * contract * volume
#    (assumes profit currency == account currency for the simulation;
#     the sign conclusion is independent of any positive conversion factor)
# =========================================================================
def sim_order_calc_profit(order_type, open_price, close_price, volume, contract=100.0):
    if order_type == "BUY":
        return (close_price - open_price) * contract * volume
    return (open_price - close_price) * contract * volume


def calc_lots_fixed(order_type, entry, sl, equity, risk_pct, vol_min, vol_max, vol_step):
    """Mirror of FIXED CalcLots: same-direction OrderCalcProfit, reject >=0."""
    test_vol = vol_step
    profit_at_sl = sim_order_calc_profit(order_type, entry, sl, test_vol)
    if profit_at_sl >= 0:
        return None  # invalid geometry / inverted sign -> reject
    loss_per_lot = abs(profit_at_sl) / test_vol
    if loss_per_lot <= 0:
        return None
    lots_raw = equity * risk_pct / 100.0 / loss_per_lot
    lots = math.floor(lots_raw / vol_step + 1e-9) * vol_step
    lots = round(lots, 8)
    if lots < vol_min - 1e-9:
        return None
    if lots > vol_max:
        lots = round(math.floor(vol_max / vol_step) * vol_step, 8)
    return lots


def calc_lots_old_inverted(order_type, entry, sl, equity, risk_pct, vol_min, vol_max, vol_step):
    """Mirror of the DEFECTIVE version: opposite type passed to OrderCalcProfit."""
    opposite = "SELL" if order_type == "BUY" else "BUY"
    profit_at_sl = sim_order_calc_profit(opposite, entry, sl, vol_step)
    if profit_at_sl >= 0:
        return None
    loss_per_lot = abs(profit_at_sl) / vol_step
    lots = round(math.floor(equity * risk_pct / 100.0 / loss_per_lot / vol_step + 1e-9) * vol_step, 8)
    return lots if lots >= vol_min else None


def test_buy_sl_below_entry_gives_negative_profit():
    p = sim_order_calc_profit("BUY", 2650.0, 2648.0, 1.0)
    assert p < 0 and p == pytest.approx(-200.0)


def test_sell_sl_above_entry_gives_negative_profit():
    p = sim_order_calc_profit("SELL", 2650.0, 2652.0, 1.0)
    assert p < 0 and p == pytest.approx(-200.0)


@pytest.mark.parametrize("order_type,entry,sl", [
    ("BUY", 2650.0, 2648.0),
    ("SELL", 2650.0, 2648.5 - 1.5),  # 2647.0 is below a SELL entry -> profit, invalid for SELL SL
])
def test_both_directions_valid_geometry(order_type, entry, sl):
    if order_type == "SELL":
        sl = 2652.0  # SELL stop-loss must be ABOVE entry
    profit = sim_order_calc_profit(order_type, entry, sl, 1.0)
    assert profit < 0  # a stop-loss is a loss by construction


def test_fixed_calc_lots_both_directions_produce_valid_volume():
    buy = calc_lots_fixed("BUY", 2650.0, 2648.0, 10_000, 0.5, 0.01, 50.0, 0.01)
    sell = calc_lots_fixed("SELL", 2650.0, 2652.0, 10_000, 0.5, 0.01, 50.0, 0.01)
    assert buy == pytest.approx(0.25)   # $50 / $200 per lot
    assert sell == pytest.approx(0.25)


def test_fixed_calc_lots_rejects_invalid_geometry():
    # BUY with SL above entry (would be profit) must be rejected, not traded
    assert calc_lots_fixed("BUY", 2650.0, 2652.0, 10_000, 0.5, 0.01, 50.0, 0.01) is None
    assert calc_lots_fixed("SELL", 2650.0, 2648.0, 10_000, 0.5, 0.01, 50.0, 0.01) is None
    # zero distance
    assert calc_lots_fixed("BUY", 2650.0, 2650.0, 10_000, 0.5, 0.01, 50.0, 0.01) is None


def test_old_inverted_direction_rejected_valid_trades():
    # regression lock: the defective opposite-type call returns positive
    # profit for valid stops (hence rejection) in BOTH directions
    assert sim_order_calc_profit("SELL", 2650.0, 2648.0, 1.0) > 0   # old BUY calc
    assert sim_order_calc_profit("BUY", 2650.0, 2652.0, 1.0) > 0    # old SELL calc
    assert calc_lots_old_inverted("BUY", 2650.0, 2648.0, 10_000, 0.5, 0.01, 50.0, 0.01) is None
    assert calc_lots_old_inverted("SELL", 2650.0, 2652.0, 10_000, 0.5, 0.01, 50.0, 0.01) is None


def test_below_min_volume_rejected_both_directions():
    assert calc_lots_fixed("BUY", 2650.0, 2400.0, 100, 0.5, 0.01, 50.0, 0.01) is None
    assert calc_lots_fixed("SELL", 2650.0, 2900.0, 100, 0.5, 0.01, 50.0, 0.01) is None


# =========================================================================
# 2) Send-outcome interpretation (corrective order 2)
#    Mirror of InterpretSendResult() in the .mq5.
# =========================================================================
SUCCESS, PARTIAL_EXEC, PARTIAL_UNVERIFIED, AMBIGUOUS, FAILED = (
    "SUCCESS", "PARTIAL_EXECUTED", "PARTIAL_UNVERIFIED", "AMBIGUOUS", "FAILED")


def interpret(retcode, kind, order_ticket=0):
    if retcode == "DONE":
        return SUCCESS
    if retcode == "DONE_PARTIAL":
        if kind in ("MARKET_OPEN", "PARTIAL_CLOSE"):
            return PARTIAL_EXEC
        return AMBIGUOUS
    if retcode == "PLACED":
        if kind == "PENDING_PLACE" and order_ticket != 0:
            return SUCCESS
        return AMBIGUOUS
    if retcode == 0 or retcode == "TIMEOUT":
        return AMBIGUOUS
    return FAILED


def partial_close_outcome(retcode, requested, actual_closed):
    """Mirror of CloseByIdentifierPartial volume verification."""
    oc = interpret(retcode, "PARTIAL_CLOSE")
    if oc in (SUCCESS, PARTIAL_EXEC):
        if actual_closed >= requested - 1e-9:
            return SUCCESS  # stage may advance
        return PARTIAL_UNVERIFIED  # stage must NOT advance; cooldown applies
    return oc  # AMBIGUOUS/FAILED: nothing recorded


def test_market_open_placed_is_not_success():
    assert interpret("PLACED", "MARKET_OPEN", order_ticket=777) == AMBIGUOUS


def test_market_open_done_is_success_subject_to_volume():
    assert interpret("DONE", "MARKET_OPEN") == SUCCESS


def test_market_open_done_partial_requires_volume_check():
    assert interpret("DONE_PARTIAL", "MARKET_OPEN") == PARTIAL_EXEC


def test_pending_place_placed_with_ticket_is_success():
    assert interpret("PLACED", "PENDING_PLACE", order_ticket=555) == SUCCESS
    assert interpret("PLACED", "PENDING_PLACE", order_ticket=0) == AMBIGUOUS
    assert interpret("DONE_PARTIAL", "PENDING_PLACE") == AMBIGUOUS


def test_sltp_placed_is_not_success():
    assert interpret("PLACED", "SLTP_MODIFY") == AMBIGUOUS
    assert interpret("DONE", "SLTP_MODIFY") == SUCCESS


def test_timeout_and_zero_retcode_are_ambiguous():
    assert interpret(0, "MARKET_OPEN") == AMBIGUOUS
    assert interpret("TIMEOUT", "PARTIAL_CLOSE") == AMBIGUOUS
    assert interpret("REJECT", "MARKET_OPEN") == FAILED


def test_partial_close_advances_only_on_verified_actual_volume():
    assert partial_close_outcome("DONE", 0.02, 0.02) == SUCCESS
    # DONE_PARTIAL but terminal proves full requested amount closed -> verified
    assert partial_close_outcome("DONE_PARTIAL", 0.02, 0.02) == SUCCESS
    # DONE_PARTIAL with less actually closed -> stage must NOT advance
    assert partial_close_outcome("DONE_PARTIAL", 0.02, 0.01) == PARTIAL_UNVERIFIED
    # PLACED / timeout -> ambiguous, no advancement, cooldown in EA logic
    assert partial_close_outcome("PLACED", 0.02, 0.0) == AMBIGUOUS


def reconcile_stage(init_vol, current_vol, frac1=0.5, frac2=0.5, step=0.01, stored=0):
    # Round-3 corrected mirror: EXACT planned remaining (floored planned
    # closes), epsilon tolerance only -- NO +step tolerance (see
    # test_corrective_round3.py for the mandatory 0.04 case).
    def _planned_close(cur, target):
        close = round(math.floor(target / step + 1e-9) * step, 8)
        if close < 0.01:
            return -1.0
        rem = round(cur - close, 8)
        return close if rem >= 0.01 - 1e-9 else -1.0
    if current_vol > init_vol + 1e-9:
        return stored
    c1 = _planned_close(init_vol, init_vol * frac1)
    rem1 = -1.0 if c1 < 0 else round(init_vol - c1, 8)
    rem2 = -1.0
    if rem1 >= 0:
        desired = init_vol * (frac1 + (1 - frac1) * frac2)
        c2 = _planned_close(rem1, desired - (init_vol - rem1))
        rem2 = -1.0 if c2 < 0 else round(rem1 - c2, 8)
    if rem2 >= 0 and current_vol <= rem2 + 1e-9:
        inferred = 2
    elif rem1 >= 0 and current_vol <= rem1 + 1e-9:
        inferred = max(stored, 1)
    else:
        inferred = stored
    return max(inferred, stored)


def test_stage_reconcile_after_restart():
    # restart between partial1 and full close: persisted stage lost/stale (0),
    # terminal volume 0.06->0.03 proves stage 1 happened
    assert reconcile_stage(0.06, 0.03, stored=0) == 1
    # after partial2: 0.06 -> 0.03 -> 0.015 (step-floored) proves stage 2
    assert reconcile_stage(0.06, 0.02, stored=1) == 2
    # untouched position stays stage 0; stage never moves backwards
    assert reconcile_stage(0.06, 0.06, stored=0) == 0
    assert reconcile_stage(0.06, 0.06, stored=1) == 1


# =========================================================================
# 3) Circuit breaker by POSITION_IDENTIFIER (corrective order 3)
#    Simulated terminal: identifier stable; ticket changes on partial close.
#    DEAL_POSITION_ID == POSITION_IDENTIFIER of the position.
# =========================================================================
class SimTerminal:
    def __init__(self):
        self.positions = {}   # identifier -> {"ticket":..., "volume":...}
        self.deals = []       # each: identifier, ticket_at_deal, profit, commission, swap, fee, kind

    def open(self, identifier, ticket, volume):
        self.positions[identifier] = {"ticket": ticket, "volume": volume}
        self.deals.append(dict(identifier=identifier, profit=0.0, commission=-3.0,
                                swap=0.0, fee=0.0, kind="IN"))

    def partial_close(self, identifier, close_vol, profit, new_ticket, commission=-3.0, swap=-0.5, fee=0.0):
        pos = self.positions[identifier]
        pos["volume"] = round(pos["volume"] - close_vol, 8)
        pos["ticket"] = new_ticket  # ticket CHANGES; identifier does not
        self.deals.append(dict(identifier=identifier, profit=profit, commission=commission,
                                swap=swap, fee=fee, kind="OUT_PARTIAL"))

    def full_close(self, identifier, profit, commission=-3.0, swap=-1.0, fee=-0.2):
        self.deals.append(dict(identifier=identifier, profit=profit, commission=commission,
                                swap=swap, fee=fee, kind="OUT"))
        del self.positions[identifier]


class CircuitBreaker:
    """Mirrors OnTradeTransaction: final-only, identifier-keyed, once-only."""

    def __init__(self, persisted):
        self.persisted = persisted  # shared dict simulates GlobalVariables

    def on_out_deal(self, term, identifier):
        if identifier in self.persisted.get("closed", set()):
            return "ALREADY_COUNTED"
        if identifier in term.positions:
            return "STILL_OPEN"  # partial close: not final
        net = sum(d["profit"] + d["commission"] + d["swap"] + d["fee"]
                  for d in term.deals if d["identifier"] == identifier)
        self.persisted.setdefault("closed", set()).add(identifier)
        streak = self.persisted.get("streak", 0)
        streak = streak + 1 if net < 0 else (0 if net > 0 else streak)
        self.persisted["streak"] = streak
        return ("FINAL", net, streak)


def test_partial_close_not_counted_and_ticket_change_irrelevant():
    term = SimTerminal()
    term.open(identifier=7001, ticket=101, volume=0.10)
    cb = CircuitBreaker({})
    term.partial_close(7001, 0.05, profit=30.0, new_ticket=202)  # ticket 101 -> 202
    assert term.positions[7001]["ticket"] == 202
    assert cb.on_out_deal(term, 7001) == "STILL_OPEN"  # no streak change


def test_full_close_counts_net_once_including_costs():
    term = SimTerminal()
    term.open(7001, 101, 0.10)
    cb = CircuitBreaker({})
    term.partial_close(7001, 0.05, profit=30.0, new_ticket=202, commission=-3.0, swap=-0.5, fee=0.0)
    term.full_close(7001, profit=-40.0)  # default comm -3, swap -1, fee -0.2
    kind, net, streak = cb.on_out_deal(term, 7001)
    assert kind == "FINAL"
    # IN comm -3 ; partial legs +30-3-0.5 ; final -40-3-1-0.2
    assert net == pytest.approx(-3 + 26.5 - 44.2)
    assert streak == 1  # net loss -> streak 1 (partial profit did NOT reset it earlier)


def test_restart_between_partial_and_final_no_double_count():
    persisted = {}
    term = SimTerminal()
    term.open(7001, 101, 0.10)
    term.partial_close(7001, 0.05, profit=-20.0, new_ticket=202)
    cb1 = CircuitBreaker(persisted)
    assert cb1.on_out_deal(term, 7001) == "STILL_OPEN"
    # --- simulated restart: new EA instance, same persisted store ---
    term.full_close(7001, profit=-10.0)
    cb2 = CircuitBreaker(persisted)
    kind, net, streak = cb2.on_out_deal(term, 7001)
    assert kind == "FINAL" and streak == 1
    # replayed transaction after restart must not double-count
    assert cb2.on_out_deal(term, 7001) == "ALREADY_COUNTED"
    assert persisted["streak"] == 1


def test_multiple_deals_same_identifier_aggregated():
    term = SimTerminal()
    term.open(9001, 55, 0.06)
    term.partial_close(9001, 0.03, profit=5.0, new_ticket=56, commission=-1.0, swap=0.0, fee=0.0)
    term.partial_close(9001, 0.015, profit=4.0, new_ticket=57, commission=-1.0, swap=0.0, fee=0.0)
    term.full_close(9001, profit=3.0, commission=-1.0, swap=0.5, fee=0.0)
    cb = CircuitBreaker({})
    kind, net, streak = cb.on_out_deal(term, 9001)
    assert kind == "FINAL"
    # IN -3 ; +5-1 ; +4-1 ; +3-1+0.5 ; total = -3+4+3+2.5 = 6.5
    assert net == pytest.approx(6.5)
    assert streak == 0  # net win resets


# =========================================================================
# 4) News filter tri-state (corrective order 4)
# =========================================================================
def news_filter(enabled, calendar_count, has_high_in_window=False):
    if not enabled:
        return "OFF"  # intentionally off: entry allowed (distinct from NOT_VERIFIED)
    if calendar_count < 0:
        return "BLOCK"
    if calendar_count == 0:
        return "NOT_VERIFIED"  # cannot distinguish none vs unavailable -> entry blocked
    return "BLOCK" if has_high_in_window else "PASS"


def test_news_filter_zero_events_is_not_verified_not_pass():
    assert news_filter(True, 0) == "NOT_VERIFIED"


def test_news_filter_error_blocks_and_high_event_blocks():
    assert news_filter(True, -1) == "BLOCK"
    assert news_filter(True, 3, has_high_in_window=True) == "BLOCK"
    assert news_filter(True, 3, has_high_in_window=False) == "PASS"


def test_news_filter_off_is_distinct_from_not_verified():
    assert news_filter(False, 0) == "OFF"
    assert news_filter(False, -1) == "OFF"


# =========================================================================
# Static locks on the shipped .mq5 for the corrective rules
# =========================================================================
SRC = Path(__file__).resolve().parent.parent / "src" / "XAUUSD_AI_Bot_Final.mq5"


def src():
    return SRC.read_text(encoding="utf-8")


def test_static_calc_lots_uses_own_direction():
    s = src()
    assert "OrderCalcProfit(orderType, _Symbol, testVol, entryPrice, stopLossPrice, profitAtSL)" in s
    assert "OrderCalcProfit(closeType" not in s


def test_static_placed_not_success_except_pending():
    s = src()
    assert "TRADE_RETCODE_DONE_PARTIAL" in s
    assert "InterpretSendResult" in s
    assert "VerifySendResult" not in s  # old single-verdict helper removed
    assert "PLACED is NOT execution proof" in s


def test_static_position_identifier_everywhere():
    s = src()
    assert s.count("POSITION_IDENTIFIER") >= 5
    assert "SelectPositionByIdentifier(posId)" in s  # circuit breaker identity check
    assert "if(PositionSelectByTicket(posId))" not in s
    assert "DEAL_POSITION_ID" in s


def test_static_news_zero_is_not_verified():
    s = src()
    assert "FILTER_NOT_VERIFIED" in s
    assert "NEWS FILTER NOT_VERIFIED" in s
    assert "cannot distinguish" in s


def test_static_partial_close_volume_verified_and_cooldown():
    s = src()
    assert "CloseByIdentifierPartial" in s
    assert "actualClosedOut >= closeVolume" in s
    assert "PartialCooldownUntil" in s
    assert "ReconcileStageFromVolume" in s
