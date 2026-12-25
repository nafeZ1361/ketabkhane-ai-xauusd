import json
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory

from xauusd_research.cli import main, run_pipeline
from xauusd_research.schema import SchemaError

FIXTURE = Path(__file__).resolve().parent / "fixtures" / "synthetic_500.csv"
HEADER = "DATE,TIME,OPEN,HIGH,LOW,CLOSE,TICKVOL,VOL,SPREAD\n"


def write_series(path, start, count, step):
    """Write a synthetic series of ``count`` bars with a fixed ``step``."""
    lines = [HEADER]
    price = 1800.0
    stamp = start
    for _ in range(count):
        open_ = price
        close = open_ + (0.5 if _ % 2 else -0.4)
        high = max(open_, close) + 0.2
        low = min(open_, close) - 0.2
        lines.append(f"{stamp:%Y.%m.%d},{stamp:%H:%M:%S},{open_:.2f},{high:.2f},{low:.2f},{close:.2f},10,0,20\n")
        price = close
        stamp += step
    Path(path).write_text("".join(lines), encoding="utf-8")
    return Path(path)


def mixed_file(path):
    """Daily bars in 2023 followed by minute bars in 2024 — two resolutions."""
    daily = []
    price = 1800.0
    stamp = datetime(2023, 1, 2)
    for _ in range(120):
        daily.append((stamp, price, price + 0.5, price - 0.3, price + 0.1))
        price += 0.1
        stamp += timedelta(days=1)
    minute = []
    stamp = datetime(2024, 6, 3, 12, 0)  # 12:00 server time stays inside one UTC date
    for _ in range(400):
        minute.append((stamp, price, price + 0.4, price - 0.4, price - 0.2))
        price -= 0.01
        stamp += timedelta(minutes=1)
    lines = [HEADER]
    for stamp, o, h, l, c in daily + minute:
        lines.append(f"{stamp:%Y.%m.%d},{stamp:%H:%M:%S},{o:.2f},{h:.2f},{l:.2f},{c:.2f},10,0,20\n")
    Path(path).write_text("".join(lines), encoding="utf-8")
    return Path(path)


class CliTests(unittest.TestCase):
    def test_pipeline_runs_end_to_end(self):
        with TemporaryDirectory() as tmp:
            code, payload = run_pipeline(FIXTURE, tmp, "ma_5_20")
            self.assertEqual(code, 0)
            self.assertEqual(payload["status"], "OK")
            self.assertEqual(payload["cost_label"], "NO_TRADING_COSTS")
            for name in ("trades.csv", "summary.json", "manifest.json"):
                self.assertTrue((Path(tmp) / name).is_file(), name)
            summary = json.loads((Path(tmp) / "summary.json").read_text(encoding="utf-8"))
            self.assertEqual(summary["rows"], 500)
            self.assertIn("metrics", summary)

    def test_pipeline_is_deterministic(self):
        with TemporaryDirectory() as a, TemporaryDirectory() as b:
            run_pipeline(FIXTURE, a, "ma_10_50")
            run_pipeline(FIXTURE, b, "ma_10_50")
            self.assertEqual((Path(a) / "trades.csv").read_bytes(), (Path(b) / "trades.csv").read_bytes())

    def test_second_strategy_runs(self):
        with TemporaryDirectory() as tmp:
            code, _ = run_pipeline(FIXTURE, tmp, "ma_20_100")
            self.assertEqual(code, 0)

    def test_invalid_data_is_rejected(self):
        with TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.csv"
            bad.write_text("DATE,TIME,OPEN,HIGH,LOW,CLOSE\n2024.01.01,00:00:00,10,9,11,10\n", encoding="utf-8")
            code, payload = run_pipeline(bad, tmp, "ma_5_20")
            self.assertEqual(code, 2)
            self.assertEqual(payload["status"], "INVALID_DATA")

    def test_main_reports_schema_error(self):
        with TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.csv"
            bad.write_text("X,Y\n1,2\n", encoding="utf-8")
            self.assertEqual(main(["run", "--csv", str(bad), "--out", tmp]), 2)

    def test_main_success_exit_code(self):
        with TemporaryDirectory() as tmp:
            self.assertEqual(main(["run", "--csv", str(FIXTURE), "--out", tmp]), 0)

    def test_mixed_resolution_file_is_rejected(self):
        with TemporaryDirectory() as tmp:
            path = mixed_file(Path(tmp) / "mixed.csv")
            code, payload = run_pipeline(path, Path(tmp) / "out", "ma_5_20")
            self.assertEqual(code, 2)
            self.assertEqual(payload["status"], "INVALID_DATA")
            self.assertIn("MIXED_RESOLUTION", [i["code"] for i in payload["issues"]])
            self.assertFalse((Path(tmp) / "out" / "summary.json").is_file())

    def test_date_range_rescues_mixed_file(self):
        with TemporaryDirectory() as tmp:
            path = mixed_file(Path(tmp) / "mixed.csv")
            code, payload = run_pipeline(path, Path(tmp) / "out", "ma_5_20", start="2024-06-03", end="2024-06-03")
            self.assertEqual(code, 0, payload)
            self.assertEqual(payload["rows"], 400)
            self.assertEqual(payload["date_range"], {"start": "2024-06-03", "end": "2024-06-03"})

    def test_range_drops_out_of_window_bars(self):
        with TemporaryDirectory() as tmp:
            path = write_series(Path(tmp) / "series.csv", datetime(2024, 1, 1, 12, 0), 300, timedelta(minutes=1))
            code, payload = run_pipeline(path, Path(tmp) / "out", "ma_5_20",
                                         start="2024-01-01", end="2024-01-01")
            self.assertEqual(code, 0, payload)
            self.assertEqual(payload["rows"], 300)
            code, payload = run_pipeline(path, Path(tmp) / "out2", "ma_5_20", end="2023-12-31")
            self.assertEqual(payload["status"], "INVALID_DATA")
            self.assertIn("EMPTY", [i["code"] for i in payload["issues"]])

    def test_bad_date_bound_is_schema_error(self):
        with TemporaryDirectory() as tmp:
            with self.assertRaises(SchemaError):
                run_pipeline(FIXTURE, tmp, "ma_5_20", start="01/01/2024")


if __name__ == "__main__":
    unittest.main()
