import unittest
from datetime import date, datetime, timedelta

from xauusd_research.schema import Candle
from xauusd_research.validation import resolution_class, validate


def candle(minute, o=10.0, h=11.0, l=9.0, c=10.5):
    return Candle(datetime(2024, 1, 1) + timedelta(minutes=minute), o, h, l, c)


def day_candles(start_date, days, o=10.0, h=11.0, l=9.0, c=10.5):
    return [Candle(datetime.combine(start_date + timedelta(days=i), datetime.min.time()).replace(hour=2),
                   o, h, l, c) for i in range(days)]


def minute_candles(start, minutes):
    return [Candle(start + timedelta(minutes=i), 10.0, 11.0, 9.0, 10.5) for i in range(minutes)]


class ValidationTests(unittest.TestCase):
    def test_clean_series(self):
        report = validate([candle(i) for i in range(5)])
        self.assertFalse(report.fatal)
        self.assertEqual(report.issues, [])
        self.assertEqual(report.rows, 5)

    def test_empty_series_is_fatal(self):
        report = validate([])
        self.assertTrue(report.fatal)
        self.assertEqual(report.codes(), ["EMPTY"])

    def test_duplicate_timestamp_is_fatal(self):
        report = validate([candle(0), candle(0)])
        self.assertTrue(report.fatal)
        self.assertIn("DUPLICATE_TIME", report.codes())

    def test_out_of_order_is_fatal(self):
        report = validate([candle(5), candle(1)])
        self.assertTrue(report.fatal)
        self.assertIn("OUT_OF_ORDER", report.codes())

    def test_bad_ohlc_is_fatal(self):
        report = validate([candle(0, o=10, h=9.5, l=9, c=10)])
        self.assertTrue(report.fatal)
        self.assertIn("BAD_OHLC", report.codes())

    def test_non_positive_price_is_fatal(self):
        report = validate([candle(0, o=0, h=1, l=0, c=0.5)])
        self.assertTrue(report.fatal)
        self.assertIn("NON_POSITIVE_PRICE", report.codes())

    def test_gaps_are_counted(self):
        series = [candle(0), candle(1), candle(2), candle(30), candle(31)]
        self.assertEqual(validate(series).gaps, 1)

    def test_gap_is_not_fatal(self):
        series = [candle(0), candle(1), candle(30)]
        self.assertFalse(validate(series).fatal)

    # --- bar resolution drift ------------------------------------------------

    def test_two_years_same_resolution_is_not_fatal(self):
        series = (day_candles(date(2023, 1, 2), 120) + day_candles(date(2024, 1, 2), 120))
        report = validate(series)
        self.assertFalse(report.fatal)
        self.assertNotIn("MIXED_RESOLUTION", report.codes())
        self.assertEqual(report.resolution[2023]["dominant_seconds"], 86400)

    def test_daily_then_minute_is_fatal(self):
        series = day_candles(date(2023, 1, 2), 120) + minute_candles(datetime(2024, 1, 1), 400)
        report = validate(series)
        self.assertTrue(report.fatal)
        self.assertIn("MIXED_RESOLUTION", report.codes())
        message = [i.message for i in report.issues if i.code == "MIXED_RESOLUTION"][0]
        self.assertIn("daily", message)
        self.assertIn("minute", message)

    def test_single_year_series_is_not_judged(self):
        report = validate(minute_candles(datetime(2024, 1, 1), 400))
        self.assertFalse(report.fatal)
        self.assertEqual(set(report.resolution), {2024})

    def test_weekend_gaps_do_not_look_like_mixed_resolution(self):
        series = []
        stamp = datetime(2024, 1, 1, 0, 0)
        for _ in range(10):
            series.extend(minute_candles(stamp, 60))
            stamp += timedelta(minutes=60 * 24 * 5)  # jump over a weekend
        report = validate(series)
        self.assertFalse(report.fatal)
        self.assertNotIn("MIXED_RESOLUTION", report.codes())

    def test_resolution_class_boundaries(self):
        self.assertEqual(resolution_class(60), "minute")
        self.assertEqual(resolution_class(300), "minute")
        self.assertEqual(resolution_class(301), "intraday")
        self.assertEqual(resolution_class(3600), "intraday")
        self.assertEqual(resolution_class(14400), "daily")
        self.assertEqual(resolution_class(86400), "daily")
        self.assertEqual(resolution_class(604800), "multiday")


if __name__ == "__main__":
    unittest.main()
