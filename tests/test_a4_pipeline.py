import tempfile
import unittest
from pathlib import Path
from unittest import mock

import validation.ledger as ledger
from xauusd_research.schema import load_candles
from xauusd_research.strategy_generator import generate_and_evaluate

# Committed synthetic fixture (500 candles, not market data). Using it keeps the
# suite runnable on a clean clone, where data/ is gitignored and absent.
DATA = Path(__file__).resolve().parent / "fixtures" / "synthetic_500.csv"
VALID_VERDICTS = {"PASS", "FAIL", "INSUFFICIENT_EVIDENCE"}


class A4PipelineTests(unittest.TestCase):
    """AT-A4-03 / AT-A4-04.

    The ledger is redirected to a temporary file so that running the suite never
    appends to the tracked docs/evidence/a4_ledger.jsonl (evidence stays append-only
    and only real experiment runs write to it).
    """

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.ledger_path = Path(tmp.name) / "a4_ledger.jsonl"
        patcher = mock.patch.object(ledger, "PATH", self.ledger_path)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.candles = load_candles(DATA)

    def test_at_a4_03_ten_recorded(self):
        before = ledger.count()
        results = generate_and_evaluate(10, seed=11, candles=self.candles)
        self.assertGreaterEqual(len(results), 5)
        self.assertEqual(ledger.count() - before, len(results))

    def test_at_a4_04_verdict_never_none(self):
        for row in generate_and_evaluate(10, seed=13, candles=self.candles):
            self.assertIn(row["verdict"], VALID_VERDICTS)


if __name__ == "__main__":
    unittest.main()
