"""Tests for the coverage gate tool itself (scripts/quality.py)."""

import importlib.util
import os
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("quality_tool", ROOT / "scripts" / "quality.py")
quality_tool = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(quality_tool)


class QualityToolTests(unittest.TestCase):
    def test_scope_covers_subpackages_and_validation(self):
        names = {path.relative_to(ROOT).as_posix() for path in quality_tool.scope_files()}
        self.assertIn("src/xauusd_research/ui/server.py", names)
        self.assertIn("src/xauusd_research/indicators/catalog.py", names)
        self.assertIn("src/xauusd_research/ml_engine/feedback_loop.py", names)
        self.assertIn("validation/stats.py", names)
        self.assertNotIn("tests/test_quality_tool.py", names)

    def test_executable_lines_counts_statements_not_comments(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "sample.py"
            path.write_text("# comment\ndef f():\n    return 1\n\n\n", encoding="utf-8")
            lines = quality_tool.executable_lines(path)
        self.assertIn(2, lines)
        self.assertIn(3, lines)
        self.assertNotIn(1, lines)

    def test_key_is_normalised_absolute_path(self):
        self.assertEqual(quality_tool._key(str(ROOT / "src" / "x.py")),
                         os.path.normcase(os.path.abspath(str(ROOT / "src" / "x.py"))))


if __name__ == "__main__":
    unittest.main()
