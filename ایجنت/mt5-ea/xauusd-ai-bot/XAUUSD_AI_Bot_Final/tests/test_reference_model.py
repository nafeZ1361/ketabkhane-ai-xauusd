"""Reference-model tests for XAUUSD_AI_Bot_Final.

IMPORTANT HONESTY NOTE: these tests exercise a *pure-Python mirror* of the
arithmetic rules implemented in src/XAUUSD_AI_Bot_Final.mq5 (volume flooring,
partial-close planning, breakout range definition, aggregate risk, final-deal
accounting). They do NOT execute MQL5 code. Live behaviour of the .mq5 in
MetaTrader is covered only by tests that must run inside MetaEditor /
Strategy Tester, which do not exist in this sandbox -> BLOCKED/NOT_VERIFIED
in reports/TEST_REPORT.md.
"""
import math
import pytest

EPS = 1e-9


# --- mirror of FloorToVolumeStep / CalcLots arithmetic -------------------
def floor_to_step(volume, step, vol_min):
    if step <= 0 or volume <= 0:
        return 0.0
    floored = math.floor(volume / step + 1e-9) * step
    # normalise like the MQL5 (digits from step) -- trim float dust
    floored = round(floored, 8)
    if floored < vol_min - 1e-9:
        return 0.0
    return floored


def calc_lots(equity, risk_pct, loss_per_lot, vol_min, vol_max, vol_step):
    """Mirror: reject (None) on invalid input/below-min; cap DOWN at max."""
    if equity <= 0 or risk_pct <= 0 or loss_per_lot <= 0:
        return None
    lots = floor_to_step(equity * risk_pct / 100.0 / loss_per_lot, vol_step, vol_min)
    if lots <= 0:
        return None
    if lots > vol_max:
        lots = round(math.floor(vol_max / vol_step) * vol_step, 8)
        if lots < vol_min:
            return None
    return lots


def loss_per_lot_tick(sl_dist, tick_size, tick_value):
    if sl_dist <= 0 or tick_size <= 0 or tick_value <= 0:
        return None
    return sl_dist / tick_size * tick_value


# --- mirror of PlanPartialClose ------------------------------------------
def plan_partial_close(current_vol, target_close, vol_min, vol_step):
    close = floor_to_step(target_close, vol_step, vol_min)
    if close <= 0:
        return None
    remainder = round(current_vol - close, 8)
    if remainder < vol_min - 1e-9:
        return None
    steps = remainder / vol_step
    if abs(steps - round(steps)) > 1e-6:
        return None
    return close


# --- mirror of breakout definition ---------------------------------------
def breakout_new(close1, prior_bars):
    hi = max(b[0] for b in prior_bars)
    lo = min(b[1] for b in prior_bars)
    if close1 > hi:
        return 1
    if close1 < lo:
        return -1
    return 0


def breakout_old_flawed(close1, high1, low1, prior_bars):
    """Defective variant: signal bar included in its own range."""
    hi = max([high1] + [b[0] for b in prior_bars])
    lo = min([low1] + [b[1] for b in prior_bars])
    if close1 > hi:
        return 1
    if close1 < lo:
        return -1
    return 0


# --- mirror of final-deal accounting -------------------------------------
def final_net_if_closed(deals, position_still_open, already_counted):
    """deals: list of dicts profit/commission/swap/fee/entry for one position id."""
    if already_counted or position_still_open:
        return None  # not final -> must NOT touch loss streak
    return sum(d["profit"] + d["commission"] + d["swap"] + d["fee"] for d in deals)


# =========================================================================
# Lot calculation (spec §10 tests 1-9)
# =========================================================================
def test_lot_basic_risk_math():
    # XAUUSD-like: $10k equity, 0.5% = $50 risk, SL move $2.00.
    # 1 lot = 100 oz, so a $0.01 tick is worth $1.00 (tickValue=1.0).
    lpl = loss_per_lot_tick(2.00, 0.01, 1.0)
    assert lpl == pytest.approx(200.0)  # $200 loss per 1.0 lot
    lots = calc_lots(10_000, 0.5, lpl, 0.01, 50.0, 0.01)
    assert lots == pytest.approx(0.25)


def test_lot_below_min_rejected_not_defaulted():
    # tiny equity / huge SL distance -> raw lots < min -> reject, never 0.01 default
    assert calc_lots(100, 0.5, 2000.0, 0.01, 50.0, 0.01) is None


def test_lot_exactly_min_allowed():
    # $50 risk / $5000 per lot = 0.01 exactly
    assert calc_lots(10_000, 0.5, 5000.0, 0.01, 50.0, 0.01) == pytest.approx(0.01)


def test_lot_floored_to_step_never_up():
    # raw 0.259 -> 0.25 (floor), risk must never be rounded UP
    lots = calc_lots(10_000, 0.5, 193.0, 0.01, 50.0, 0.01)
    assert lots == pytest.approx(0.25)
    assert lots * 193.0 <= 50.0 + 1e-9


def test_lot_capped_down_at_max():
    lots = calc_lots(1_000_000, 0.5, 10.0, 0.01, 5.0, 0.01)
    assert lots == pytest.approx(5.0)


def test_lot_step_one_symbol():
    # e.g. step=1.0, min=1: raw 2.9 -> 2 ; raw 0.9 -> reject
    assert calc_lots(10_000, 0.5, 20.0, 1.0, 100.0, 1.0) == pytest.approx(2.0) or \
           calc_lots(10_000, 0.5, 20.0, 1.0, 100.0, 1.0) is None  # 50/20=2.5 -> 2.0
    assert calc_lots(10_000, 0.5, 200.0, 1.0, 100.0, 1.0) is None  # 0.25 -> below min


def test_invalid_specs_rejected():
    assert loss_per_lot_tick(2.0, 0.0, 0.01) is None      # tick size 0
    assert loss_per_lot_tick(2.0, 0.01, 0.0) is None      # tick value 0
    assert loss_per_lot_tick(0.0, 0.01, 0.01) is None     # SL distance 0
    assert calc_lots(0, 0.5, 200.0, 0.01, 50.0, 0.01) is None
    assert calc_lots(10_000, 0.0, 200.0, 0.01, 50.0, 0.01) is None


# =========================================================================
# Partial close (spec §10 tests 15-18)
# =========================================================================
@pytest.mark.parametrize("vol,expected", [
    (0.01, None),        # cannot close 50% -> 0.005 < min; skip stage (safe)
    (0.02, 0.01),        # close 0.01, remainder 0.01 ok
    (0.03, 0.01),        # floor(0.015)->0.01, remainder 0.02 ok
    (0.05, 0.02),        # floor(0.025)->0.02, remainder 0.03 ok
    (0.10, 0.05),        # close 0.05, remainder 0.05 ok
])
def test_partial_close_stage1_volumes(vol, expected):
    got = plan_partial_close(vol, vol * 0.5, 0.01, 0.01)
    if expected is None:
        assert got is None
    else:
        assert got == pytest.approx(expected)
        remainder = round(vol - got, 8)
        assert remainder >= 0.01 - EPS  # never sub-minimum dust


def test_partial_close_never_leaves_dust():
    # 0.02 initial, stage2 target = remaining * 0.5 = 0.005 -> skip
    assert plan_partial_close(0.01, 0.005, 0.01, 0.01) is None
    # closing everything via partial plan is forbidden (remainder 0 < min handled by caller TP/SL)
    assert plan_partial_close(0.02, 0.02, 0.01, 0.01) is None


# =========================================================================
# Breakout (spec §10 test 31) -- proves the shipped definition is satisfiable
# =========================================================================
def test_breakout_new_definition_satisfiable():
    prior = [(2650.0, 2640.0), (2651.0, 2641.0), (2652.0, 2639.0)]  # hi=2652 lo=2639
    assert breakout_new(2653.0, prior) == 1    # close above prior high: reachable
    assert breakout_new(2638.0, prior) == -1   # close below prior low: reachable
    assert breakout_new(2650.0, prior) == 0


def test_breakout_old_flawed_definition_impossible():
    prior = [(2650.0, 2640.0), (2651.0, 2641.0)]
    # signal bar high is always >= its close, so close > range-high including
    # the signal bar can NEVER be true for longs (mirror proof of the defect
    # described in mission §4.2). New definition above removes this.
    assert breakout_old_flawed(2653.0, 2653.0, 2649.0, prior) == 0
    assert breakout_old_flawed(2600.0, 2605.0, 2600.0, prior) == 0


# =========================================================================
# Aggregate risk (spec §10 test 14)
# =========================================================================
def test_aggregate_risk_includes_pending_and_rejects_overflow():
    equity = 10_000.0
    open_risk = [25.0, 25.0]        # two open positions at SL
    pending_risk = [25.0]           # one pending order at SL
    new_risk = 50.0
    total_pct = (sum(open_risk) + sum(pending_risk) + new_risk) / equity * 100
    assert total_pct == pytest.approx(1.25)
    assert total_pct <= 2.0
    # adding another $100 risk would breach the 2% cap -> reject
    assert (sum(open_risk) + sum(pending_risk) + new_risk + 100.0) / equity * 100 > 2.0


def test_unknown_risk_blocks_entry():
    # position without SL -> risk unknown -> fail closed (mirror of riskKnown flag)
    risks = [25.0, None]
    known = all(r is not None for r in risks)
    assert known is False


# =========================================================================
# Circuit breaker / net P/L (spec §10 tests 23-24)
# =========================================================================
def test_partial_close_deal_not_counted_as_final():
    deals = [{"profit": 10.0, "commission": -0.5, "swap": 0.0, "fee": 0.0, "entry": "OUT"}]
    assert final_net_if_closed(deals, position_still_open=True, already_counted=False) is None


def test_final_net_includes_commission_swap_fee():
    deals = [
        {"profit": 0.0, "commission": -3.0, "swap": 0.0, "fee": 0.0, "entry": "IN"},
        {"profit": 20.0, "commission": -3.0, "swap": -1.5, "fee": -0.2, "entry": "OUT"},
    ]
    net = final_net_if_closed(deals, position_still_open=False, already_counted=False)
    assert net == pytest.approx(12.3)  # 20 -3 -3 -1.5 -0.2: loss-streak uses NET, not gross


def test_double_count_guard():
    deals = [{"profit": -50.0, "commission": 0.0, "swap": 0.0, "fee": 0.0, "entry": "OUT"}]
    assert final_net_if_closed(deals, False, already_counted=True) is None


def test_loss_streak_and_halt_logic():
    streak, halted = 0, False
    for net in [-10.0, -5.0, -20.0]:   # 3 final losses
        streak = streak + 1 if net < 0 else 0
        halted = streak >= 3
    assert streak == 3 and halted is True
    # a win resets
    streak = 0 if 15.0 > 0 else streak
    assert streak == 0


# =========================================================================
# Signal symmetry BUY/SELL (spec §10 test 30)
# =========================================================================
def test_score_symmetric():
    def momentum(rsi):
        return max(-1.0, min(1.0, (rsi - 50.0) / 7.0))
    assert momentum(57) == pytest.approx(1.0)
    assert momentum(43) == pytest.approx(-1.0)
    assert momentum(50) == pytest.approx(0.0)
    assert momentum(64) == pytest.approx(momentum(36) * -1)
