import unittest

from scripts.quality import SRC, source_files


class QualityToolTests(unittest.TestCase):
    def test_coverage_inventory_includes_every_subpackage(self):
        relative = {
            path.relative_to(SRC / "xauusd_research").as_posix()
            for path in source_files()
        }
        self.assertIn("indicators/tv_indicators.py", relative)
        self.assertIn("ml_engine/feedback_loop.py", relative)
        self.assertIn("ui/server.py", relative)


if __name__ == "__main__":
    unittest.main()
