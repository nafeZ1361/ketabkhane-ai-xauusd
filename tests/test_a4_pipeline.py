import tempfile
import unittest
from pathlib import Path

from validation.ledger import count
from xauusd_research.schema import iter_candles
from xauusd_research.strategy_generator import generate_and_evaluate

# Committed synthetic fixture (tracked in Git). The 300k-row real dataset lives in
# data/ (gitignored) and is absent on a clean checkout/CI, so the A4 pipeline tests
# must not depend on it. Each test writes to a temporary ledger so that test runs
# never append fake trials to docs/evidence/a4_ledger.jsonl (N drives DSR/PBO).
DATA = Path(__file__).resolve().parent / "fixtures" / "synthetic_500.csv"


class A4PipelineTests(unittest.TestCase):
    """AT-A4-03 / AT-A4-04."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.ledger = Path(self._tmp.name) / "a4_ledger_test.jsonl"
        self.candles = list(iter_candles(DATA))

    def tearDown(self):
        self._tmp.cleanup()

    def test_at_a4_03_ten_recorded(self):
        before = count(self.ledger)
        results = generate_and_evaluate(10, seed=11, candles=self.candles, ledger_path=self.ledger)
        self.assertGreaterEqual(len(results), 5)
        self.assertEqual(count(self.ledger) - before, len(results))

    def test_at_a4_04_verdict_never_none(self):
        for row in generate_and_evaluate(10, seed=13, candles=self.candles, ledger_path=self.ledger):
            self.assertIn(row["verdict"], {"PASS", "FAIL", "INSUFFICIENT_EVIDENCE"})


if __name__ == "__main__":
    unittest.main()
