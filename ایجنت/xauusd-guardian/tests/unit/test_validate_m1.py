"""Tests for the streaming M1 validator.

The validator is the gate between a raw broker export and any backtest, so its
own failure modes matter: it must detect structural damage, must not silently
drop rows, and must produce the same report twice for the same bytes.
"""

from __future__ import annotations

import json
from pathlib import Path

from scripts import validate_m1 as validator

HEADER = "<DATE>\t<TIME>\t<OPEN>\t<HIGH>\t<LOW>\t<CLOSE>\t<TICKVOL>\t<VOL>\t<SPREAD>"


def write(path: Path, rows: list[str]) -> Path:
    path.write_text("\n".join([HEADER, *rows]) + "\n", encoding="utf-8")
    return path


def row(stamp: str, o=1.0, h=2.0, low=0.5, c=1.5, tick=10, vol=1, spread=30) -> str:
    date, time = stamp.split(" ")
    return f"{date}\t{time}\t{o}\t{h}\t{low}\t{c}\t{tick}\t{vol}\t{spread}"


def test_clean_series_passes_and_reports_shape(tmp_path: Path) -> None:
    path = write(tmp_path / "ok.csv", [
        row("2026.01.05 01:00:00"),
        row("2026.01.05 01:01:00"),
        row("2026.01.05 01:02:00"),
    ])
    report = validator.validate(path)
    assert report["status"] == "PASS"
    assert report["rows"] == 3
    assert report["delimiter"] == "tab"
    assert report["first_stamp"] == "2026-01-05 01:00:00"
    assert report["last_stamp"] == "2026-01-05 01:02:00"
    assert report["spread_points"]["p50"] == 30
    assert report["findings"]["must_fix"] == []


def test_duplicate_and_disorder_are_must_fix(tmp_path: Path) -> None:
    path = write(tmp_path / "bad.csv", [
        row("2026.01.05 01:00:00"),
        row("2026.01.05 01:00:00"),
        row("2026.01.05 00:59:00"),
    ])
    report = validator.validate(path)
    assert report["status"] == "FAIL"
    codes = {item["code"] for item in report["findings"]["must_fix"]}
    assert "DUPLICATE_TIMESTAMPS" in codes
    assert "OUT_OF_ORDER" in codes


def test_ohlc_and_spread_violations_are_detected(tmp_path: Path) -> None:
    path = write(tmp_path / "ohlc.csv", [
        row("2026.01.05 01:00:00", o=1.0, h=0.9, low=1.2, c=1.0),
        row("2026.01.05 01:01:00", spread=-5),
        row("2026.01.05 01:02:00", o=-1.0, h=1.0, low=-2.0, c=0.5),
    ])
    report = validator.validate(path)
    codes = {item["code"] for item in report["findings"]["must_fix"]}
    assert "OHLC_VIOLATION" in codes
    assert "NEGATIVE_SPREAD" in codes
    assert "NON_POSITIVE_PRICE" in codes


def test_gaps_are_measured_not_silently_filled(tmp_path: Path) -> None:
    path = write(tmp_path / "gap.csv", [
        row("2026.01.05 01:00:00"),
        row("2026.01.05 01:01:00"),
        row("2026.01.05 02:00:00"),
    ])
    report = validator.validate(path)
    assert report["checks"]["duplicate_timestamps"] == 0
    assert report["gap_buckets"]["5-59m"] == 1
    assert report["largest_gaps"][0]["minutes"] == 59


def test_unparsable_row_counts_as_a_failure_not_a_skip(tmp_path: Path) -> None:
    path = write(tmp_path / "junk.csv", [
        row("2026.01.05 01:00:00"),
        "not\ta\tbar",
    ])
    report = validator.validate(path)
    assert report["status"] == "FAIL"
    assert report["checks"]["parse_failures"] + report["checks"]["short_rows"] >= 1


def test_missing_required_columns_is_unvalidatable(tmp_path: Path) -> None:
    path = tmp_path / "narrow.csv"
    path.write_text("<DATE>\t<TIME>\t<OPEN>\n2026.01.05\t01:00:00\t1.0\n", encoding="utf-8")
    report = validator.validate(path)
    assert report["status"] == "UNVALIDATABLE"


def test_report_is_deterministic_and_serialisable(tmp_path: Path) -> None:
    path = write(tmp_path / "det.csv", [row("2026.01.05 01:00:00"), row("2026.01.05 01:01:00")])
    first = json.dumps(validator.validate(path), sort_keys=True)
    second = json.dumps(validator.validate(path), sort_keys=True)
    assert first == second


def test_cli_writes_report_and_returns_status_code(tmp_path: Path, capsys) -> None:
    path = write(tmp_path / "cli.csv", [row("2026.01.05 01:00:00")])
    out = tmp_path / "report.json"
    code = validator.main([str(path), "--out", str(out), "--sha256"])
    assert code == 0
    body = json.loads(out.read_text(encoding="utf-8"))
    assert body["sha256"]
    assert body["rows"] == 1
    assert validator.main([str(tmp_path / "absent.csv")]) == 3
