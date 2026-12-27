import json
import random
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from validation.splits import walk_forward
from xauusd_research.backtest import BacktestResult, run_backtest
from xauusd_research.costs import BrokerProfile, UnknownSpecError
from xauusd_research.report import write_summary
from xauusd_research.schema import Candle, SchemaError, load_candles, normalise_header
from xauusd_research.strategies import StrategySpec
from xauusd_research.stream import run_stream
from xauusd_research.validation import ValidationReport, validate


HEADER = "DATE,TIME,OPEN,HIGH,LOW,CLOSE\n"
BASE_PROFILE = dict(
    profile_id="test", symbol="XAUUSD", contract_size=100.0, point_size=0.01,
    tick_size=0.01, tick_value=1.0, spread_points=20.0, slippage_points=0.0,
    commission_per_lot_round_turn=7.0, lots=0.1, min_lot=0.01, lot_step=0.01,
    verified=False, source="regression-test",
)


def candle_at(minute, open_price=10.0):
    return Candle(
        datetime(2024, 1, 1) + timedelta(minutes=minute),
        open_price, open_price + 1.0, open_price - 1.0, open_price,
    )


class SchemaFailClosedTests(unittest.TestCase):
    def _write(self, directory, body, header=HEADER):
        path = Path(directory) / "input.csv"
        path.write_text(header + body, encoding="utf-8")
        return path

    def test_short_row_is_not_silently_dropped(self):
        with TemporaryDirectory() as tmp:
            path = self._write(tmp, "2024.01.01,00:00:00,10\n")
            with self.assertRaises(SchemaError):
                load_candles(path)

    def test_long_row_is_not_silently_accepted(self):
        with TemporaryDirectory() as tmp:
            path = self._write(tmp, "2024.01.01,00:00:00,10,11,9,10,unexpected\n")
            with self.assertRaises(SchemaError):
                load_candles(path)

    def test_duplicate_normalized_header_is_rejected(self):
        with self.assertRaises(SchemaError):
            normalise_header(["DATE", "TIME", "OPEN", "HIGH", "LOW", "CLOSE", "close"])

    def test_non_finite_csv_numbers_are_rejected(self):
        for value in ("nan", "inf", "-inf"):
            with self.subTest(value=value), TemporaryDirectory() as tmp:
                path = self._write(
                    tmp, f"2024.01.01,00:00:00,{value},11,9,10\n"
                )
                with self.assertRaises(SchemaError):
                    load_candles(path)


class NumericValidationTests(unittest.TestCase):
    def test_non_finite_ohlc_is_fatal_for_directly_constructed_candles(self):
        for value in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(value=value):
                report = validate([Candle(datetime(2024, 1, 1), value, 11, 9, 10)])
                self.assertTrue(report.fatal)
                self.assertIn("NON_FINITE_PRICE", report.codes())


class BrokerProfileValidationTests(unittest.TestCase):
    def test_non_finite_numeric_fields_are_rejected(self):
        fields = (
            "contract_size", "point_size", "tick_size", "tick_value",
            "spread_points", "slippage_points", "commission_per_lot_round_turn",
            "lots", "min_lot", "lot_step", "swap_daily_pct",
        )
        for field in fields:
            for value in (float("nan"), float("inf"), float("-inf")):
                with self.subTest(field=field, value=value):
                    data = dict(BASE_PROFILE)
                    data[field] = value
                    with self.assertRaises(UnknownSpecError):
                        BrokerProfile.from_dict(data)

    def test_verified_flag_must_be_a_boolean(self):
        data = dict(BASE_PROFILE, verified="false")
        with self.assertRaises(UnknownSpecError):
            BrokerProfile.from_dict(data)

    def test_non_mapping_profile_is_rejected_cleanly(self):
        with self.assertRaises(UnknownSpecError):
            BrokerProfile.from_dict([])


class WalkForwardIntegrityTests(unittest.TestCase):
    def test_overlapping_test_windows_are_rejected(self):
        with self.assertRaises(ValueError):
            walk_forward(1000, train_size=200, test_size=100, step=50)

    def test_non_integer_parameters_are_rejected(self):
        cases = (
            {"n": 1000.5}, {"train_size": True}, {"test_size": 100.5},
            {"step": 100.5}, {"purge": "10"}, {"embargo": False},
        )
        for override in cases:
            with self.subTest(override=override):
                params = {"n": 1000, "train_size": 200, "test_size": 100}
                params.update(override)
                with self.assertRaises(ValueError):
                    walk_forward(**params)


class StrictJsonTests(unittest.TestCase):
    def test_summary_uses_json_null_for_non_finite_metric(self):
        result = BacktestResult(
            spec=StrategySpec("test", 2, 4), label="NO_TRADING_COSTS",
            metrics={"profit_factor": float("inf")},
        )
        report = ValidationReport(rows=1)
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "input.csv"
            source.write_text("fixture", encoding="utf-8")
            output = root / "summary.json"
            write_summary(result, report, output, source)
            text = output.read_text(encoding="utf-8")
            self.assertNotIn("Infinity", text)
            payload = json.loads(
                text,
                parse_constant=lambda value: self.fail(f"non-standard JSON constant: {value}"),
            )
            self.assertIsNone(payload["metrics"]["profit_factor"])


class TradeAccountingTests(unittest.TestCase):
    def test_equity_uses_the_same_rounded_pnl_as_trade_ledger(self):
        opens = [11.1096409, 12.6834, 11.3834132, 10.8633226, 10.5309165,
                 11.0720022, 14.6373782, 14.1446002, 14.0332617]
        candles = [candle_at(i, value) for i, value in enumerate(opens)]
        # Isolate accounting from strategy signal generation: two complete trades.
        with patch("xauusd_research.backtest.signals", return_value=[0, 1, 0, -1, 0, 1, 0, -1, 0]):
            result = run_backtest(candles, StrategySpec("test", 2, 3))
        self.assertEqual(len(result.trades), 2)
        self.assertEqual(result.equity[-1], round(sum(t.pnl for t in result.trades), 6))

    def test_fractional_price_batch_and_stream_parity(self):
        rng = random.Random(73)
        closes = [round(10.0 + rng.random() * 5.0, 7) for _ in range(300)]
        candles = [candle_at(i, value) for i, value in enumerate(closes)]
        spec = StrategySpec("test", 2, 3)
        batch = run_backtest(candles, spec)
        streamed = run_stream(candles, spec)
        self.assertEqual(batch.trades, streamed.trades)
        self.assertEqual(batch.equity, streamed.equity)
        self.assertEqual(batch.metrics, streamed.metrics)


if __name__ == "__main__":
    unittest.main()
