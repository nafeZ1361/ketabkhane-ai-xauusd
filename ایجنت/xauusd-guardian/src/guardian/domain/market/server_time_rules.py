"""Server-clock rules: DST calendars and seam detection for a bar export.

The question this module answers is narrow and evidence-shaped: *does the local
clock in an export behave like a fixed-offset feed, like an EU-DST feed, like a
US-DST feed, or like a mixture?* It never asserts an absolute UTC offset, because
the timestamps alone cannot supply one.

Two deterministic calendars are modelled:

* EU — summer time starts the last Sunday of March and ends the last Sunday of
  October (01:00 UTC).
* US — summer time starts the second Sunday of March and ends the first Sunday
  of November (02:00 local).

Detection works on the hour of the first bar of each day. A "seam" is a maximal
run of days whose first-bar hour differs from the series' modal hour; a seam that
lands within a tolerance window of a calendar switch is evidence that the feed's
clock followed that calendar.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from typing import Iterable, Mapping

TOLERANCE_DAYS = 8

EU = "EU"
US = "US"


def _last_sunday(year: int, month: int) -> date:
    if month == 12:
        first_next = date(year + 1, 1, 1)
    else:
        first_next = date(year, month + 1, 1)
    day = first_next - timedelta(days=1)
    while day.weekday() != 6:
        day -= timedelta(days=1)
    return day


def _nth_sunday(year: int, month: int, index: int) -> date:
    first = date(year, month, 1)
    offset = (6 - first.weekday()) % 7
    return first + timedelta(days=offset + 7 * (index - 1))


def dst_transitions(year: int) -> dict[str, tuple[date, date]]:
    """Return ``{"EU": (start, end), "US": (start, end)}`` for one year."""

    return {
        EU: (_last_sunday(year, 3), _last_sunday(year, 10)),
        US: (_nth_sunday(year, 3, 2), _nth_sunday(year, 11, 1)),
    }


def transitions_near(day: date, tolerance_days: int = TOLERANCE_DAYS) -> list[tuple[str, date]]:
    """Calendar switches within ``tolerance_days`` of ``day``, any year in range."""

    hits: list[tuple[str, date]] = []
    for year in (day.year - 1, day.year, day.year + 1):
        for rule, dates in dst_transitions(year).items():
            for switch in dates:
                if abs((day - switch).days) <= tolerance_days:
                    hits.append((rule, switch))
    return sorted(hits, key=lambda item: (item[1], item[0]))


@dataclass(frozen=True, slots=True)
class Seam:
    start: date
    end: date
    days: int
    first_hour: int

    def as_dict(self) -> dict[str, object]:
        return {
            "start": self.start.isoformat(),
            "end": self.end.isoformat(),
            "days": self.days,
            "first_hour": self.first_hour,
        }


def _to_date(text: str) -> date:
    parts = text.replace("-", ".").split(".")
    return date(int(parts[0]), int(parts[1]), int(parts[2]))


def detect_seams(first_hour_by_day: Mapping[str, int], *, max_gap_days: int = 3) -> list[Seam]:
    """Group days whose first-bar hour differs from the modal hour into runs.

    A run survives weekend and holiday gaps of up to ``max_gap_days`` so that a
    DST week is reported as one seam instead of five one-day fragments.
    """

    if not first_hour_by_day:
        return []
    counts: dict[int, int] = {}
    for hour in first_hour_by_day.values():
        counts[hour] = counts.get(hour, 0) + 1
    # Ties resolve to the later hour: the anomaly this analysis detects is an
    # *earlier* open, so an equally frequent later hour is the better baseline.
    modal = max(sorted(counts), key=lambda hour: (counts[hour], hour))

    days = sorted((( _to_date(text), hour) for text, hour in first_hour_by_day.items()))
    seams: list[Seam] = []
    run: list[tuple[date, int]] = []
    for day, hour in days:
        irregular = hour != modal
        if not irregular:
            if run:
                seams.append(_close(run, modal))
                run = []
            continue
        if run and (day - run[-1][0]).days <= max_gap_days:
            run.append((day, hour))
        else:
            if run:
                seams.append(_close(run, modal))
            run = [(day, hour)]
    if run:
        seams.append(_close(run, modal))
    return seams


def _close(run: list[tuple[date, int]], modal: int) -> Seam:
    hours = {hour for _day, hour in run}
    return Seam(
        start=run[0][0],
        end=run[-1][0],
        days=len(run),
        first_hour=sorted(hours)[0] if len(hours) == 1 else -1,
    )


def session_anchor_windows(year: int) -> list[tuple[date, date]]:
    """Windows where a US-anchored session and an EU server clock disagree.

    If the market opens at a fixed US-Eastern local time while the server clock
    follows the EU rule, then between the US spring switch and the EU spring
    switch - and between the EU autumn switch and the US autumn switch - the
    local open hour is one hour earlier than usual.

    Returns the half-open date ranges ``[start, end)`` for one year.
    """

    dates = dst_transitions(year)
    eu_start, eu_end = dates[EU]
    us_start, us_end = dates[US]
    return [(us_start, eu_start), (eu_end, us_end)]


def session_anchor_agreement(
    first_hour_by_day: Mapping[str, int], *, modal_hour: int | None = None
) -> dict[str, object]:
    """How well the US-anchor / EU-server model explains the observed hours.

    Counts, over every observed day: days inside a disagreement window whose hour
    is the expected one-hour-early value, days inside a window that are *not*
    early, and days outside every window that are early. A high agreement is
    support for the model, never proof of it.
    """

    if not first_hour_by_day:
        return {"days": 0, "agreement": 0.0, "verdict": "NO_DATA"}
    if modal_hour is None:
        counts: dict[int, int] = {}
        for hour in first_hour_by_day.values():
            counts[hour] = counts.get(hour, 0) + 1
        modal_hour = max(sorted(counts), key=lambda hour: (counts[hour], hour))

    early = (modal_hour - 1) % 24
    inside_ok = inside_bad = outside_early = outside_ok = 0
    for text, hour in first_hour_by_day.items():
        day = _to_date(text)
        in_window = any(start <= day < end for start, end in session_anchor_windows(day.year))
        if in_window:
            if hour == early:
                inside_ok += 1
            else:
                inside_bad += 1
        else:
            if hour == early:
                outside_early += 1
            else:
                outside_ok += 1

    total = inside_ok + inside_bad + outside_early + outside_ok
    agreement = round((inside_ok + outside_ok) / total, 6) if total else 0.0
    return {
        "days": total,
        "modal_hour": modal_hour,
        "expected_early_hour": early,
        "window_days": inside_ok + inside_bad,
        "window_days_early": inside_ok,
        "window_days_not_early": inside_bad,
        "other_days_early": outside_early,
        "other_days": outside_ok,
        "agreement": agreement,
        "verdict": "SUPPORTED" if agreement >= 0.995 else ("PARTIAL" if agreement >= 0.95 else "REJECTED"),
        "model": "session anchored on US-Eastern clock; server clock on the EU rule",
    }


def classify_seams(seams: Iterable[Seam]) -> dict[str, object]:
    """Match each seam against the EU/US calendars and return a verdict.

    ``VERDICT`` values: ``EU_DST``, ``US_DST``, ``MIXED`` (seams do not agree),
    ``NO_SEAMS`` (nothing to classify) or ``UNMATCHED`` (seams exist but match no
    calendar, which usually means the feed changed source rather than DST).
    """

    classified: list[dict[str, object]] = []
    rules: set[str] = set()
    unmatched = 0
    for seam in seams:
        hits = transitions_near(seam.start)
        labels = sorted({rule for rule, _switch in hits})
        classified.append(
            {
                **seam.as_dict(),
                "matches": [
                    {"rule": rule, "switch": switch.isoformat()} for rule, switch in hits
                ],
                "labels": labels,
            }
        )
        if not labels:
            unmatched += 1
        elif len(labels) == 1:
            rules.add(labels[0])
        else:
            unmatched += 1

    total = len(classified)
    if total == 0:
        verdict = "NO_SEAMS"
    elif unmatched == total:
        verdict = "UNMATCHED"
    elif len(rules) == 1 and unmatched == 0:
        verdict = "EU_DST" if EU in rules else "US_DST"
    else:
        verdict = "MIXED"

    return {
        "verdict": verdict,
        "seams": classified,
        "seam_count": total,
        "unmatched": unmatched,
        "rules_seen": sorted(rules),
        "rule": "EU" if verdict == "EU_DST" else ("US" if verdict == "US_DST" else None),
    }
