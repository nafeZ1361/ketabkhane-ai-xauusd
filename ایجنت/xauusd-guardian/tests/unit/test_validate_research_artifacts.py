"""Tests for the research-artifact validator's cross-artifact check.

The SQL checks need the real database and are exercised by running the script;
the cross-artifact comparison is pure and is pinned here, including the failure
modes it exists to catch.
"""

from __future__ import annotations

import json
from pathlib import Path

from scripts import validate_research_dataset as validator


def write_artifacts(root: Path, *, trades: int = 3, net: str = "1.5", bars: int = 10, level_net: str = "1.5", level_commission: str = "0") -> None:
    (root / "backtest_reference").mkdir(parents=True, exist_ok=True)
    (root / "lot_commission").mkdir(parents=True, exist_ok=True)
    report = {
        "result": {
            "bars_seen": bars,
            "metrics": {"trade_count": trades, "net_pnl_price_units": net},
            "trades": [{} for _ in range(trades)],
        }
    }
    (root / "backtest_reference" / "report.json").write_text(json.dumps(report), encoding="utf-8")
    lot = {
        "bars": bars,
        "trade_count_reference": trades,
        "levels": [
            {
                "commission_per_round_trip_price_units": level_commission,
                "net_pnl_price_units": level_net,
                "net_pnl_usd_at_lots": "1.50",
            }
        ],
    }
    (root / "lot_commission" / "lot_commission.json").write_text(json.dumps(lot), encoding="utf-8")


def test_matching_artifacts_pass(tmp_path: Path) -> None:
    write_artifacts(tmp_path)
    result = validator.check_cross_artifact(tmp_path)
    assert result["ok"] is True, result["problems"]
    assert result["trades"] == 3
    assert "price units" in result["pnl_unit"]


def test_trade_count_mismatch_is_caught(tmp_path: Path) -> None:
    write_artifacts(tmp_path, trades=3)
    lot_path = tmp_path / "lot_commission" / "lot_commission.json"
    lot = json.loads(lot_path.read_text(encoding="utf-8"))
    lot["trade_count_reference"] = 4
    lot_path.write_text(json.dumps(lot), encoding="utf-8")
    result = validator.check_cross_artifact(tmp_path)
    assert result["ok"] is False
    assert any("trade count" in problem for problem in result["problems"])


def test_net_mismatch_is_caught(tmp_path: Path) -> None:
    write_artifacts(tmp_path, net="1.5", level_net="1.4")
    result = validator.check_cross_artifact(tmp_path)
    assert result["ok"] is False
    assert any("net differs" in problem for problem in result["problems"])


def test_bar_count_mismatch_is_caught(tmp_path: Path) -> None:
    write_artifacts(tmp_path, bars=10)
    lot_path = tmp_path / "lot_commission" / "lot_commission.json"
    lot = json.loads(lot_path.read_text(encoding="utf-8"))
    lot["bars"] = 9
    lot_path.write_text(json.dumps(lot), encoding="utf-8")
    result = validator.check_cross_artifact(tmp_path)
    assert result["ok"] is False
    assert any("bar count" in problem for problem in result["problems"])


def test_non_zero_reference_commission_is_caught(tmp_path: Path) -> None:
    write_artifacts(tmp_path, level_commission="0.01")
    result = validator.check_cross_artifact(tmp_path)
    assert result["ok"] is False
    assert any("zero-commission" in problem for problem in result["problems"])


def test_missing_artifacts_are_reported(tmp_path: Path) -> None:
    result = validator.check_cross_artifact(tmp_path)
    assert result["ok"] is False
    assert "missing" in result["reason"]


def test_artifact_hashing_covers_json_and_markdown(tmp_path: Path) -> None:
    write_artifacts(tmp_path)
    (tmp_path / "note.md").write_text("x", encoding="utf-8")
    (tmp_path / "skip.bin").write_bytes(b"x")
    hashes = validator.hash_artifacts(tmp_path)
    assert "backtest_reference/report.json" in hashes
    assert "note.md" in hashes
    assert "skip.bin" not in hashes
    assert all(len(value) == 64 for value in hashes.values())

def _timestamp_db(path: Path, timestamps: list[str]):
    import sqlite3

    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("CREATE TABLE bars (timeframe TEXT, time_utc TEXT)")
    conn.executemany(
        "INSERT INTO bars (timeframe, time_utc) VALUES ('M1', ?)",
        [(stamp,) for stamp in timestamps],
    )
    conn.commit()
    return conn


def test_source_timestamp_validation_compares_each_row_as_utc(tmp_path: Path) -> None:
    source = tmp_path / "source.tsv"
    source.write_text(
        "<DATE>\t<TIME>\t<OPEN>\n"
        "2020.03.29\t01:30:00\t1500\n"
        "2020.10.25\t01:30:00\t1501\n",
        encoding="utf-8",
    )
    conn = _timestamp_db(
        tmp_path / "timestamps.sqlite3",
        ["2020-03-29T01:30:00+00:00", "2020-10-25T01:30:00+00:00"],
    )
    try:
        result = validator.check_source_timestamps(conn, source, expected_rows=2)
        assert result["ok"] is True
        assert result["source_rows_compared"] == 2
        assert result["mismatch_count"] == 0
    finally:
        conn.close()


def test_source_timestamp_validation_rejects_offset_or_extra_database_rows(tmp_path: Path) -> None:
    source = tmp_path / "source.tsv"
    source.write_text(
        "<DATE>\t<TIME>\t<OPEN>\n"
        "2020.03.29\t01:30:00\t1500\n",
        encoding="utf-8",
    )
    conn = _timestamp_db(
        tmp_path / "timestamps.sqlite3",
        ["2020-03-29T03:30:00+00:00", "2020-03-29T03:31:00+00:00"],
    )
    try:
        result = validator.check_source_timestamps(conn, source, expected_rows=1)
        assert result["ok"] is False
        assert result["mismatch_count"] >= 2
        assert result["extra_database_rows"] is True
    finally:
        conn.close()

