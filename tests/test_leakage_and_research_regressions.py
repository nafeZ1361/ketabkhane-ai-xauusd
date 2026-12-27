import unittest
from datetime import datetime, timedelta, timezone

from xauusd_research.fracdiff import frac_diff_ffd
from xauusd_research.indicators.tv_indicators import calculate_supertrend
from xauusd_research.meta_labeling import get_triple_barriers
from xauusd_research.ml_engine.feedback_loop import AdaptiveFeedbackLoop, FeedbackLedger, TradeRecord
from xauusd_research.ml_engine.regime_tree import MarketRegime
from xauusd_research.schema import Candle


def make_candles(count=40):
    result = []
    for i in range(count):
        price = 2000.0 + i * 0.5
        spread = 1.0 + (i % 7) * 1.7
        result.append(Candle(
            datetime(2026, 1, 1, tzinfo=timezone.utc) + timedelta(minutes=i),
            price, price + spread, price - spread * 0.8, price + 0.3,
        ))
    return result


class CausalFeatureTests(unittest.TestCase):
    def test_supertrend_prefixes_do_not_depend_on_future_bars(self):
        candles = make_candles()
        full = calculate_supertrend(candles)
        for end in range(1, len(candles) + 1):
            with self.subTest(end=end):
                self.assertEqual(calculate_supertrend(candles[:end]), full[:end])

    def test_fracdiff_prefixes_do_not_depend_on_dataset_length(self):
        values = [2000.0]
        for i in range(1, 80):
            values.append(values[-1] + (0.3 if i % 3 else -0.2))
        full = frac_diff_ffd(values, d=0.4, thres=1e-3)
        for end in range(1, len(values) + 1):
            with self.subTest(end=end):
                self.assertEqual(frac_diff_ffd(values[:end], d=0.4, thres=1e-3), full[:end])

    def test_fractional_difference_numerical_reference(self):
        values = [10.0, 13.0, 11.0, 16.0]
        self.assertEqual(frac_diff_ffd(values, d=1.0), [None, 3.0, -2.0, 5.0])


class ConservativeBarrierTests(unittest.TestCase):
    def test_stop_loss_wins_when_both_barriers_are_touched(self):
        candles = [
            Candle(datetime(2024, 1, 1), 100, 101, 99, 100),
            Candle(datetime(2024, 1, 1, 0, 1), 100, 102, 98, 100),
        ]
        events = get_triple_barriers(candles, [0], pt_points=150, sl_points=100)
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0].barrier_hit, "stop_loss")
        self.assertEqual(events[0].exit_price, 99.0)
        self.assertEqual(events[0].label, 0)

    def test_point_size_is_an_explicit_parameter(self):
        candles = [
            Candle(datetime(2024, 1, 1), 100, 101, 99, 100),
            Candle(datetime(2024, 1, 1, 0, 1), 100, 105, 95, 100),
        ]
        events = get_triple_barriers(
            candles, [0], pt_points=100, sl_points=100,
            max_holding_bars=10, point_size=0.1,
        )
        self.assertEqual(events[0].barrier_hit, "time_expiry")
        self.assertEqual(events[0].exit_price, 100.0)


class FeedbackDenominatorTests(unittest.TestCase):
    def test_adaptation_uses_losses_not_winning_trades_as_denominator(self):
        loop = AdaptiveFeedbackLoop(ledger=FeedbackLedger())
        regimes = [MarketRegime.CHOPPY_RANGE] + [MarketRegime.BULL_TREND] * 3
        records = [TradeRecord(
            trade_id="win", entry_time="00:00", exit_time="01:00", direction=1,
            entry_price=100, exit_price=101, pnl=1, gross_pnl=1, costs=0,
            entry_regime=MarketRegime.BULL_TREND, exit_regime=MarketRegime.BULL_TREND,
            bars_held=10,
        )]
        for i, regime in enumerate(regimes):
            records.append(TradeRecord(
                trade_id=f"loss-{i}", entry_time="02:00", exit_time="03:00", direction=1,
                entry_price=100, exit_price=99, pnl=-1, gross_pnl=-1, costs=0,
                entry_regime=regime, exit_regime=regime, bars_held=10,
            ))
        for record in records:
            loop.diagnose_trade(record)
        before = loop.params.min_trend_confidence
        adapted = loop.adapt_parameters()
        self.assertGreater(adapted.min_trend_confidence, before)


if __name__ == "__main__":
    unittest.main()
