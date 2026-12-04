"""Tests for the M1 exporter.

The exporter talks to a terminal, so every testable decision lives in a pure
function: rendering, ordering checks, month density and the availability walk.
The terminal itself is replaced by a fake provider, which is also how the
"placeholder history" guard is proved to work.
"""

from __future__ import annotations

from datetime import datetime, timezone

from scripts import export_m1_history as exporter

EPOCH_2017_10_02 = int(datetime(2017, 10, 2, 1, 0, tzinfo=timezone.utc).timestamp())


def bar(minute_offset: int = 0, *, price: float = 1275.5, spread: int = 12) -> dict:
    return {
        "time": EPOCH_2017_10_02 + 60 * minute_offset,
        "open": price,
        "high": price + 0.4,
        "low": price - 0.3,
        "close": price + 0.1,
        "tick_volume": 42,
        "spread": spread,
        "real_volume": 0,
    }


# --- rendering ------------------------------------------------------------


def test_header_matches_the_mt5_export_shape() -> None:
    assert exporter.HEADER.split("\t") == [
        "<DATE>",
        "<TIME>",
        "<OPEN>",
        "<HIGH>",
        "<LOW>",
        "<CLOSE>",
        "<TICKVOL>",
        "<VOL>",
        "<SPREAD>",
    ]


def test_row_renders_server_clock_without_conversion() -> None:
    row = exporter.render_row(bar(), 2)
    day, clock, open_, high, low, close, tickvol, vol, spread = row.split("\t")
    assert (day, clock) == ("2017.10.02", "01:00:00")
    assert (open_, high, low, close) == ("1275.50", "1275.90", "1275.20", "1275.60")
    assert (tickvol, vol, spread) == ("42", "0", "12")


def test_render_respects_digits() -> None:
    row = exporter.render_row(bar(price=2000.123456), 3)
    assert row.split("\t")[2] == "2000.123"


def test_output_is_crlf_with_one_header() -> None:
    text = exporter.build_output([bar(), bar(1)], 2)
    lines = text.split("\r\n")
    assert lines[0] == exporter.HEADER
    assert lines[1].startswith("2017.10.02\t01:00:00")
    assert lines[2].startswith("2017.10.02\t01:01:00")
    assert text.endswith("\r\n")


# --- ordering -------------------------------------------------------------


def test_monotonic_sequence_is_clean() -> None:
    assert exporter.verify_monotonic([bar(0), bar(1), bar(2)]) == []


def test_duplicate_and_backwards_timestamps_are_reported() -> None:
    problems = exporter.verify_monotonic([bar(0), bar(0), bar(-1)])
    assert problems == [1, 2]


def test_empty_sequence_is_clean() -> None:
    assert exporter.verify_monotonic([]) == []


# --- density guard --------------------------------------------------------


def test_month_density_reaches_m1_level_for_a_dense_month() -> None:
    bars = [{"time": int(datetime(2020, 1, 1, tzinfo=timezone.utc).timestamp()) + 60 * i} for i in range(2880)]
    rows = exporter.month_density(bars)
    assert rows[0]["month"] == "2020.01"
    assert rows[0]["bars"] == 2880
    assert rows[0]["density"] > 0.05


def test_placeholder_month_is_flagged() -> None:
    """One bar per day at a fixed clock is what a non-M1 feed looks like."""

    bars = [
        {"time": int(datetime(2016, 1, day, 2, tzinfo=timezone.utc).timestamp())}
        for day in range(4, 9)
    ]
    rows = exporter.month_density(bars)
    problems = exporter.density_problems(rows, 0.05)
    assert problems and "2016.01" in problems[0]


def test_dense_month_passes_the_guard() -> None:
    bars = [{"time": int(datetime(2020, 1, 1, tzinfo=timezone.utc).timestamp()) + 60 * i} for i in range(2880)]
    assert exporter.density_problems(exporter.month_density(bars), 0.05) == []


# --- availability walk ----------------------------------------------------


def test_discover_first_year_stops_at_the_first_year_with_data() -> None:
    calls: list[tuple[int, int]] = []

    def provider(start: int, end: int):
        calls.append((start, end))
        year = datetime.fromtimestamp(start, tz=timezone.utc).year
        return [bar()] if year == 2018 else []

    now_epoch = int(datetime(2020, 6, 1, tzinfo=timezone.utc).timestamp())
    first_year, probes = exporter.discover_first_year(provider, now_epoch, 5)
    assert first_year == 2018
    assert len(probes) == 6  # two probes each for 2020, 2019 and the hit year 2018
    assert all(probe["year"] >= 2018 for probe in probes)


def test_discover_first_year_reports_empty_history() -> None:
    now_epoch = int(datetime(2020, 6, 1, tzinfo=timezone.utc).timestamp())
    first_year, probes = exporter.discover_first_year(lambda start, end: [], now_epoch, 3)
    assert first_year == 2020
    assert all(probe["bars"] == 0 for probe in probes)


def test_year_windows_cover_full_years_in_order() -> None:
    windows = exporter.year_windows(2019, 2021)
    assert [year for year, _start, _end in windows] == [2019, 2020, 2021]
    assert windows[0][1] < windows[0][2] == windows[1][1]


# --- summary --------------------------------------------------------------


def test_summary_records_range_hash_and_timebase() -> None:
    text = exporter.build_output([bar(0), bar(10)], 2)
    import hashlib

    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
    summary = exporter.summarise([bar(0), bar(10)], symbol="XAUUSD.", csv_sha256=digest, extra={"digits": 2})
    assert summary["rows"] == 2
    assert summary["csv_sha256"] == digest
    assert summary["first_server_stamp"] == ("2017.10.02", "01:00:00") or summary["first_server_stamp"][0].startswith("2017")
    assert summary["symbol"] == "XAUUSD."
    assert "not UTC" in summary["timebase"]


def test_server_stamp_does_not_shift_the_clock() -> None:
    # the epoch is rendered as-is; a "+1h" would mean a silent timezone conversion
    assert exporter.server_stamp(EPOCH_2017_10_02) == ("2017.10.02", "01:00:00")
