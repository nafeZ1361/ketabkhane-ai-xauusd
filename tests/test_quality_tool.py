import unittest

from scripts.quality import SRC, quality_passed, source_files


class QualityToolTests(unittest.TestCase):
    def test_quality_inventory_and_skip_policy(self):
        relative = {
            path.relative_to(SRC / "xauusd_research").as_posix()
            for path in source_files()
        }
        self.assertIn("indicators/tv_indicators.py", relative)
        self.assertIn("ml_engine/feedback_loop.py", relative)
        self.assertIn("ui/server.py", relative)

        class PassingCase(unittest.TestCase):
            def test_pass(self):
                pass

        class SkippedCase(unittest.TestCase):
            @unittest.skip("synthetic skip-gate regression")
            def test_skip(self):
                pass

        passing = unittest.TestResult()
        unittest.TestLoader().loadTestsFromTestCase(PassingCase).run(passing)
        self.assertTrue(quality_passed(passing, 0.80))

        skipped = unittest.TestResult()
        unittest.TestLoader().loadTestsFromTestCase(SkippedCase).run(skipped)
        self.assertEqual(len(skipped.skipped), 1)
        self.assertFalse(quality_passed(skipped, 0.80))
        self.assertFalse(quality_passed(passing, 0.79))


if __name__ == "__main__":
    unittest.main()
