import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from validation.ledger import count
from xauusd_research.schema import iter_candles
from xauusd_research.strategy_generator import generate_and_evaluate

FIXTURE = Path(__file__).resolve().parent / "fixtures" / "synthetic_500.csv"


class A4PipelineTests(unittest.TestCase):
    """AT-A4-03 / AT-A4-04, isolated from local data and tracked evidence."""

    def test_at_a4_03_ten_recorded(self):
        with TemporaryDirectory() as tmp:
            ledger_path = Path(tmp) / "a4_ledger.jsonl"
            with patch("validation.ledger.PATH", ledger_path):
                candles = list(iter_candles(FIXTURE))
                before = count(ledger_path)
                results = generate_and_evaluate(10, seed=11, candles=candles)
                self.assertGreaterEqual(len(results), 5)
                self.assertEqual(count(ledger_path) - before, len(results))

    def test_at_a4_04_verdict_never_none(self):
        with TemporaryDirectory() as tmp:
            ledger_path = Path(tmp) / "a4_ledger.jsonl"
            with patch("validation.ledger.PATH", ledger_path):
                candles = list(iter_candles(FIXTURE))
                for row in generate_and_evaluate(10, seed=13, candles=candles):
                    self.assertIn(row["verdict"], {"PASS", "FAIL", "INSUFFICIENT_EVIDENCE"})


if __name__ == "__main__":
    unittest.main()
