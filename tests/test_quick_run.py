"""Tests for quick_run.py — honest exit codes on the synthetic fixture."""

import importlib.util
import io
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("quick_run", ROOT / "quick_run.py")
quick_run = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(quick_run)


class QuickRunTests(unittest.TestCase):
    def test_quick_run_exits_zero_with_trades_on_fixture(self):
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            code = quick_run.main()
        text = buffer.getvalue()
        self.assertEqual(code, 0, text)
        self.assertIn("Trades", text)
        self.assertNotIn("Trades       : 0", text)

    def test_quick_run_declares_shebang(self):
        first_line = (ROOT / "quick_run.py").read_text(encoding="utf-8").splitlines()[0]
        self.assertTrue(first_line.startswith("#!"), first_line)


if __name__ == "__main__":
    unittest.main()
