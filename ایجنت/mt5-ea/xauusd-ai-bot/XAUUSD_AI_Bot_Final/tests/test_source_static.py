"""Static source checks on src/XAUUSD_AI_Bot_Final.mq5.

These verify that mandated safeguards are PRESENT in the delivered source
text. They are not a substitute for compilation or Strategy Tester runs.
Missing MetaEditor in this sandbox is reported as NOT_VERIFIED elsewhere.
"""
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent / "src" / "XAUUSD_AI_Bot_Final.mq5"


def src() -> str:
    return SRC.read_text(encoding="utf-8")


def test_live_trading_default_off():
    assert "InpEnableLiveTrading      = false" in src()


def test_every_send_path_uses_ordercheck():
    s = src()
    assert s.count("CheckTradeRequest(") >= 4  # open market, pending, close, SLTP call sites + def
    assert "OrderCheck(req, chk)" in s


def test_retcode_verified_ambiguous_not_success():
    s = src()
    assert "InterpretSendResult" in s
    assert "SEND_AMBIGUOUS" in s
    assert "PLACED is NOT execution proof" in s


def test_lot_calc_uses_ordercalcprofit_and_rejects():
    s = src()
    assert "OrderCalcProfit" in s
    assert "CalcLots reject" in s
    assert "no default lot" in s.lower() or "NO trade (no default lot)" in s


def test_volume_floored_down_not_rounded_up():
    s = src()
    assert "MathFloor(volume / volStep" in s


def test_breakout_excludes_signal_bar():
    s = src()
    # range built from rates[1..lookback] (bars before signal bar at index 0)
    assert "for(int i = 1; i <= InpBreakoutLookback; i++)" in s


def test_signal_uses_closed_bars_shift1():
    s = src()
    assert "GetIndicatorValue(g_emaFastH, 1" in s
    assert "CopyRates(_Symbol, InpSignalTimeframe, 1, need" in s


def test_persisted_state_keys():
    s = src()
    for key in ["PeakEquity", "DayStartEquity", "LossStreak", "HaltUntil",
                "InitRisk", "InitVol", "Stage", "LastSignalBar"]:
        assert key in s, key


def test_final_deal_accounting_includes_costs_and_guard():
    s = src()
    assert "DEAL_COMMISSION" in s and "DEAL_SWAP" in s and "DEAL_FEE" in s
    assert "Closed\" + (string)posId" in s
    assert "SelectPositionByIdentifier(posId)" in s  # partial-close guard by identifier


def test_filters_fail_closed_tri_state():
    s = src()
    assert "FILTER_BLOCK" in s and "FILTER_OFF" in s
    assert "ENTRY BLOCKED: correlation filter" in s
    assert "ENTRY BLOCKED: spread filter" in s


def test_pending_counted_in_book():
    s = src()
    assert "bc.pendingOrders" in s and "aggregateRisk" in s and "riskKnown" in s


def test_score_not_called_probability():
    s = src()
    assert "UNCALIBRATED" in s
    assert "not a probability" in s.lower() or "NOT a statistical probability" in s


def test_no_hardcoded_account_or_live_trade():
    s = src()
    # no server-order bypass: sends only through OrderSend after checks
    assert s.count("OrderSend(req, res)") >= 4
