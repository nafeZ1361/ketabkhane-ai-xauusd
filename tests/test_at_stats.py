"""AT-STAT-07: statistical validation layer (A2.5 — DEC-2026-025/031/032).

Covers validation/stats.py: PSR/DSR formulas, expected-maximum Sharpe,
CSCV/PBO, moving-block bootstrap CIs, gates parsing and fail-closed
gates evaluation. Stdlib only, deterministic (seeded) where random.
"""

import math
import tempfile
import unittest
from pathlib import Path

from validation.stats import (
    _norm_cdf,
    _norm_ppf,
    dsr,
    expected_max_sharpe,
    gates_report,
    intervals_overlap,
    load_gates,
    moving_block_bootstrap_ci,
    profit_factor,
    psr,
    sharpe,
    pbo_cscv,
)


def _series(n: int, mu: float, sigma: float, seed: int = 7):
    """Deterministic pseudo-normal series (LCG); no numpy."""
    state = seed
    values = []
    for _ in range(n):
        state = (1103515245 * state + 12345) % (1 << 31)
        u1 = (state + 1) / (1 << 31)
        state = (1103515245 * state + 12345) % (1 << 31)
        u2 = (state + 1) / (1 << 31)
        z = math.sqrt(-2.0 * math.log(u1)) * math.cos(2.0 * math.pi * u2)
        values.append(mu + sigma * z)
    return values


class NormTests(unittest.TestCase):
    """AT-STAT-07: normal CDF/PPF primitives."""

    def test_ppf_cdf_roundtrip(self):
        for x in (-3.0, -1.5, -0.5, 0.0, 0.5, 1.5, 2.5):
            self.assertAlmostEqual(_norm_ppf(_norm_cdf(x)), x, places=6)

    def test_ppf_known_values(self):
        self.assertAlmostEqual(_norm_ppf(0.5), 0.0, places=9)
        self.assertAlmostEqual(_norm_ppf(0.975), 1.959964, places=5)
        self.assertAlmostEqual(_norm_ppf(0.99), 2.326348, places=5)

    def test_ppf_rejects_domain(self):
        for p in (0.0, 1.0, -0.1, 1.5):
            with self.assertRaises(ValueError):
                _norm_ppf(p)


class PSRTests(unittest.TestCase):
    """AT-STAT-07: Probabilistic Sharpe Ratio."""

    def test_psr_at_own_sharpe_is_half(self):
        values = _series(500, mu=0.0004, sigma=0.001)
        self.assertAlmostEqual(psr(values, benchmark=sharpe(values)), 0.5, places=9)

    def test_psr_formula_golden(self):
        # independent recomputation of Bailey & Lopez de Prado (2014), eq. PSR
        values = _series(300, mu=0.0006, sigma=0.001, seed=11)
        n = len(values)
        mu = sum(values) / n
        m2 = sum((v - mu) ** 2 for v in values) / n
        m3 = sum((v - mu) ** 3 for v in values) / n
        m4 = sum((v - mu) ** 4 for v in values) / n
        std1 = math.sqrt(sum((v - mu) ** 2 for v in values) / (n - 1))
        sr = mu / std1
        skew = m3 / m2 ** 1.5
        kurt = m4 / m2 ** 2
        expected = 0.5 * (1 + math.erf(((sr - 0.0) * math.sqrt(n - 1) /
                                        math.sqrt(1 - skew * sr +
                                                 ((kurt - 1) / 4) * sr ** 2)) /
                                       math.sqrt(2)))
        self.assertAlmostEqual(psr(values, 0.0), expected, places=12)

    def test_psr_monotone_in_benchmark(self):
        values = _series(400, mu=0.0005, sigma=0.001, seed=3)
        self.assertGreater(psr(values, 0.0), psr(values, 0.1))
        self.assertGreater(psr(values, 0.1), psr(values, 0.3))

    def test_psr_rejects_short_series(self):
        with self.assertRaises(ValueError):
            psr([0.001])


class ExpectedMaxTests(unittest.TestCase):
    """AT-STAT-07: extreme-value benchmark E[max SR]."""

    def test_n_one_is_null_mean(self):
        self.assertEqual(expected_max_sharpe(1, 0.5), 0.0)
        self.assertEqual(expected_max_sharpe(1, 0.5, sr_mean=0.1), 0.1)

    def test_worked_example_n100_sigma_half(self):
        # reference: 0.5 * [(1-g)z1 + g z2] with z1=2.3263, z2=2.6813 -> ~1.27
        self.assertAlmostEqual(expected_max_sharpe(100, 0.5), 1.2657, places=3)

    def test_worked_example_n100_sigma_point15(self):
        # reference worked example: SR0* ~ 0.3797
        self.assertAlmostEqual(expected_max_sharpe(100, 0.15), 0.3797, places=3)

    def test_monotone_in_n_and_sigma(self):
        self.assertLess(expected_max_sharpe(10, 0.3), expected_max_sharpe(50, 0.3))
        self.assertLess(expected_max_sharpe(50, 0.1), expected_max_sharpe(50, 0.5))
        self.assertEqual(expected_max_sharpe(10, 0.0), 0.0)

    def test_guards(self):
        with self.assertRaises(ValueError):
            expected_max_sharpe(0, 0.5)
        with self.assertRaises(ValueError):
            expected_max_sharpe(10, -0.1)


class DSRTests(unittest.TestCase):
    """AT-STAT-07: Deflated Sharpe Ratio."""

    def test_single_trial_equals_psr_at_zero(self):
        values = _series(300, mu=0.0005, sigma=0.001, seed=5)
        self.assertAlmostEqual(dsr(values, [sharpe(values)]), psr(values, 0.0),
                               places=9)

    def test_dsr_falls_as_trials_grow(self):
        values = _series(300, mu=0.0004, sigma=0.001, seed=9)
        trials = [0.0001, 0.0002, 0.0003]
        # symmetric additions: mean held, dispersion (and N) grow -> hurdle rises
        more = trials + [trials[0] - 0.0002, trials[-1] + 0.0002]
        even_more = more + [trials[0] - 0.0004, trials[-1] + 0.0004]
        d1 = dsr(values, trials)
        d2 = dsr(values, more)
        d3 = dsr(values, even_more)
        self.assertGreater(d1, d2)
        self.assertGreater(d2, d3)

    def test_guards(self):
        values = _series(50, mu=0.001, sigma=0.001, seed=2)
        with self.assertRaises(ValueError):
            dsr(values, [])


class ProfitFactorTests(unittest.TestCase):
    def test_basic(self):
        # gains 0.30, losses 0.15 -> PF = 2.0
        self.assertAlmostEqual(profit_factor([0.1, -0.05, 0.2, -0.1]), 2.0)

    def test_no_losses_is_inf(self):
        self.assertEqual(profit_factor([0.1, 0.2]), float("inf"))

    def test_guards(self):
        with self.assertRaises(ValueError):
            profit_factor([])


class PBOTests(unittest.TestCase):
    """AT-STAT-07: CSCV probability of backtest overfitting."""

    @staticmethod
    def _dominance_matrix(rows=240, strategies=4, seed=21):
        # strategy 0: strong positive drift with tiny noise (finite, always
        # IS-best and OOS-best -> PBO must be exactly 0)
        cols = [_series(rows, 0.001, 0.0001, seed)]
        for j in range(1, strategies):
            cols.append(_series(rows, 0.0, 0.002, seed + j))
        return [[cols[j][t] for j in range(strategies)] for t in range(rows)]

    def test_dominant_strategy_never_overfits(self):
        result = pbo_cscv(self._dominance_matrix(), n_splits=8)
        self.assertEqual(result["pbo"], 0.0)
        self.assertEqual(result["selected_lost_share"], 0.0)
        self.assertEqual(result["n_combinations"], 70)  # C(8, 4)
        self.assertNotIn("slope", result)  # deliberately not reported

    def test_combination_counts(self):
        matrix = self._dominance_matrix(rows=120, strategies=3)
        self.assertEqual(pbo_cscv(matrix, n_splits=4)["n_combinations"], 6)
        self.assertEqual(pbo_cscv(matrix, n_splits=6)["n_combinations"], 20)

    def test_pbo_bounds_and_determinism(self):
        matrix = self._dominance_matrix(rows=160, strategies=4, seed=42)
        first = pbo_cscv(matrix, n_splits=8)
        second = pbo_cscv(matrix, n_splits=8)
        self.assertEqual(first, second)
        self.assertGreaterEqual(first["pbo"], 0.0)
        self.assertLessEqual(first["pbo"], 1.0)

    def test_guards(self):
        with self.assertRaises(ValueError):
            pbo_cscv([[0.1, 0.2]])  # single strategy
        with self.assertRaises(ValueError):
            pbo_cscv(self._dominance_matrix(rows=40), n_splits=3)  # odd
        with self.assertRaises(ValueError):
            pbo_cscv([], n_splits=4)
        short = [[0.1, 0.2]] * 6
        with self.assertRaises(ValueError):
            pbo_cscv(short, n_splits=4)  # T too small for 4 blocks x2


class BootstrapTests(unittest.TestCase):
    """AT-STAT-07: moving-block bootstrap CIs (gates: block 60, alpha 0.05)."""

    def test_seeded_determinism_and_ordering(self):
        values = _series(300, mu=0.0004, sigma=0.001, seed=17)
        low1, high1 = moving_block_bootstrap_ci(values, block_size=60,
                                                n_boot=300, seed=42)
        low2, high2 = moving_block_bootstrap_ci(values, block_size=60,
                                                n_boot=300, seed=42)
        self.assertEqual((low1, high1), (low2, high2))
        self.assertLessEqual(low1, high1)

    def test_ci_brackets_point_estimate_on_stable_series(self):
        values = _series(600, mu=0.0005, sigma=0.0008, seed=19)
        low, high = moving_block_bootstrap_ci(values, block_size=60,
                                              n_boot=500, seed=7)
        point = sharpe(values)
        self.assertLessEqual(low, point)
        self.assertGreaterEqual(high, point)

    def test_custom_stat_and_guards(self):
        values = _series(120, mu=0.001, sigma=0.002, seed=4)
        low, high = moving_block_bootstrap_ci(values, stat_fn=profit_factor,
                                              block_size=30, n_boot=200, seed=1)
        self.assertLessEqual(low, high)
        with self.assertRaises(ValueError):
            moving_block_bootstrap_ci(values, block_size=999, seed=1)
        with self.assertRaises(ValueError):
            moving_block_bootstrap_ci([0.1], block_size=1, seed=1)
        with self.assertRaises(ValueError):
            moving_block_bootstrap_ci(values, alpha=1.5, seed=1)

    def test_intervals_overlap(self):
        self.assertTrue(intervals_overlap((0.0, 1.0), (0.5, 2.0)))
        self.assertTrue(intervals_overlap((0.0, 1.0), (1.0, 2.0)))
        self.assertFalse(intervals_overlap((0.0, 1.0), (1.5, 2.0)))


class GatesTests(unittest.TestCase):
    """AT-STAT-07: gates.yaml parsing + fail-closed evaluation."""

    def test_load_real_gates_file(self):
        g = load_gates()
        self.assertEqual(g["dsr"]["status"], "ACTIVE")
        self.assertEqual(g["dsr"]["activation_threshold"], 10)
        self.assertEqual(g["dsr"]["min_allowed"], 0.95)
        self.assertEqual(g["pbo"]["status"], "INACTIVE_M_LESS_THAN_2")
        self.assertEqual(g["pbo"]["activation_threshold"], 2)
        self.assertEqual(g["pbo"]["max_allowed"], 0.20)
        self.assertEqual(g["oos"]["status"], "DEFERRED_NO_VALID_OOS")
        self.assertEqual(g["bootstrap"]["block_size"], 60)
        self.assertEqual(g["bootstrap"]["alpha"], 0.05)
        self.assertEqual(g["bootstrap"]["decision_rule"], "lower_ci_bound")

    def test_report_respects_activation_thresholds(self):
        g = load_gates()
        below = gates_report(n_trials=9, m_families=3, dsr_value=0.99,
                             pbo_value=0.01, gates=g)
        self.assertEqual(below["dsr"]["status"], "INACTIVE_N_TOO_SMALL")
        self.assertIsNone(below["dsr"]["value"])
        self.assertIsNone(below["dsr"]["pass"])
        # DSR active and passing / failing against min_allowed
        ok = gates_report(n_trials=23, m_families=1, dsr_value=0.96, gates=g)
        self.assertTrue(ok["dsr"]["pass"])
        bad = gates_report(n_trials=23, m_families=1, dsr_value=0.94, gates=g)
        self.assertFalse(bad["dsr"]["pass"])
        # PBO inactive with M=1 even if a value is supplied
        m1 = gates_report(n_trials=23, m_families=1, pbo_value=0.10, gates=g)
        self.assertEqual(m1["pbo"]["status"], "INACTIVE_M_LESS_THAN_2")
        self.assertIsNone(m1["pbo"]["value"])
        # PBO active only at M>=2, checked against max_allowed
        m2_ok = gates_report(n_trials=23, m_families=2, pbo_value=0.19, gates=g)
        self.assertTrue(m2_ok["pbo"]["pass"])
        m2_bad = gates_report(n_trials=23, m_families=2, pbo_value=0.21, gates=g)
        self.assertFalse(m2_bad["pbo"]["pass"])

    def test_parser_rejects_unexpected_format(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "gates.yaml"
            path.write_text("dsr:\n  status ACTIVE\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                load_gates(path)
            path.write_text("just_a_line\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                load_gates(path)

    def test_parser_scalar_types(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "gates.yaml"
            path.write_text(
                'top:\n  n: 10\n  x: 0.95\n  s: "ACTIVE"\n  bare: null\n  word: DEFERRED_X\n',
                encoding="utf-8")
            g = load_gates(path)
            self.assertEqual(g["top"]["n"], 10)
            self.assertEqual(g["top"]["x"], 0.95)
            self.assertEqual(g["top"]["s"], "ACTIVE")
            self.assertIsNone(g["top"]["bare"])
            self.assertEqual(g["top"]["word"], "DEFERRED_X")


if __name__ == "__main__":
    unittest.main()
