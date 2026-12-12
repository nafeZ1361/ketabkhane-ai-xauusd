from dataclasses import dataclass
from datetime import datetime,timedelta,timezone
from types import SimpleNamespace
import pytest
from guardian.domain.indicators.candles import evaluate_candle_patterns
from guardian.domain.indicators.custom_builder_core import sma,ema,wma,vwma,conditional_ema,conditional_sma,conditional_stdev,true_range,range_size,range_filter
from guardian.domain.indicators.builder_signals import compose_signals
@dataclass(frozen=True)
class Bar:
    time_utc:datetime
    timeframe:object
    open:float
    high:float
    low:float
    close:float
T=SimpleNamespace(minutes=5);S=datetime(2026,12,1,tzinfo=timezone.utc)
def b(i,o,h,l,c):return Bar(S+timedelta(minutes=5*i),T,o,h,l,c)
def test_candle_legacy_hammer_predicate_and_closed_bar():
    x=evaluate_candle_patterns([b(0,.7,1,0,.8)],now=S+timedelta(minutes=5))
    assert x[0].patterns==("HAMMER",)
    with pytest.raises(ValueError,match="forming"):evaluate_candle_patterns([b(0,1,2,0,1)],now=S+timedelta(minutes=4))
def test_candle_prefix_is_independent_of_future():
    p=[b(0,10,11,9,10),b(1,10,11,9,10)]
    full=p+[b(2,10,12,9,11)]
    assert evaluate_candle_patterns(p,now=S+timedelta(minutes=10))==evaluate_candle_patterns(full,now=S+timedelta(minutes=15))[:2]
def test_moving_averages_and_conditional_sampling():
    v=[1.,2.,3.,4.,5.]
    assert sma(v,3)==[None,None,2.,3.,4.]
    # Pins this helper's current SMA-seeded EMA only; Pine v6 ta.ema parity is NOT VERIFIED.
    assert ema(v,3)==[None,None,2.,3.,4.]
    assert wma(v,3)[2:]==pytest.approx([14/6,20/6,26/6])
    assert vwma(v,[1.]*5,3)==sma(v,3)
    assert conditional_ema([2.,4.,8.,10.],[True,False,True,False],3)==[2.,2.,5.,5.]
    assert conditional_sma([2.,4.,8.,10.],[True,False,True,False],2)==[2.,2.,5.,5.]
    assert conditional_stdev([2.,4.,8.,10.],[True,False,True,False],2)==pytest.approx([0.,0.,3.,3.])
def test_range_functions():
    h=[11.,12.,13.];l=[9.,10.,11.];c=[10.,11.,12.]
    assert true_range(h,l,c)==[2.,2.,2.]
    assert range_size(closes=c,highs=h,lows=l,quantity=2,scale="Ticks",period=2,mintick=.01,pointvalue=1)==[.02]*3
    assert range_size(closes=c,highs=h,lows=l,quantity=2,scale="ATR",period=2,mintick=.01,pointvalue=1)[-1]==pytest.approx(4.)
    assert len(range_filter(h,l,[1.]*3)[2])==3
def test_builder_composition_and_expiry():
    s=compose_signals(leading_long=[True,True,False,True],leading_short=[False,False,True,False],confirmations={"ema":([True,False,True,True],[True]*4)},enabled_confirmations=("ema",),alternate_signal=False)
    assert [(x.index,x.direction) for x in s]==[(0,"LONG"),(2,"SHORT"),(3,"LONG")]
    s=compose_signals(leading_long=[True]*4,leading_short=[False]*4,confirmations={},signal_expiry=3,alternate_signal=False)
    assert [x.index for x in s]==[0,1,2]
def test_builder_alternate_and_fail_closed():
    s=compose_signals(leading_long=[True,False,False,True],leading_short=[False,True,False,False],confirmations={},alternate_signal=True)
    assert [(x.index,x.direction) for x in s]==[(1,"SHORT"),(3,"LONG")]
    with pytest.raises(ValueError,match="missing confirmation"):compose_signals(leading_long=[True],leading_short=[False],confirmations={},enabled_confirmations=("missing",))
    with pytest.raises(ValueError,match="simultaneous"):compose_signals(leading_long=[True],leading_short=[True],confirmations={},alternate_signal=False)



def test_non_finite_market_inputs_fail_closed():
    bad = Bar(S, T, 1.0, float("nan"), 0.0, 0.5)
    with pytest.raises(ValueError, match="finite"):
        evaluate_candle_patterns([bad], now=S + timedelta(minutes=5))
    with pytest.raises(ValueError, match="finite"):
        true_range([1.0, float("inf")], [0.0, 0.0], [0.5, 0.5])
    with pytest.raises(ValueError, match="finite"):
        range_filter([1.0, float("nan")], [0.0, 0.0], [0.5, 0.5])
    with pytest.raises(ValueError, match="finite"):
        evaluate_candle_patterns([b(0, 1, 2, 0, 1)], now=S + timedelta(minutes=5), doji_size=float("nan"))


def test_hammer_keeps_source_signed_body():
    # Source: span > 3 * (open - close), not abs(open - close). For this
    # bullish bar the signed expression passes while an abs() rewrite fails.
    result = evaluate_candle_patterns(
        [b(0, 0.61, 1.0, 0.0, 0.99)], now=S + timedelta(minutes=5)
    )
    assert "HAMMER" in result[0].patterns


def test_alternate_mode_suppresses_signals_until_opposite_state():
    # CondIni starts at 0, so a long-only series can never satisfy
    # CondIni[1] == -1 and must emit nothing.
    result = compose_signals(
        leading_long=[True, True, True],
        leading_short=[False, False, False],
        confirmations={},
        alternate_signal=True,
    )
    assert result == []


def test_signal_expiry_is_consecutive_leading_bar_window():
    result = compose_signals(
        leading_long=[True, True, True, True, False, True],
        leading_short=[False] * 6,
        confirmations={},
        signal_expiry=3,
        alternate_signal=False,
    )
    assert [item.index for item in result] == [0, 1, 2, 5]


def test_range_filter_smooth_flag_matches_source_switch():
    highs = [10.0, 10.0, 10.0, 10.0]
    lows = [0.0, 0.0, 0.0, 0.0]
    ranges = [1.0, 9.0, 1.0, 9.0]

    smoothed = range_filter(highs, lows, ranges, smooth_period=3, smooth=True)
    raw = range_filter(highs, lows, ranges, smooth_period=3, smooth=False)

    # Pin the complete smoothed path, including both bands.
    assert smoothed[2] == pytest.approx([1.0, 5.0, 3.0, 4.0])
    assert smoothed[0] == pytest.approx([2.0, 10.0, 6.0, 10.0])
    assert smoothed[1] == pytest.approx([0.0, 0.0, 0.0, -2.0])

    # The default must remain source-compatible with the explicit True path.
    defaulted = range_filter(highs, lows, ranges, smooth_period=3)
    assert defaulted == smoothed

    # Pin the unsmoothed filter and both raw-range bands independently.
    assert raw[2] == pytest.approx([1.0, 1.0, 9.0, 9.0])
    assert raw[0] == pytest.approx([2.0, 10.0, 10.0, 18.0])
    assert raw[1] == pytest.approx([0.0, -8.0, 8.0, 0.0])


def test_range_filter_type2_and_average_filter_source_paths():
    # Type 2 uses the prior filter value for both independent transition tests.
    type2 = range_filter(
        [10.0, 14.0, 16.0, 11.0],
        [0.0, 2.0, 4.0, 0.0],
        [2.0, 2.0, 2.0, 2.0],
        filter_type="Type 2",
    )
    assert type2[2] == pytest.approx([1.0, 13.0, 5.0, 1.0])
    assert type2[0] == pytest.approx([3.0, 15.0, 7.0, 3.0])
    assert type2[1] == pytest.approx([-1.0, 11.0, 3.0, -1.0])

    # Average-filter EMA updates only when the underlying filter changes.
    averaged = range_filter(
        [10.0, 10.0, 20.0, 20.0],
        [0.0, 0.0, 10.0, 10.0],
        [1.0, 1.0, 1.0, 1.0],
        average_filter=True,
        average_period=2,
    )
    assert averaged[2] == pytest.approx([None, 9.0, 15.6666666667, 12.5555555556])
    assert averaged[0] == pytest.approx([None, 10.0, 16.6666666667, 13.5555555556])
    assert averaged[1] == pytest.approx([None, 8.0, 14.6666666667, 11.5555555556])

def test_range_filter_prefix_is_independent_of_future_bars():
    highs = [10.0, 10.0, 10.0, 12.0, 12.0, 11.0]
    lows = [0.0, 0.0, 0.0, 2.0, 2.0, 1.0]
    ranges = [1.0, 3.0, 2.0, 1.0, 4.0, 2.0]

    for filter_type in ("Type 1", "Type 2"):
        for smooth in (True, False):
            for average_filter in (False, True):
                full = range_filter(
                    highs,
                    lows,
                    ranges,
                    filter_type=filter_type,
                    smooth=smooth,
                    smooth_period=3,
                    average_filter=average_filter,
                    average_period=2,
                )
                for stop in range(1, len(highs)):
                    prefix = range_filter(
                        highs[:stop],
                        lows[:stop],
                        ranges[:stop],
                        filter_type=filter_type,
                        smooth=smooth,
                        smooth_period=3,
                        average_filter=average_filter,
                        average_period=2,
                    )
                    for prefix_series, full_series in zip(prefix, full):
                        assert prefix_series == full_series[:stop]
