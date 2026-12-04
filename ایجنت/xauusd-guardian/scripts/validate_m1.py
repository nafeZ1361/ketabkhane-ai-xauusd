"""Streaming validator for MT5-style M1 bar exports (XAUUSD).

The validator is deliberately read-only and dependency-free: it never rewrites
the source file, never samples a subset, and never "repairs" a defect. It emits
a deterministic JSON report so the same input produces byte-identical evidence.

What it measures (and what it refuses to invent):

* structure   - delimiter, header, column count, parse failures, row count
* ordering    - duplicates, out-of-order timestamps, monotonicity
* OHLC        - positivity, high/low bounds, zero-range bars
* spread      - per-bar spread in points, distribution, negative/zero counts
* volume      - zero-volume bars (an MT5 export with no ticks still emits bars)
* calendar    - weekday distribution, weekend bars, largest gaps, session edges
* timezone    - the local clock behaviour of the export: whether the session
                open stays at a fixed local time all year (server time) or shifts
                with DST (UTC). It reports evidence, not a conclusion: the true
                broker offset needs a symbol specification that this file cannot
                supply.

Exit codes: 0 = no MUST_FIX finding, 2 = at least one MUST_FIX finding, 3 = the
file could not be validated at all.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Iterator

SCHEMA = "guardian.m1_validation.v1"

# MT5 "Bars" export headers, angle-bracket form.
MT5_HEADERS = {
    "<DATE>": "date",
    "<TIME>": "time",
    "<OPEN>": "open",
    "<HIGH>": "high",
    "<LOW>": "low",
    "<CLOSE>": "close",
    "<TICKVOL>": "tickvol",
    "<VOL>": "volume",
    "<SPREAD>": "spread",
}
PLAIN_HEADERS = {
    "date": "date",
    "time": "time",
    "open": "open",
    "high": "high",
    "low": "low",
    "close": "close",
    "tickvol": "tickvol",
    "tick_volume": "tickvol",
    "volume": "volume",
    "vol": "volume",
    "spread": "spread",
}
REQUIRED = ("date", "time", "open", "high", "low", "close")


@dataclass
class Findings:
    must_fix: list[dict[str, str]] = field(default_factory=list)
    advisory: list[dict[str, str]] = field(default_factory=list)

    def fail(self, code: str, detail: str) -> None:
        self.must_fix.append({"code": code, "detail": detail})

    def note(self, code: str, detail: str) -> None:
        self.advisory.append({"code": code, "detail": detail})


def _sniff(path: Path) -> tuple[str, str]:
    with path.open("r", encoding="utf-8-sig", errors="replace") as handle:
        header = handle.readline().rstrip("\r\n")
    if header.count("\t") >= header.count(","):
        delimiter = "\t"
    else:
        delimiter = ","
    return header, delimiter


def _map_columns(header: str, delimiter: str) -> tuple[dict[str, int], list[str]]:
    names = [cell.strip() for cell in header.split(delimiter)]
    mapping: dict[str, int] = {}
    unknown: list[str] = []
    for index, name in enumerate(names):
        key = MT5_HEADERS.get(name) or PLAIN_HEADERS.get(name.lower())
        if key is None:
            unknown.append(name)
        else:
            mapping.setdefault(key, index)
    return mapping, unknown


def parse_stamp(date_text: str, time_text: str) -> datetime | None:
    """Fast fixed-format parse (YYYY.MM.DD / HH:MM:SS) with a strptime fallback."""

    try:
        if len(date_text) == 10 and date_text[4] in ".-" and date_text[7] in ".-":
            year = int(date_text[0:4])
            month = int(date_text[5:7])
            day = int(date_text[8:10])
            seconds = time_text.strip()
            hour = int(seconds[0:2])
            minute = int(seconds[3:5])
            second = int(seconds[6:8]) if len(seconds) >= 8 else 0
            return datetime(year, month, day, hour, minute, second)
    except (ValueError, IndexError):
        pass
    try:
        return datetime.strptime(f"{date_text} {time_text}", "%Y.%m.%d %H:%M:%S")
    except ValueError:
        return None


def iter_rows(path: Path, delimiter: str, mapping: dict[str, int]) -> Iterator[tuple[int, list[str]]]:
    with path.open("r", encoding="utf-8-sig", errors="replace", newline="") as handle:
        handle.readline()
        for number, line in enumerate(handle, start=2):
            if not line.strip():
                continue
            yield number, line.rstrip("\r\n").split(delimiter)


def _quantiles(values: list[int]) -> dict[str, float]:
    if not values:
        return {}
    ordered = sorted(values)

    def pick(fraction: float) -> int:
        index = min(len(ordered) - 1, max(0, int(round(fraction * (len(ordered) - 1)))))
        return ordered[index]

    return {
        "min": ordered[0],
        "p50": pick(0.50),
        "p95": pick(0.95),
        "p99": pick(0.99),
        "max": ordered[-1],
        "mean": round(sum(ordered) / len(ordered), 4),
    }


def validate(path: Path, *, tick_size: float | None = None, digits: int | None = None) -> dict[str, Any]:
    header, delimiter = _sniff(path)
    mapping, unknown = _map_columns(header, delimiter)
    findings = Findings()

    missing = [name for name in REQUIRED if name not in mapping]
    if missing:
        return {
            "schema": SCHEMA,
            "file": path.name,
            "status": "UNVALIDATABLE",
            "error": f"missing required columns: {missing}",
            "header": header,
        }

    row_count = 0
    parse_failures = 0
    bad_columns = 0
    duplicates = 0
    out_of_order = 0
    non_positive_price = 0
    high_low_violations = 0
    zero_range_bars = 0
    negative_spread = 0
    zero_spread = 0
    zero_tickvol = 0
    zero_volume = 0
    spreads: list[int] = []
    weekend_bars = 0
    weekday_counts: Counter[int] = Counter()
    hour_counts: Counter[int] = Counter()
    first_bar_of_day: dict[str, str] = {}
    last_bar_of_day: dict[str, str] = {}
    gaps: list[tuple[int, str, str]] = []
    previous: datetime | None = None
    first: datetime | None = None
    last: datetime | None = None
    gap_buckets: Counter[str] = Counter()
    off_tick = 0
    over_precision = 0
    worst_off_tick: tuple[float, str] | None = None

    for line_number, row in iter_rows(path, delimiter, mapping):
        if len(row) < len(mapping):
            bad_columns += 1
            continue
        try:
            stamp = parse_stamp(row[mapping["date"]], row[mapping["time"]])
            open_ = float(row[mapping["open"]])
            high = float(row[mapping["high"]])
            low = float(row[mapping["low"]])
            close = float(row[mapping["close"]])
        except (ValueError, IndexError):
            parse_failures += 1
            continue
        if stamp is None:
            parse_failures += 1
            continue

        row_count += 1
        if first is None:
            first = stamp
        last = stamp
        weekday_counts[stamp.weekday()] += 1
        hour_counts[stamp.hour] += 1
        if stamp.weekday() >= 5:
            weekend_bars += 1

        day_key = stamp.strftime("%Y-%m-%d")
        clock = stamp.strftime("%H:%M:%S")
        if day_key not in first_bar_of_day:
            first_bar_of_day[day_key] = clock
        last_bar_of_day[day_key] = clock

        if previous is not None:
            if stamp == previous:
                duplicates += 1
            elif stamp < previous:
                out_of_order += 1
            else:
                minutes = int((stamp - previous).total_seconds() // 60)
                if minutes > 1:
                    gap_buckets[_bucket(minutes)] += 1
                    gaps.append((minutes, previous.isoformat(sep=" "), stamp.isoformat(sep=" ")))
        previous = stamp

        if min(open_, high, low, close) <= 0:
            non_positive_price += 1
        if high < low or high < max(open_, close) - 1e-9 or low > min(open_, close) + 1e-9:
            high_low_violations += 1
        if high == low:
            zero_range_bars += 1

        if tick_size:
            for price in (open_, high, low, close):
                steps = price / tick_size
                if abs(steps - round(steps)) > 1e-6:
                    off_tick += 1
                    if worst_off_tick is None:
                        worst_off_tick = (price, stamp.isoformat(sep=" "))
                    break
        if digits is not None:
            for price in (open_, high, low, close):
                text_price = f"{price:.10f}".rstrip("0")
                decimals = len(text_price.split(".")[1]) if "." in text_price else 0
                if decimals > digits:
                    over_precision += 1
                    break

        spread_index = mapping.get("spread")
        if spread_index is not None and spread_index < len(row) and row[spread_index].strip():
            try:
                spread = int(float(row[spread_index]))
            except ValueError:
                spread = -1
            if spread < 0:
                negative_spread += 1
            else:
                if spread == 0:
                    zero_spread += 1
                spreads.append(spread)

        for key, counter_name in (("tickvol", "tick"), ("volume", "volume")):
            index = mapping.get(key)
            if index is not None and index < len(row) and row[index].strip():
                try:
                    if float(row[index]) == 0:
                        if counter_name == "tick":
                            zero_tickvol += 1
                        else:
                            zero_volume += 1
                except ValueError:
                    pass

    if row_count == 0:
        findings.fail("NO_ROWS", "no parsable data rows")
    if parse_failures:
        findings.fail("PARSE_FAILURES", f"{parse_failures} rows could not be parsed")
    if bad_columns:
        findings.fail("SHORT_ROWS", f"{bad_columns} rows have fewer columns than the header")
    if duplicates:
        findings.fail("DUPLICATE_TIMESTAMPS", f"{duplicates} duplicate timestamps")
    if out_of_order:
        findings.fail("OUT_OF_ORDER", f"{out_of_order} timestamps move backwards")
    if high_low_violations:
        findings.fail("OHLC_VIOLATION", f"{high_low_violations} bars violate high/low bounds")
    if non_positive_price:
        findings.fail("NON_POSITIVE_PRICE", f"{non_positive_price} bars have a non-positive price")
    if negative_spread:
        findings.fail("NEGATIVE_SPREAD", f"{negative_spread} bars have a negative spread")
    if weekend_bars:
        findings.note("WEEKEND_BARS", f"{weekend_bars} bars fall on Saturday/Sunday local time")
    if zero_spread:
        findings.note("ZERO_SPREAD", f"{zero_spread} bars report spread 0")
    if zero_tickvol:
        findings.note("ZERO_TICKVOL", f"{zero_tickvol} bars report tick volume 0")
    if zero_volume:
        findings.note("ZERO_VOLUME", f"{zero_volume} bars report real volume 0")
    if unknown:
        findings.note("UNKNOWN_COLUMNS", f"unmapped columns: {unknown}")
    if tick_size and off_tick:
        findings.fail("OFF_TICK_GRID", f"{off_tick} bars are not a multiple of tick size {tick_size}")
    if digits is not None and over_precision:
        findings.fail(
            "OVER_PRECISION", f"{over_precision} bars carry more than {digits} decimal places"
        )

    by_day = sorted(first_bar_of_day.items())
    open_clock = Counter(clock for _day, clock in by_day)
    close_clock = Counter(clock for _day, clock in last_bar_of_day.items())

    return {
        "schema": SCHEMA,
        "file": path.name,
        "status": "FAIL" if findings.must_fix else "PASS",
        "bytes": path.stat().st_size,
        "delimiter": "tab" if delimiter == "\t" else "comma",
        "header": header,
        "columns": sorted(mapping),
        "rows": row_count,
        "first_stamp": first.isoformat(sep=" ") if first else None,
        "last_stamp": last.isoformat(sep=" ") if last else None,
        "span_days": (last - first).days if first and last else None,
        "weekday_bars": {str(k): v for k, v in sorted(weekday_counts.items())},
        "hour_histogram": {str(k): v for k, v in sorted(hour_counts.items())},
        "day_open_clock": dict(sorted(open_clock.items(), key=lambda item: -item[1])[:5]),
        "day_close_clock": dict(sorted(close_clock.items(), key=lambda item: -item[1])[:5]),
        "spread_points": {**_quantiles(spreads), "count": len(spreads)} if spreads else {},
        "gap_buckets": dict(sorted(gap_buckets.items())),
        "largest_gaps": [
            {"minutes": minutes, "from": start, "to": end}
            for minutes, start, end in sorted(gaps, reverse=True)[:10]
        ],
        "checks": {
            "parse_failures": parse_failures,
            "short_rows": bad_columns,
            "duplicate_timestamps": duplicates,
            "out_of_order": out_of_order,
            "ohlc_violations": high_low_violations,
            "non_positive_price": non_positive_price,
            "zero_range_bars": zero_range_bars,
            "negative_spread": negative_spread,
            "zero_spread": zero_spread,
            "zero_tickvol": zero_tickvol,
            "zero_volume": zero_volume,
            "weekend_bars": weekend_bars,
            "off_tick_grid": off_tick,
            "over_precision": over_precision,
            "worst_off_tick": (
                {"price": worst_off_tick[0], "stamp": worst_off_tick[1]} if worst_off_tick else None
            ),
        },
        "findings": {"must_fix": findings.must_fix, "advisory": findings.advisory},
    }


def _bucket(minutes: int) -> str:
    if minutes < 5:
        return "1-4m"
    if minutes < 60:
        return "5-59m"
    if minutes < 240:
        return "1-4h"
    if minutes < 1440:
        return "4-24h"
    return ">24h"


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate an MT5 M1 bar export")
    parser.add_argument("path")
    parser.add_argument("--out", default="")
    parser.add_argument("--sha256", action="store_true", help="also hash the file")
    parser.add_argument("--tick-size", type=float, default=None, help="require every price on this grid")
    parser.add_argument("--digits", type=int, default=None, help="reject prices with more decimals")
    args = parser.parse_args(argv)

    path = Path(args.path)
    if not path.is_file():
        print(json.dumps({"schema": SCHEMA, "status": "UNVALIDATABLE", "error": "missing file"}))
        return 3

    report = validate(path, tick_size=args.tick_size, digits=args.digits)
    if args.sha256 and report.get("status") != "UNVALIDATABLE":
        report["sha256"] = file_sha256(path)
        report["bytes"] = path.stat().st_size

    text = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8", newline="\n")
    sys.stdout.write(text)
    if report["status"] == "UNVALIDATABLE":
        return 3
    return 0 if report["status"] == "PASS" else 2


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
