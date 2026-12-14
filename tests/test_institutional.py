import unittest
from datetime import datetime
from xauusd_research.schema import Candle
from xauusd_research.meta_labeling import get_triple_barriers, BarrierEvent
from xauusd_research.regime import calculate_atr, is_major_session
from xauusd_research.fracdiff import get_weights, frac_diff_ffd


class TestInstitutionalEnhancements(unittest.TestCase):
    def setUp(self):
        self.candles = []
        base = 2000.0
        for i in range(100):
            c = Candle(
                time=datetime(2024, 1, 1, 10, i % 60),
                open=base + i * 0.5,
                high=base + i * 0.5 + 1.0,
                low=base + i * 0.5 - 0.5,
                close=base + i * 0.5 + 0.8,
                tickvol=20,
                volume=0,
                spread=30
            )
            self.candles.append(c)

    def test_triple_barriers(self):
        barriers = get_triple_barriers(self.candles, [5, 10, 20], pt_points=100, sl_points=50)
        self.assertEqual(len(barriers), 3)
        self.assertIsInstance(barriers[0], BarrierEvent)
        self.assertIn(barriers[0].barrier_hit, ('profit_take', 'stop_loss', 'time_expiry'))

    def test_regime_and_session(self):
        atr = calculate_atr(self.candles, period=14)
        self.assertIsNotNone(atr[14])
        self.assertTrue(is_major_session(12))
        self.assertFalse(is_major_session(2))

    def test_fracdiff(self):
        weights = get_weights(0.4, 10)
        self.assertEqual(len(weights), 10)
        prices = [c.close for c in self.candles]
        fd = frac_diff_ffd(prices, d=0.4, thres=1e-3)
        self.assertEqual(len(fd), len(prices))
        self.assertIsNotNone(fd[-1])


if __name__ == '__main__':
    unittest.main()


class TestBarrierConvention(unittest.TestCase):
    """Conservative intrabar convention + point_size parameter (DEC-2026-035)."""

    def _candles_with_both_barriers(self):
        from datetime import datetime
        from xauusd_research.schema import Candle
        candles = [
            Candle(datetime(2024, 1, 1, 10, 0), 2000.0, 2000.5, 1999.5, 2000.0),
            Candle(datetime(2024, 1, 1, 10, 1), 2000.0, 2000.5, 1999.5, 2000.0),  # entry bar (next-bar open)
            Candle(datetime(2024, 1, 1, 10, 2), 2000.0, 2003.0, 1997.0, 2000.0),  # touches BOTH PT(+2) and SL(-2)
        ]
        return candles

    def test_same_bar_touch_defaults_to_stop_loss(self):
        candles = self._candles_with_both_barriers()
        events = get_triple_barriers(candles, [0], pt_points=200, sl_points=200)
        self.assertEqual(events[0].barrier_hit, "stop_loss")
        self.assertEqual(events[0].label, 0)
        self.assertEqual(events[0].exit_price, 1998.0)

    def test_pt_first_is_opt_in(self):
        candles = self._candles_with_both_barriers()
        events = get_triple_barriers(candles, [0], pt_points=200, sl_points=200,
                                     assume_intrabar="pt_first")
        self.assertEqual(events[0].barrier_hit, "profit_take")
        self.assertEqual(events[0].label, 1)

    def test_invalid_assumption_rejected(self):
        with self.assertRaises(ValueError):
            get_triple_barriers(self._candles_with_both_barriers(), [0], assume_intrabar="coin_flip")

    def test_point_size_is_parameterised(self):
        candles = self._candles_with_both_barriers()
        # 1.0 point size -> +200/-200 price units: the bar never reaches either barrier
        events = get_triple_barriers(candles, [0], pt_points=200, sl_points=200, point_size=1.0)
        self.assertEqual(events[0].barrier_hit, "time_expiry")
