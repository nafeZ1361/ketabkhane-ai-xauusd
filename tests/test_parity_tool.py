import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import check_parity  # noqa: E402

FIXTURE = ROOT / "tests" / "fixtures" / "synthetic_500.csv"


class ParityToolTests(unittest.TestCase):
    def test_default_configuration_passes(self):
        self.assertTrue(check_parity.check(FIXTURE, verbose=False))

    def test_trend_filter_configuration_passes(self):
        self.assertTrue(check_parity.check(FIXTURE, trend_window=50, verbose=False))

    def test_cost_profile_configuration_passes(self):
        profile = ROOT / "config" / "scenario_s1.json"
        self.assertTrue(check_parity.check(FIXTURE, profile_path=profile, verbose=False))


if __name__ == "__main__":
    unittest.main()
