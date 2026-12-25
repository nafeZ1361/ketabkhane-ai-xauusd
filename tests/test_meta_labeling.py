import unittest
from datetime import datetime, timedelta

from xauusd_research.meta_labeling import get_triple_barriers
from xauusd_research.schema import Candle


def bars(spec):
    """spec: list of (open, high, low, close) starting at index 0."""
    start = datetime(2024, 1, 1)
    return [Candle(start + timedelta(minutes=i), o, h, l, c) for i, (o, h, l, c) in enumerate(spec)]


class TripleBarrierTests(unittest.TestCase):
    def test_profit_take_when_only_upper_barrier_touched(self):
        # signal at 0 -> entry at open of bar 1 = 100.0; PT = +1.0 (pt_points=100, point=0.01)
        c = bars([(100, 100, 100, 100), (100, 100.5, 99.8, 100.2), (100.2, 101.2, 100.1, 101.0)])
        (ev,) = get_triple_barriers(c, [0], pt_points=100, sl_points=50)
        self.assertEqual(ev.barrier_hit, "profit_take")
        self.assertEqual(ev.label, 1)
        self.assertEqual(ev.exit_index, 2)

    def test_stop_loss_when_only_lower_barrier_touched(self):
        c = bars([(100, 100, 100, 100), (100, 100.1, 99.0, 99.2), (99.2, 99.3, 99.1, 99.2)])
        (ev,) = get_triple_barriers(c, [0], pt_points=100, sl_points=50)
        self.assertEqual(ev.barrier_hit, "stop_loss")
        self.assertEqual(ev.label, 0)

    def test_same_bar_both_barriers_resolved_conservatively_as_stop(self):
        # Bar 1 spans both +1.0 and -0.5: intrabar order is unknown, so the stop must win.
        c = bars([(100, 100, 100, 100), (100, 101.5, 99.2, 100.0)])
        (ev,) = get_triple_barriers(c, [0], pt_points=100, sl_points=50)
        self.assertEqual(ev.barrier_hit, "stop_loss")
        self.assertEqual(ev.label, 0)

    def test_time_expiry_label_is_zero(self):
        c = bars([(100, 100, 100, 100)] + [(100, 100.1, 99.9, 100.0)] * 5)
        (ev,) = get_triple_barriers(c, [0], pt_points=100, sl_points=50, max_holding_bars=3)
        self.assertEqual(ev.barrier_hit, "time_expiry")
        self.assertEqual(ev.label, 0)

    def test_point_size_is_a_parameter(self):
        # point_size=0.1 makes pt_points=10 equal +1.0, same as the default 100 * 0.01
        c = bars([(100, 100, 100, 100), (100, 100.5, 99.9, 100.2), (100.2, 101.05, 100.1, 101.0)])
        (ev,) = get_triple_barriers(c, [0], pt_points=10, sl_points=5, point_size=0.1)
        self.assertEqual(ev.barrier_hit, "profit_take")
        self.assertAlmostEqual(ev.exit_price, 101.0)

    def test_last_event_without_next_bar_is_skipped(self):
        c = bars([(100, 100, 100, 100), (100, 100, 100, 100)])
        self.assertEqual(get_triple_barriers(c, [1]), [])


if __name__ == "__main__":
    unittest.main()
