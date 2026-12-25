import unittest
from datetime import datetime
from itertools import islice
from pathlib import Path
from tempfile import TemporaryDirectory

from scripts.make_fixture import write_fixture

from validation.ledger import count
from xauusd_research.schema import iter_candles
from xauusd_research.strategy_generator import generate_and_evaluate

class A4PipelineTests(unittest.TestCase):
    """AT-A4-03 / AT-A4-04 over deterministic synthetic plumbing data."""

    @classmethod
    def setUpClass(cls):
        cls._fixture_dir = TemporaryDirectory(prefix="xauusd-a4-")
        cls.data_path = write_fixture(
            Path(cls._fixture_dir.name) / "sample_300k.tsv",
            rows=300_000,
            seed=20261025,
            start=datetime(2024, 1, 1, 0, 0),
        )

    @classmethod
    def tearDownClass(cls):
        cls._fixture_dir.cleanup()

    def test_at_a4_03_ten_recorded(self):
        candles = list(islice(iter_candles(self.data_path), 20000))
        before = count()
        results = generate_and_evaluate(10, seed=11, candles=candles)
        self.assertGreaterEqual(len(results), 5)
        self.assertEqual(count() - before, len(results))

    def test_at_a4_04_verdict_never_none(self):
        candles = list(islice(iter_candles(self.data_path), 20000))
        for row in generate_and_evaluate(10, seed=13, candles=candles):
            self.assertIn(row["verdict"], {"PASS", "FAIL", "INSUFFICIENT_EVIDENCE"})


if __name__ == "__main__":
    unittest.main()
