"""Tests for the research dataset builder.

The builder is the only place where a server clock is turned into UTC and where
M1 becomes M5, so the tests pin: the row parser, the conversion in both DST
regimes, the round-trip proof, the day grouping that keeps buckets whole, and a
full end-to-end build on a tiny synthetic file that must leave the source
untouched.
"""

from __future__ import annotations

import hashlib
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

import pytest

from scripts import build_research_dataset as builder
from guardian.domain.market.broker_clock import BrokerClock

HEADER = "<DATE>\t<TIME>\t<OPEN>\t<HIGH>\t<LOW>\t<CLOSE>\t<TICKVOL>\t<VOL>\t<SPREAD>"


def row(day: str, clock: str, price: float = 1500.0, spread: int = 12) -> str:
    return f"{day}\t{clock}\t{price}\t{price + 0.5}\t{price - 0.5}\t{price + 0.2}\t7\t0\t{spread}"


def write_tsv(path: Path, rows: list[str]) -> Path:
    path.write_text("\n".join([HEADER, *rows]) + "\n", encoding="utf-8", newline="")
    return path


# --- parsing --------------------------------------------------------------


def test_header_and_blank_lines_are_skipped() -> None:
    assert builder.parse_row(HEADER) is None
    assert builder.parse_row("") is None
    assert builder.parse_row("\r\n") is None


def test_valid_row_is_parsed() -> None:
    parsed = builder.parse_row(row("2020.01.15", "12:00:00"))
    assert parsed is not None
    assert (parsed.day, parsed.clock) == ("2020.01.15", "12:00:00")
    assert parsed.open == 1500.0 and parsed.high == 1500.5 and parsed.low == 1499.5
    assert parsed.tick_volume == 7 and parsed.spread == 12


def test_short_row_raises() -> None:
    with pytest.raises(ValueError):
        builder.parse_row("2020.01.15\t12:00:00\t1500.0")


# --- clock conversion -----------------------------------------------------


def test_server_epoch_is_naive_by_design() -> None:
    parsed = builder.parse_row(row("2020.01.15", "12:00:00"))
    assert parsed is not None
    expected = datetime(2020, 1, 15, 12, 0, tzinfo=timezone.utc).timestamp()
    assert builder.server_epoch(parsed) == int(expected)


def test_winter_conversion_uses_two_hours() -> None:
    epoch = int(datetime(2020, 1, 15, 12, 0, tzinfo=timezone.utc).timestamp())
    assert builder.to_utc(epoch).isoformat() == "2020-01-15T10:00:00+00:00"


def test_summer_conversion_uses_three_hours() -> None:
    epoch = int(datetime(2020, 7, 15, 12, 0, tzinfo=timezone.utc).timestamp())
    assert builder.to_utc(epoch).isoformat() == "2020-07-15T09:00:00+00:00"


def test_conversion_round_trips_to_the_raw_stamp_all_year() -> None:
    clock = BrokerClock()
    for month in range(1, 13):
        for day in (1, 15, 28):
            epoch = int(datetime(2020, month, day, 3, 7, 0, tzinfo=timezone.utc).timestamp())
            utc = builder.to_utc(epoch, clock)
            back = builder.back_to_server(utc, clock)
            assert back.timestamp() == epoch, f"{month}: {back} != {epoch}"


def test_dst_boundary_is_handled_at_the_switch_instant() -> None:
    clock = BrokerClock()
    # EU clocks jump 02:00 -> 03:00 on the last Sunday of March, so 01:30 server
    # that day is still winter time and 04:00 is already summer time.
    before = int(datetime(2020, 3, 29, 1, 30, tzinfo=timezone.utc).timestamp())
    after = int(datetime(2020, 3, 29, 4, 0, tzinfo=timezone.utc).timestamp())
    assert clock.offset_for(builder.to_utc(before, clock)) == clock.winter_offset_s
    assert clock.offset_for(builder.to_utc(after, clock)) == clock.summer_offset_s


# --- digests and grouping -------------------------------------------------


def test_bar_digest_is_stable_and_sensitive() -> None:
    args = ("XAUUSD.", "M1", "2020-01-15T10:00:00+00:00", (1.0, 2.0, 0.5, 1.5), 7, 12, 0.0)
    assert builder.bar_digest(*args) == builder.bar_digest(*args)
    changed = ("XAUUSD.", "M1", "2020-01-15T10:00:00+00:00", (1.0, 2.0, 0.5, 1.6), 7, 12, 0.0)
    assert builder.bar_digest(*args) != builder.bar_digest(*changed)


def test_day_grouping_never_splits_a_bucket() -> None:
    rows = [
        builder.parse_row(row("2020.01.15", "23:59:00")),
        builder.parse_row(row("2020.01.16", "00:00:00")),
        builder.parse_row(row("2020.01.16", "00:04:00")),
    ]
    groups = list(builder.day_groups(row for row in rows if row is not None))
    assert [[item.clock for item in group] for group in groups] == [
        ["23:59:00"],
        ["00:00:00", "00:04:00"],
    ]


# --- end to end -----------------------------------------------------------


def test_build_imports_both_timeframes_and_leaves_the_source_untouched(tmp_path: Path) -> None:
    rows = []
    for day, price in (("2020.01.15", 1500.0), ("2020.01.16", 1510.0)):
        for minute in range(10):  # 00:00 .. 00:09, one day after the other
            rows.append(row(day, f"00:{minute:02d}:00", price=price + minute))
    tsv = write_tsv(tmp_path / "tiny.tsv", rows)
    digest_before = hashlib.sha256(tsv.read_bytes()).hexdigest()

    db_path = tmp_path / "research.sqlite3"
    summary = builder.build(tsv, db_path, symbol="XAUUSD.", expect_sha256=digest_before)

    assert hashlib.sha256(tsv.read_bytes()).hexdigest() == digest_before, "source file was modified"
    assert summary["source"]["sha256"] == digest_before
    assert summary["bars"]["m1_imported"] == 20
    assert summary["bars"]["m5_resampled"] == 4  # two 5-minute buckets per day
    assert summary["timezone_rule"]["round_trip_failures"] == 0
    assert summary["migrations_applied"] == [1, 2, 3]

    conn = sqlite3.connect(db_path)
    try:
        counts = dict(conn.execute("select timeframe, count(*) from bars group by timeframe").fetchall())
        assert counts == {"M1": 20, "M5": 4}
        first = conn.execute("select time_utc from bars where timeframe='M5' order by time_utc limit 1").fetchone()[0]
        # 2020-01-15 00:00 server is winter time -> 22:00 UTC the previous day
        assert first == "2020-01-14T22:00:00+00:00"
        runs = conn.execute("select status, kind from feed_runs").fetchall()
        assert runs == [("OK", "offline_import")]
    finally:
        conn.close()


def test_build_refuses_a_hash_mismatch(tmp_path: Path) -> None:
    tsv = write_tsv(tmp_path / "tiny.tsv", [row("2020.01.15", "00:00:00")])
    with pytest.raises(SystemExit):
        builder.build(tsv, tmp_path / "x.sqlite3", symbol="XAUUSD.", expect_sha256="0" * 64)
    assert not (tmp_path / "x.sqlite3").exists()


def test_build_preserves_every_source_row(tmp_path: Path) -> None:
    rows = [row("2020.01.15", f"00:{minute:02d}:00") for minute in range(5)]
    tsv = write_tsv(tmp_path / "tiny.tsv", rows)
    summary = builder.build(tsv, tmp_path / "y.sqlite3", symbol="XAUUSD.", expect_sha256="")
    assert summary["bars"]["m1_imported"] == 5
    assert summary["first_utc"] == "2020-01-14T22:00:00+00:00"
    assert summary["last_utc"] == "2020-01-14T22:04:00+00:00"
