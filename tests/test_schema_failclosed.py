import tempfile
import unittest
from pathlib import Path

from xauusd_research.schema import SchemaError, load_candles

HEADER = "DATE,TIME,OPEN,HIGH,LOW,CLOSE,TICKVOL,VOL,SPREAD"
GOOD = "2024.01.02,10:00:00,1800.0,1801.0,1799.0,1800.5,10,0,20"


def write(text):
    tmp = tempfile.TemporaryDirectory()
    path = Path(tmp.name) / "d.csv"
    path.write_text(text, encoding="utf-8")
    return tmp, path


class SchemaFailClosedTests(unittest.TestCase):
    def test_short_row_raises_with_line_number(self):
        tmp, path = write("\n".join([HEADER, GOOD, "2024.01.02,10:01:00,1800.0"]) + "\n")
        self.addCleanup(tmp.cleanup)
        with self.assertRaisesRegex(SchemaError, "line 3"):
            load_candles(path)

    def test_trailing_empty_delimiters_accepted(self):
        tmp, path = write("\n".join([HEADER, GOOD + ",", GOOD.replace("10:00", "10:01") + ",,"]) + "\n")
        self.addCleanup(tmp.cleanup)
        self.assertEqual(len(load_candles(path)), 2)

    def test_long_row_raises(self):
        tmp, path = write("\n".join([HEADER, GOOD + ",EXTRA"]) + "\n")
        self.addCleanup(tmp.cleanup)
        with self.assertRaises(SchemaError):
            load_candles(path)

    def test_duplicate_header_rejected(self):
        tmp, path = write("\n".join([HEADER + ",VOL", GOOD + ",0"]) + "\n")
        self.addCleanup(tmp.cleanup)
        with self.assertRaisesRegex(SchemaError, "duplicate"):
            load_candles(path)

    def test_blank_lines_still_allowed(self):
        tmp, path = write("\n".join([HEADER, GOOD, "", GOOD.replace("10:00", "10:01")]) + "\n")
        self.addCleanup(tmp.cleanup)
        self.assertEqual(len(load_candles(path)), 2)


if __name__ == "__main__":
    unittest.main()
