"""Tests for scripts/run_validation.py — the A2.5 wiring runner (DEC-2026-036)."""

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "tests" / "fixtures" / "synthetic_500.csv"

SPEC = importlib.util.spec_from_file_location("run_validation", ROOT / "scripts" / "run_validation.py")
run_validation_mod = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(run_validation_mod)


class RunValidationTests(unittest.TestCase):
    def _run(self, ledger, out=None, **overrides):
        kwargs = dict(csv_path=FIXTURE, strategy="ma_20_100", train_size=200, test_size=100,
                      step=100, purge=20, embargo=10, seed=7, n_trials=1, m_families=1,
                      ledger_path=ledger, out_path=out)
        kwargs.update(overrides)
        return run_validation_mod.run_validation(**kwargs)

    def test_produces_splits_gates_and_ledger_row(self):
        with tempfile.TemporaryDirectory() as tmp:
            ledger = Path(tmp) / "ledger.jsonl"
            out = Path(tmp) / "report.json"
            report = self._run(ledger, out)
            self.assertGreaterEqual(len(report["splits"]), 2)
            self.assertEqual(report["gates"]["dsr"]["status"], "INACTIVE_N_TOO_SMALL")
            self.assertEqual(report["gates"]["pbo"]["status"], "INACTIVE_M_LESS_THAN_2")
            self.assertEqual(report["gates"]["oos"]["status"], "DEFERRED_NO_VALID_OOS")
            self.assertIn(report["verdict"], {"PASS", "FAIL", "INSUFFICIENT_EVIDENCE"})
            row = json.loads(ledger.read_text(encoding="utf-8").splitlines()[0])
            self.assertEqual(row["seed"], 7)
            self.assertEqual(row["data_sha256"], report["data_sha256"])
            self.assertEqual(len(row["gates_sha256"]), 64)
            self.assertEqual(row["family"], "walk_forward")
            saved = json.loads(out.read_text(encoding="utf-8"))
            self.assertEqual(saved["schema"], "validation-report/v1")

    def test_deterministic_for_fixed_seed(self):
        with tempfile.TemporaryDirectory() as tmp:
            a = self._run(Path(tmp) / "a.jsonl")
            b = self._run(Path(tmp) / "b.jsonl")
        self.assertEqual(a["pooled"], b["pooled"])
        self.assertEqual(a["splits"], b["splits"])
        self.assertEqual(a["ledger_record_hash"], b["ledger_record_hash"])

    def test_pbo_only_when_matrix_supplied(self):
        matrix = [[(i % 5) - 2 + j * 0.1 for j in range(3)] for i in range(64)]
        with tempfile.TemporaryDirectory() as tmp:
            report = self._run(Path(tmp) / "l.jsonl", returns_matrix=matrix,
                               n_trials=12, m_families=3)
        self.assertEqual(report["gates"]["pbo"]["status"], "ACTIVE")
        self.assertIsNotNone(report["gates"]["pbo"]["value"])
        self.assertEqual(report["gates"]["dsr"]["status"], "ACTIVE")
        # no DSR value supplied -> active but value None (fail closed)
        self.assertIsNone(report["gates"]["dsr"]["value"])

    def test_missing_csv_is_an_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(FileNotFoundError):
                self._run(Path(tmp) / "l.jsonl", csv_path=Path(tmp) / "nope.csv")

    def test_bad_decision_rule_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            gates = Path(tmp) / "gates.yaml"
            gates.write_text("bootstrap:\n  block_size: 60\n  decision_rule: point_estimate\n",
                             encoding="utf-8")
            with self.assertRaises(ValueError):
                self._run(Path(tmp) / "l.jsonl", gates_path=gates)


if __name__ == "__main__":
    unittest.main()
