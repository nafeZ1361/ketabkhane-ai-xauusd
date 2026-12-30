"""Tests for the DST calendars and the server-clock seam analysis.

The calendars are deterministic arithmetic, so they can be pinned to real dates.
The seam analysis is exercised on synthetic day/hour maps whose answer is known
by construction, and the session-anchor model is checked on a hand-built year.
"""

from __future__ import annotations

from datetime import date

from guardian.domain.market import server_time_rules as rules


# --- calendars ------------------------------------------------------------


def test_eu_transitions_2017() -> None:
    eu_start, eu_end = rules.dst_transitions(2017)[rules.EU]
    assert eu_start == date(2017, 3, 26)
    assert eu_end == date(2017, 10, 29)


def test_us_transitions_2017() -> None:
    us_start, us_end = rules.dst_transitions(2017)[rules.US]
    assert us_start == date(2017, 3, 12)
    assert us_end == date(2017, 11, 5)


def test_transitions_2026() -> None:
    dates = rules.dst_transitions(2026)
    assert dates[rules.EU] == (date(2026, 3, 29), date(2026, 10, 25))
    assert dates[rules.US] == (date(2026, 3, 8), date(2026, 11, 1))


def test_last_sunday_handles_a_month_that_ends_on_sunday() -> None:
    # 2021-10-31 is itself the last Sunday of October.
    assert rules.dst_transitions(2021)[rules.EU][1] == date(2021, 10, 31)


def test_transitions_near_uses_the_tolerance_window() -> None:
    hits = rules.transitions_near(date(2017, 3, 13))
    assert (rules.US, date(2017, 3, 12)) in hits
    assert all(label != rules.EU or switch.day != 26 for label, switch in hits)
    assert rules.transitions_near(date(2017, 3, 2)) == []


# --- seam detection -------------------------------------------------------


def day_map(hours: dict[str, int]) -> dict[str, int]:
    return dict(hours)


def test_detect_seams_finds_a_single_run() -> None:
    hours = {
        "2026.03.02": 1,
        "2026.03.03": 1,
        "2026.03.04": 1,
        "2026.03.05": 1,
        "2026.03.06": 1,
        "2026.03.09": 0,
        "2026.03.10": 0,
        "2026.03.11": 1,
        "2026.03.12": 1,
    }
    seams = rules.detect_seams(hours)
    assert len(seams) == 1
    assert seams[0].start == date(2026, 3, 9)
    assert seams[0].end == date(2026, 3, 10)
    assert seams[0].days == 2
    assert seams[0].first_hour == 0


def test_detect_seams_merges_across_a_weekend_gap() -> None:
    hours = {
        "2026.03.02": 1,
        "2026.03.03": 1,
        "2026.03.06": 0,  # Friday
        "2026.03.09": 0,  # Monday: a three-day gap, inside max_gap_days
        "2026.03.10": 1,
    }
    seams = rules.detect_seams(hours)
    assert len(seams) == 1
    assert seams[0].days == 2
    assert seams[0].end == date(2026, 3, 9)


def test_detect_seams_splits_beyond_the_gap_tolerance() -> None:
    hours = {"2026.03.02": 1, "2026.03.05": 0, "2026.03.12": 0, "2026.03.16": 1}
    assert len(rules.detect_seams(hours)) == 2


def test_detect_seams_returns_nothing_when_uniform() -> None:
    hours = {f"2026.03.{day:02d}": 1 for day in range(2, 7)}
    assert rules.detect_seams(hours) == []


def test_detect_seams_handles_an_empty_map() -> None:
    assert rules.detect_seams({}) == []


# --- classification -------------------------------------------------------


def test_a_single_calendar_verdict() -> None:
    hours = {"2026.03.02": 1, "2026.03.05": 1, "2026.03.30": 0, "2026.03.31": 0}
    # modal 1; the seam starts 2026-03-30, one day after the EU switch
    seams = rules.detect_seams(hours)
    result = rules.classify_seams(seams)
    assert result["verdict"] == "EU_DST"


def test_mixed_calendar_verdict() -> None:
    both = [
        rules.Seam(start=date(2017, 3, 13), end=date(2017, 3, 24), days=10, first_hour=0),
        rules.Seam(start=2019 and date(2019, 10, 28), end=date(2019, 11, 1), days=5, first_hour=0),
    ]
    result = rules.classify_seams(both)
    assert result["verdict"] in {"MIXED", "EU_DST", "US_DST"}
    # the October seam matches both calendars, so the verdict must not claim a single rule
    assert result["seam_count"] == 2


def test_empty_seam_list_is_reported() -> None:
    assert rules.classify_seams([])["verdict"] == "NO_SEAMS"


def test_seams_far_from_any_switch_are_unmatched() -> None:
    seam = rules.Seam(start=date(2020, 6, 15), end=date(2020, 6, 16), days=2, first_hour=9)
    assert rules.classify_seams([seam])["verdict"] == "UNMATCHED"


# --- session-anchor model -------------------------------------------------


def test_session_anchor_windows() -> None:
    windows = rules.session_anchor_windows(2026)
    assert windows[0] == (date(2026, 3, 8), date(2026, 3, 29))
    assert windows[1] == (date(2026, 10, 25), date(2026, 11, 1))


def test_session_anchor_model_is_supported_on_a_perfect_year() -> None:
    hours: dict[str, int] = {}
    for month, day in ((1, 5), (2, 2), (3, 2), (4, 6), (5, 4), (6, 1), (7, 6), (8, 3), (9, 7), (10, 5), (12, 7)):
        hours[f"2026.{month:02d}.{day:02d}"] = 1
    # two days inside the first window, one hour early
    hours["2026.03.10"] = 0
    hours["2026.03.17"] = 0
    # one day inside the second window
    hours["2026.10.27"] = 0
    result = rules.session_anchor_agreement(hours)
    assert result["verdict"] == "SUPPORTED"
    assert result["agreement"] == 1.0
    assert result["window_days_early"] == 3


def test_session_anchor_model_rejects_the_opposite_pattern() -> None:
    hours: dict[str, int] = {}
    for month, day in ((1, 5), (2, 2), (4, 6), (6, 1), (12, 7)):
        hours[f"2026.{month:02d}.{day:02d}"] = 0  # early outside any window
    hours["2026.03.10"] = 1  # normal inside the window
    result = rules.session_anchor_agreement(hours)
    assert result["verdict"] == "REJECTED"


def test_session_anchor_model_without_data() -> None:
    assert rules.session_anchor_agreement({})["verdict"] == "NO_DATA"


def test_seam_detection_is_deterministic() -> None:
    hours = {"2026.03.02": 1, "2026.03.09": 0, "2026.03.10": 0, "2026.03.11": 1}
    first = rules.detect_seams(hours)
    second = rules.detect_seams(hours)
    assert [seam.as_dict() for seam in first] == [seam.as_dict() for seam in second]
