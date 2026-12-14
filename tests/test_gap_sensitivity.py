"""Tests for scripts/gap_sensitivity.py — the DEC-2026-027 implementation."""

import importlib.util
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("gap_sensitivity", ROOT / "scripts" / "gap_sensitivity.py")
gap_mod = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(gap_mod)


class GapSensitivityTests(unittest.TestCase):
    def test_locked_rule_overlap_means_full_is_reference(self):
        full = {"pf_ci": (0.5, 1.5), "sharpe_ci": (-0.1, 0.4)}
        corrected = {"pf_ci": (0.6, 1.6), "sharpe_ci": (-0.05, 0.45)}
        result = gap_mod.verdict_from_intervals(full, corrected)
        self.assertEqual(result["verdict"], "FULL_DATA_IS_REFERENCE")
        self.assertTrue(result["pf_overlap"] and result["sharpe_overlap"])

    def test_disjoint_pf_ci_is_insufficient_evidence(self):
        full = {"pf_ci": (0.5, 0.9), "sharpe_ci": (-0.1, 0.4)}
        corrected = {"pf_ci": (1.1, 1.6), "sharpe_ci": (-0.05, 0.45)}
        result = gap_mod.verdict_from_intervals(full, corrected)
        self.assertEqual(result["verdict"], "INSUFFICIENT_EVIDENCE")
        self.assertFalse(result["pf_overlap"])

    def test_disjoint_sharpe_ci_only_is_insufficient_evidence(self):
        full = {"pf_ci": (0.5, 1.5), "sharpe_ci": (-0.5, -0.1)}
        corrected = {"pf_ci": (0.6, 1.6), "sharpe_ci": (0.1, 0.5)}
        result = gap_mod.verdict_from_intervals(full, corrected)
        self.assertEqual(result["verdict"], "INSUFFICIENT_EVIDENCE")
        self.assertTrue(result["pf_overlap"])
        self.assertFalse(result["sharpe_overlap"])

    def test_prereg_hashes_are_parsed(self):
        hashes = gap_mod.prereg_hashes()
        self.assertEqual(hashes["data_full_sha256"],
                         "e539f77788859c25f6d8b53606f89e7e3531af1c46ff53207d9f0831dc2acb9e")
        self.assertEqual(hashes["data_corrected_sha256"], "TBD")

    def test_execution_is_fail_closed_until_hash_is_registered(self):
        with tempfile.TemporaryDirectory() as tmp:
            a = Path(tmp) / "a.csv"
            b = Path(tmp) / "b.csv"
            a.write_text("x", encoding="utf-8")
            b.write_text("x", encoding="utf-8")
            result = gap_mod.run_comparison(a, b)
        self.assertEqual(result["status"], "PREREG_BLOCKED")
        self.assertEqual(result["verdict"], "INSUFFICIENT_EVIDENCE")

    def test_cli_returns_3_when_blocked(self):
        with tempfile.TemporaryDirectory() as tmp:
            a = Path(tmp) / "a.csv"
            b = Path(tmp) / "b.csv"
            a.write_text("x", encoding="utf-8")
            b.write_text("x", encoding="utf-8")
            code = gap_mod.main(["--full", str(a), "--corrected", str(b)])
        self.assertEqual(code, 3)


if __name__ == "__main__":
    unittest.main()
