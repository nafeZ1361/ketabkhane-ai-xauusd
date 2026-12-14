"""Tests for gates-pinned thresholds, the gates.sha256 pin and finite JSON metrics."""

import hashlib
import json
import math
import unittest
from pathlib import Path

from validation.verdict import FAIL, INSUFFICIENT, PASS, evaluate, load_thresholds

ROOT = Path(__file__).resolve().parents[1]


class VerdictGateTests(unittest.TestCase):
    def test_thresholds_come_from_gates_yaml(self):
        thresholds = load_thresholds()
        self.assertEqual(thresholds["min_trades"], 30)
        self.assertEqual(thresholds["pf_min"], 1.0)
        self.assertEqual(thresholds["dd_max"], 1000.0)

    def test_explicit_override_wins(self):
        m = {"trades": 5, "profit_factor": 2.0, "max_drawdown": 1.0}
        self.assertEqual(evaluate(m, min_trades=30), INSUFFICIENT)
        self.assertEqual(evaluate(m, min_trades=3), PASS)

    def test_infinite_pf_is_not_a_crash(self):
        m = {"trades": 40, "profit_factor": float("inf"), "max_drawdown": 10.0}
        self.assertEqual(evaluate(m), PASS)
        m_none = {"trades": 40, "profit_factor": None, "max_drawdown": 10.0}
        self.assertEqual(evaluate(m_none), PASS)

    def test_drawdown_limit_and_pf_limit(self):
        self.assertEqual(evaluate({"trades": 40, "profit_factor": 0.9, "max_drawdown": 1.0}), FAIL)
        self.assertEqual(evaluate({"trades": 40, "profit_factor": 1.5, "max_drawdown": 1001.0}), FAIL)
        self.assertTrue(math.isinf(float("inf")))


class GatesPinTests(unittest.TestCase):
    def test_gates_sha256_matches_config_file(self):
        digest = hashlib.sha256((ROOT / "config" / "gates.yaml").read_bytes()).hexdigest()
        recorded = (ROOT / "validation" / "gates.sha256").read_text(encoding="utf-8").strip()
        self.assertEqual(digest, recorded)

    def test_metrics_are_finite_json(self):
        """Every metric value must be JSON-serialisable with allow_nan=False."""
        from xauusd_research.backtest import compute_metrics

        metrics = compute_metrics([], [0.0])
        json.dumps(metrics, allow_nan=False)


if __name__ == "__main__":
    unittest.main()
