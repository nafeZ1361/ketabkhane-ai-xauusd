import csv
import json
from pathlib import Path

import pytest

from scripts.export_backtest_commission_deals import export_deals


def _write_inputs(tmp_path: Path, trades, lots):
    report = tmp_path / "backtest.json"
    report.write_text(json.dumps({"result": {"trades": trades}}), encoding="utf-8")
    lot_map = tmp_path / "lots.csv"
    with lot_map.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(("trade_index", "volume_lots"))
        writer.writerows(lots)
    return report, lot_map


def test_exports_two_utc_deal_legs_per_trade_with_explicit_volume(tmp_path):
    trades = [{
        "entry_time_utc": "2026-12-01T10:00:00+00:00",
        "exit_time_utc": "2026-12-01T10:15:00+00:00",
    }]
    report, lots = _write_inputs(tmp_path, trades, [(0, "0.03")])
    output = tmp_path / "out" / "deals.csv"

    assert export_deals(report, lots, output) == 1
    with output.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))

    assert len(rows) == 2
    assert [row["deal_leg"] for row in rows] == ["OPEN", "CLOSE"]
    assert [row["volume_lots"] for row in rows] == ["0.03", "0.03"]
    assert [row["time_utc_epoch"] for row in rows] == ["1796119200", "1796120100"]


def test_rejects_missing_lot_mapping(tmp_path):
    report, lots = _write_inputs(tmp_path, [{
        "entry_time_utc": "2026-12-01T10:00:00+00:00",
        "exit_time_utc": "2026-12-01T10:15:00+00:00",
    }], [])
    with pytest.raises(ValueError, match="missing=\[0\]"):
        export_deals(report, lots, tmp_path / "deals.csv")


def test_rejects_naive_timestamps(tmp_path):
    report, lots = _write_inputs(tmp_path, [{
        "entry_time_utc": "2026-12-01T10:00:00",
        "exit_time_utc": "2026-12-01T10:15:00+00:00",
    }], [(0, "0.01")])
    with pytest.raises(ValueError, match="must include a UTC offset"):
        export_deals(report, lots, tmp_path / "deals.csv")


def test_rejects_nonpositive_lots(tmp_path):
    report, lots = _write_inputs(tmp_path, [{
        "entry_time_utc": "2026-12-01T10:00:00+00:00",
        "exit_time_utc": "2026-12-01T10:15:00+00:00",
    }], [(0, "0")])
    with pytest.raises(ValueError, match="positive and finite"):
        export_deals(report, lots, tmp_path / "deals.csv")
