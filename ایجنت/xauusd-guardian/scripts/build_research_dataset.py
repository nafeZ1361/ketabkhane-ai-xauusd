"""Build the research SQLite dataset from the validated Aron M1 TSV.

Two properties matter more than speed here:

**The raw file is never touched.** It is opened read-only, its SHA-256 is verified
against an expected value before the first row is read, and no row is skipped,
sorted, filled or repaired.

**Timestamps are converted once, by a documented rule, and the conversion is
provable.** MetaTrader wrote the bars in *server* time. ``guardian.domain.market
.broker_clock.BrokerClock`` models that clock as EU DST (UTC+2 winter, UTC+3
summer) and ``to_utc`` resolves the offset per instant. The raw server stamp is
re-derived from every stored UTC value and compared, so the conversion cannot
drift silently. The broker's historical rule is still unverified, which is why
every artifact produced from this database is labelled provisional.

M5 is produced only through ``guardian.domain.backtest.resample_m1_to_m5`` - the
project's own aggregation rule (clock-aligned buckets, first open, max high, min
low, last close, summed volume, maximum spread) - and nothing is synthesised for
a missing bucket.

Usage::

    python scripts/build_research_dataset.py --tsv data/raw/aronmarkets_xauusd_m1_20171001_20261204.tsv \
        --expect-sha256 7556a810... --db data/research/xauusd_research.sqlite3
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sqlite3
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterator

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from guardian.contracts.market import MarketBar, Timeframe  # noqa: E402
from guardian.domain.backtest import resample_m1_to_m5  # noqa: E402
from guardian.domain.market.broker_clock import BrokerClock  # noqa: E402
from guardian.storage import db as storage_db  # noqa: E402

SCHEMA = "guardian.research_dataset.v1"
HEADER = "<DATE>\t<TIME>\t<OPEN>\t<HIGH>\t<LOW>\t<CLOSE>\t<TICKVOL>\t<VOL>\t<SPREAD>"


@dataclass(frozen=True, slots=True)
class RawRow:
    day: str
    clock: str
    open: float
    high: float
    low: float
    close: float
    tick_volume: int
    real_volume: float
    spread: int


def parse_row(line: str) -> RawRow | None:
    """Parse one MT5-format row. Returns ``None`` for the header or a blank line."""

    line = line.rstrip("\r\n")
    if not line or line.startswith("<"):
        return None
    parts = line.split("\t")
    if len(parts) < 9:
        raise ValueError(f"row has {len(parts)} columns, expected 9: {line[:80]!r}")
    return RawRow(
        day=parts[0],
        clock=parts[1],
        open=float(parts[2]),
        high=float(parts[3]),
        low=float(parts[4]),
        close=float(parts[5]),
        tick_volume=int(parts[6]),
        real_volume=float(parts[7]),
        spread=int(parts[8]),
    )


def server_epoch(row: RawRow) -> int:
    """The raw server stamp as an epoch, *without* any timezone interpretation."""

    year, month, day = (int(part) for part in row.day.split("."))
    hour, minute, second = (int(part) for part in row.clock.split(":"))
    return int(
        datetime(year, month, day, hour, minute, second, tzinfo=timezone.utc).timestamp()
    )


def to_utc(epoch: int, clock: BrokerClock | None = None) -> datetime:
    return (clock or BrokerClock()).to_utc(epoch)


def back_to_server(utc: datetime, clock: BrokerClock | None = None) -> datetime:
    """Inverse of :func:`to_utc`, used to prove the conversion round-trips."""

    clock = clock or BrokerClock()
    offset = clock.offset_for(utc)
    return datetime.fromtimestamp(utc.timestamp() + offset, tz=timezone.utc)


def bar_digest(symbol: str, timeframe: str, time_utc: str, ohlc: tuple[float, float, float, float], tick_volume: int, spread: int, real_volume: float) -> str:
    payload = "|".join(
        [
            symbol,
            timeframe,
            time_utc,
            *(f"{value:.10f}" for value in ohlc),
            str(tick_volume),
            str(spread),
            f"{real_volume:.10f}",
        ]
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def iter_rows(path: Path) -> Iterator[RawRow]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        for line in handle:
            row = parse_row(line)
            if row is not None:
                yield row


def day_groups(rows: Iterator[RawRow]) -> Iterator[list[RawRow]]:
    """Group consecutive rows by server calendar day.

    Bucket boundaries are multiples of five minutes from midnight, so a day
    boundary can never split an M5 bucket; grouping by day therefore gives the
    same result as resampling the whole series at once, without holding 3.2 M
    objects in memory.
    """

    current_day: str | None = None
    buffer: list[RawRow] = []
    for row in rows:
        if current_day is None:
            current_day = row.day
        if row.day != current_day:
            yield buffer
            buffer = []
            current_day = row.day
        buffer.append(row)
    if buffer:
        yield buffer


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _bar_row(symbol: str, timeframe: str, stamp: str, bar: MarketBar, run_id: str, seen: str) -> tuple:
    return (
        symbol,
        timeframe,
        stamp,
        float(bar.open),
        float(bar.high),
        float(bar.low),
        float(bar.close),
        int(bar.tick_volume),
        int(bar.spread_points),
        float(bar.real_volume),
        bar_digest(
            symbol,
            timeframe,
            stamp,
            (float(bar.open), float(bar.high), float(bar.low), float(bar.close)),
            int(bar.tick_volume),
            int(bar.spread_points),
            float(bar.real_volume),
        ),
        seen,
        seen,
        run_id,
    )


INSERT = (
    "INSERT OR REPLACE INTO bars (symbol, timeframe, time_utc, open, high, low, close, "
    "tick_volume, spread_points, real_volume, content_sha256, first_seen_utc, last_seen_utc, run_id) "
    "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)"
)


def build(tsv: Path, db_path: Path, *, symbol: str, expect_sha256: str, clock: BrokerClock | None = None) -> dict:
    clock = clock or BrokerClock()
    actual = file_sha256(tsv)
    if expect_sha256 and actual != expect_sha256:
        raise SystemExit(f"source SHA-256 mismatch: expected {expect_sha256}, got {actual}")

    run_id = f"research-{actual[:12]}"
    seen = datetime.now(timezone.utc).isoformat(timespec="seconds")
    db_path.parent.mkdir(parents=True, exist_ok=True)
    if db_path.exists():
        db_path.unlink()

    conn = storage_db.connect(db_path)
    storage_db.apply_migrations(conn, ROOT / "migrations")
    conn.execute(
        "INSERT INTO feed_runs (run_id, symbol, kind, timeframe, started_utc, status, inserted, revised, gaps, reason) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (
            run_id,
            symbol,
            "offline_import",
            "M1+M5",
            seen,
            "OK",
            0,
            0,
            0,
            f"imported from {tsv.name} sha256={actual}; server clock converted with BrokerClock (EU DST)",
        ),
    )
    conn.commit()

    m1_rows = 0
    m5_rows = 0
    m5_partial = 0
    m5_gaps = 0
    round_trip_checked = 0
    round_trip_failures = 0
    first_utc: str | None = None
    last_utc: str | None = None
    per_year: dict[str, int] = {}
    dst_summer = 0
    dst_winter = 0

    for group in day_groups(iter_rows(tsv)):
        m1_batch: list[tuple] = []
        bars: list[MarketBar] = []
        for row in group:
            epoch = server_epoch(row)
            utc = to_utc(epoch, clock)
            stamp = utc.isoformat()
            bar = MarketBar(
                symbol=symbol,
                timeframe=Timeframe.M1,
                time_utc=utc,
                open=row.open,
                high=row.high,
                low=row.low,
                close=row.close,
                tick_volume=row.tick_volume,
                spread_points=row.spread,
                real_volume=row.real_volume,
            )
            bars.append(bar)
            m1_batch.append(_bar_row(symbol, Timeframe.M1.value, stamp, bar, run_id, seen))

            # prove the conversion once per row: UTC -> server must reproduce the raw stamp
            back = back_to_server(utc, clock)
            round_trip_checked += 1
            if (back.year, back.month, back.day, back.hour, back.minute, back.second) != (
                int(row.day[0:4]), int(row.day[5:7]), int(row.day[8:10]),
                int(row.clock[0:2]), int(row.clock[3:5]), int(row.clock[6:8]),
            ):
                round_trip_failures += 1
            if clock.offset_for(utc) == clock.summer_offset_s:
                dst_summer += 1
            else:
                dst_winter += 1

            if first_utc is None:
                first_utc = stamp
            last_utc = stamp
            per_year[stamp[:4]] = per_year.get(stamp[:4], 0) + 1

        m5_bars, report = resample_m1_to_m5(bars)
        m5_partial += report.partial_buckets
        m5_gaps += report.gap_buckets
        m5_batch = [
            _bar_row(symbol, Timeframe.M5.value, bar.time_utc.isoformat(), bar, run_id, seen)
            for bar in m5_bars
        ]
        conn.executemany(INSERT, m1_batch)
        conn.executemany(INSERT, m5_batch)
        m1_rows += len(m1_batch)
        m5_rows += len(m5_batch)
        conn.commit()

    counted = conn.execute(
        "SELECT timeframe, COUNT(*) AS n FROM bars GROUP BY timeframe ORDER BY timeframe"
    ).fetchall()
    conn.execute(
        "UPDATE feed_runs SET finished_utc = ?, inserted = ? WHERE run_id = ?",
        (datetime.now(timezone.utc).isoformat(timespec="seconds"), m1_rows + m5_rows, run_id),
    )
    conn.commit()
    counts = {row["timeframe"]: row["n"] for row in counted}
    applied = [entry.version for entry in storage_db.migration_history(conn)]
    conn.close()

    return {
        "schema": SCHEMA,
        "db_path": str(db_path),
        "source": {"path": str(tsv), "sha256": actual, "bytes": tsv.stat().st_size},
        "run_id": run_id,
        "symbol": symbol,
        "timezone_rule": {
            "model": "EU DST (UTC+2 winter, UTC+3 summer) via guardian.domain.market.broker_clock",
            "state": "ASSUMED_FOR_RESEARCH",
            "note": "the broker's historical rule is not verified; every artifact from this database is provisional",
            "bars_winter_offset": dst_winter,
            "bars_summer_offset": dst_summer,
            "round_trip_checked": round_trip_checked,
            "round_trip_failures": round_trip_failures,
        },
        "bars": {
            "m1_imported": m1_rows,
            "m5_resampled": m5_rows,
            "m5_partial_buckets": m5_partial,
            "m5_gap_buckets_within_day": m5_gaps,
            "db_counts": counts,
        },
        "first_utc": first_utc,
        "last_utc": last_utc,
        "m1_per_year": dict(sorted(per_year.items())),
        "migrations_applied": applied,
        "resample_rule": "guardian.domain.backtest.resample_m1_to_m5 (clock-aligned buckets; max spread; summed volume; no gap filling)",
        "built_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build the research SQLite dataset from the Aron M1 TSV")
    parser.add_argument("--tsv", required=True)
    parser.add_argument("--db", default=str(ROOT / "data" / "research" / "xauusd_research.sqlite3"))
    parser.add_argument("--symbol", default="XAUUSD.")
    parser.add_argument("--expect-sha256", default="")
    parser.add_argument("--summary", default="")
    args = parser.parse_args(argv)

    summary = build(
        Path(args.tsv),
        Path(args.db),
        symbol=args.symbol,
        expect_sha256=args.expect_sha256,
    )
    text = json.dumps(summary, indent=2, sort_keys=True) + "\n"
    out = Path(args.summary) if args.summary else Path(args.db).with_suffix(".summary.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8", newline="\n")
    print(json.dumps({"db": summary["db_path"], "m1": summary["bars"]["m1_imported"], "m5": summary["bars"]["m5_resampled"], "summary": str(out)}, indent=2))
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
