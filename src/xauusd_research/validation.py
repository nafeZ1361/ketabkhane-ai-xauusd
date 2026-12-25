"""Data quality checks for loaded candles (streaming and list API)."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field

FATAL_CODES = frozenset({"EMPTY", "DUPLICATE_TIME", "OUT_OF_ORDER", "BAD_OHLC", "NON_POSITIVE_PRICE",
                         "MIXED_RESOLUTION"})

# A calendar year is only judged when it holds at least this many intervals.
MIN_YEAR_SAMPLES = 50
# Share of judged years that must disagree before the series is rejected.
MIXED_RESOLUTION_MINORITY_SHARE = 0.05


def resolution_class(seconds):
    """Coarse bar-resolution class for one dominant interval."""
    if seconds <= 300:
        return "minute"
    if seconds <= 3600:
        return "intraday"
    if seconds <= 86400:
        return "daily"
    return "multiday"


@dataclass(frozen=True)
class Issue:
    code: str
    message: str
    row: int | None = None


@dataclass
class ValidationReport:
    rows: int
    issues: list = field(default_factory=list)
    gaps: int = 0
    resolution: dict = field(default_factory=dict)

    @property
    def fatal(self):
        return any(issue.code in FATAL_CODES for issue in self.issues)

    def codes(self):
        return sorted({issue.code for issue in self.issues})


class StreamingValidator:
    """Constant-memory validator: feed candles one by one, then call report()."""

    def __init__(self, gap_factor=1.5):
        self.gap_factor = gap_factor
        self.rows = 0
        self.issues = []
        self.deltas = Counter()
        self.by_year = {}
        self._prev = None

    def feed(self, candle):
        row = self.rows
        self.rows += 1
        prices = (candle.open, candle.high, candle.low, candle.close)
        if any(p <= 0 for p in prices):
            self.issues.append(Issue("NON_POSITIVE_PRICE", "price <= 0", row))
        if candle.high < max(candle.open, candle.close) or candle.low > min(candle.open, candle.close) or candle.high < candle.low:
            self.issues.append(Issue("BAD_OHLC", "inconsistent OHLC", row))
        prev = self._prev
        if prev is not None:
            delta = (candle.time - prev.time).total_seconds()
            if delta == 0:
                self.issues.append(Issue("DUPLICATE_TIME", "duplicate timestamp", row))
            elif delta < 0:
                self.issues.append(Issue("OUT_OF_ORDER", "timestamp goes backwards", row))
            else:
                step = int(delta)
                self.deltas[step] += 1
                self.by_year.setdefault(candle.time.year, Counter())[step] += 1
        self._prev = candle

    def _median_delta(self):
        if not self.deltas:
            return 0
        items = sorted(self.deltas.items())
        total = sum(self.deltas.values())
        half = total / 2
        seen = 0
        for delta, count in items:
            seen += count
            if seen >= half:
                return delta
        return items[-1][0]

    def year_dominants(self):
        """Dominant bar interval per calendar year; years too small to judge are skipped."""
        out = {}
        for year, counts in self.by_year.items():
            if sum(counts.values()) >= MIN_YEAR_SAMPLES:
                out[year] = counts.most_common(1)[0][0]
        return dict(sorted(out.items()))

    def _check_resolution(self):
        dominants = self.year_dominants()
        if len(dominants) < 2:
            return None
        classes = {year: resolution_class(step) for year, step in dominants.items()}
        groups = {}
        for year, name in classes.items():
            groups.setdefault(name, []).append(year)
        if len(groups) < 2:
            return None
        biggest = max(groups.values(), key=len)
        minority = sum(len(years) for years in groups.values() if years is not biggest)
        if minority / len(dominants) < MIXED_RESOLUTION_MINORITY_SHARE:
            return None
        parts = [f"{sorted(years)[0]}-{sorted(years)[-1]}={name}({dominants[sorted(years)[0]]}s)"
                 for name, years in sorted(groups.items())]
        return Issue("MIXED_RESOLUTION",
                     "bar resolution changes across the file: " + ", ".join(parts)
                     + "; split the input or pass an explicit date range")

    def resolution_summary(self):
        return {year: {"dominant_seconds": step, "class": resolution_class(step)}
                for year, step in self.year_dominants().items()}

    def report(self):
        report = ValidationReport(rows=self.rows, issues=list(self.issues))
        if self.rows == 0:
            report.issues.append(Issue("EMPTY", "no data rows"))
            return report
        typical = self._median_delta()
        if typical > 0:
            report.gaps = sum(count for delta, count in self.deltas.items()
                              if delta > self.gap_factor * typical)
        mixed = self._check_resolution()
        if mixed is not None:
            report.issues.append(mixed)
        report.resolution = self.resolution_summary()
        return report


def validate(candles, gap_factor=1.5):
    validator = StreamingValidator(gap_factor)
    for candle in candles:
        validator.feed(candle)
    return validator.report()
