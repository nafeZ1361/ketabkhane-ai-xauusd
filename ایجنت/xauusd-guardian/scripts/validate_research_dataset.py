"""Validate the research database and its derived artifacts.

Every check here is read-only and reproducible: the same database and artifacts
must yield the same JSON apart from the timestamp of the run.

The checks answer four questions the research artifacts depend on:

* **timestamp integrity** - does every database M1 timestamp exactly match the
  corresponding raw TSV DATE/TIME interpreted as UTC?
* **aggregation integrity** - does a sampled M5 bar really equal the aggregation
  of its five M1 bars under the project's rule?
* **trade-count and P/L consistency** - does the lot/commission output describe
  the same trades as the backtest report, and does its zero-commission net match?
* **artifact integrity** - the SHA-256 of every committed artifact.

Usage::

    python scripts/validate_research_dataset.py --db data/research/xauusd_research.sqlite3 \
        --artifacts artifacts/research --out artifacts/research/validation.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
import sqlite3
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))


SCHEMA = "guardian.research.validation.v1"
EXPECTED_SOURCE_SHA = "7556a81043db20f90beb318ec634cd46efd18a9607da021cdee3e792d7ce34af"
SAMPLE_SIZE = 500


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def connect(db_path: Path) -> sqlite3.Connection:
    uri = f"file:{db_path.resolve().as_posix()}?mode=ro"
    conn = sqlite3.connect(uri, uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def check_counts(conn: sqlite3.Connection) -> dict:
    counts = {
        row["timeframe"]: row["n"]
        for row in conn.execute("SELECT timeframe, COUNT(*) AS n FROM bars GROUP BY timeframe")
    }
    span = conn.execute(
        "SELECT MIN(time_utc) AS first, MAX(time_utc) AS last FROM bars WHERE timeframe='M1'"
    ).fetchone()
    return {
        "ok": counts.get("M1", 0) == 3234040 and counts.get("M5", 0) > 0,
        "counts": counts,
        "first_utc": span["first"],
        "last_utc": span["last"],
    }


def check_monotonic(conn: sqlite3.Connection) -> dict:
    """Strictly increasing, no duplicates, per timeframe - checked in SQL."""

    results = {}
    ok = True
    for timeframe in ("M1", "M5"):
        bad = conn.execute(
            """
            SELECT COUNT(*) AS n FROM (
                SELECT time_utc, LAG(time_utc) OVER (ORDER BY time_utc) AS prev
                FROM bars WHERE timeframe = ?
            ) WHERE prev IS NOT NULL AND time_utc <= prev
            """,
            (timeframe,),
        ).fetchone()["n"]
        total = conn.execute(
            "SELECT COUNT(*) AS n FROM bars WHERE timeframe = ?", (timeframe,)
        ).fetchone()["n"]
        distinct = conn.execute(
            "SELECT COUNT(DISTINCT time_utc) AS n FROM bars WHERE timeframe = ?", (timeframe,)
        ).fetchone()["n"]
        results[timeframe] = {"rows": total, "distinct": distinct, "non_increasing": bad}
        ok = ok and bad == 0 and total == distinct
    return {"ok": ok, **results}


def check_source_timestamps(
    conn: sqlite3.Connection, source_path: Path, *, expected_rows: int = 3234040
) -> dict:
    """Compare every raw TSV timestamp, in file order, with the corresponding DB UTC value.

    expected_rows is configurable for small synthetic regression fixtures;
    production validation retains the fixed, source-manifest row count.
    """

    cursor = conn.execute(
        "SELECT time_utc FROM bars WHERE timeframe='M1' ORDER BY time_utc"
    )
    compared = 0
    mismatch_count = 0
    mismatches: list[str] = []
    with source_path.open("r", encoding="utf-8", newline="") as handle:
        for line_number, line in enumerate(handle, start=1):
            line = line.rstrip("\r\n")
            if not line or line.startswith("<"):
                continue
            parts = line.split("\t")
            if len(parts) < 2:
                mismatch_count += 1
                if len(mismatches) < 10:
                    mismatches.append(f"line {line_number}: malformed timestamp row")
                continue
            try:
                expected = datetime.strptime(
                    f"{parts[0]} {parts[1]}", "%Y.%m.%d %H:%M:%S"
                ).replace(tzinfo=timezone.utc).isoformat()
            except ValueError as exc:
                mismatch_count += 1
                if len(mismatches) < 10:
                    mismatches.append(f"line {line_number}: invalid timestamp ({exc})")
                continue
            actual = cursor.fetchone()
            if actual is None:
                mismatch_count += 1
                if len(mismatches) < 10:
                    mismatches.append(f"line {line_number}: database ended before source")
                break
            compared += 1
            if actual["time_utc"] != expected:
                mismatch_count += 1
                if len(mismatches) < 10:
                    mismatches.append(
                        f"line {line_number}: source UTC {expected} != database {actual['time_utc']}"
                    )
    extra = cursor.fetchone() is not None
    if extra:
        mismatch_count += 1
        if len(mismatches) < 10:
            mismatches.append("database contains extra M1 timestamps after source EOF")
    return {
        "ok": mismatch_count == 0 and compared == expected_rows,
        "source_rows_compared": compared,
        "expected_source_rows": expected_rows,
        "extra_database_rows": extra,
        "mismatches": mismatches,
        "mismatch_count": mismatch_count,
        "interpretation": "raw TSV DATE/TIME parsed directly as UTC; no broker offset applied",
    }


def check_aggregation(conn: sqlite3.Connection, sample: int = SAMPLE_SIZE) -> dict:
    """A sampled M5 bar must equal the aggregation of its own M1 bars."""

    total = conn.execute("SELECT COUNT(*) AS n FROM bars WHERE timeframe='M5'").fetchone()["n"]
    picked = conn.execute(
        "SELECT time_utc FROM bars WHERE timeframe='M5' ORDER BY time_utc LIMIT ? OFFSET ?",
        (sample, max(0, total // 2)),
    ).fetchall()
    failures: list[str] = []
    partial = 0
    for row in picked:
        start = datetime.fromisoformat(row["time_utc"])
        end = start + timedelta(minutes=5)
        m1 = conn.execute(
            "SELECT open, high, low, close, tick_volume, spread_points FROM bars "
            "WHERE timeframe='M1' AND time_utc >= ? AND time_utc < ? ORDER BY time_utc",
            (start.isoformat(), end.isoformat()),
        ).fetchall()
        if not m1:
            failures.append(f"{row['time_utc']}: no M1 bars")
            continue
        if len(m1) < 5:
            partial += 1
        m5 = conn.execute(
            "SELECT open, high, low, close, tick_volume, spread_points FROM bars "
            "WHERE timeframe='M5' AND time_utc = ?",
            (row["time_utc"],),
        ).fetchone()
        expected = (
            m1[0]["open"],
            max(item["high"] for item in m1),
            min(item["low"] for item in m1),
            m1[-1]["close"],
            sum(item["tick_volume"] for item in m1),
            max(item["spread_points"] for item in m1),
        )
        actual = (
            m5["open"], m5["high"], m5["low"], m5["close"], m5["tick_volume"], m5["spread_points"]
        )
        if any(abs(a - b) > 1e-9 for a, b in zip(expected, actual)):
            failures.append(f"{row['time_utc']}: {expected} != {actual}")
    return {
        "ok": not failures,
        "sampled": len(picked),
        "partial_buckets_in_sample": partial,
        "failures": failures[:5],
        "failure_count": len(failures),
    }


def check_cross_artifact(artifacts: Path) -> dict:
    report_path = artifacts / "backtest_reference" / "report.json"
    lot_path = artifacts / "lot_commission" / "lot_commission.json"
    if not (report_path.is_file() and lot_path.is_file()):
        return {"ok": False, "reason": "missing backtest or lot/commission artifact"}
    report = json.loads(report_path.read_text(encoding="utf-8"))
    lot = json.loads(lot_path.read_text(encoding="utf-8"))
    result = report["result"]
    metrics = result["metrics"]
    reference_level = lot["levels"][0]
    problems: list[str] = []
    if int(metrics["trade_count"]) != int(lot["trade_count_reference"]):
        problems.append(
            f"trade count differs: report {metrics['trade_count']} vs lot map {lot['trade_count_reference']}"
        )
    if len(result.get("trades", [])) != int(metrics["trade_count"]):
        problems.append("report trades array does not match its own trade_count")
    if str(metrics["net_pnl_price_units"]) != str(reference_level["net_pnl_price_units"]):
        problems.append(
            f"net differs: report {metrics['net_pnl_price_units']} vs level {reference_level['net_pnl_price_units']}"
        )
    if int(lot["bars"]) != int(result["bars_seen"]):
        problems.append(f"bar count differs: report {result['bars_seen']} vs lot map {lot['bars']}")
    if reference_level["commission_per_round_trip_price_units"] != "0":
        problems.append("the first level is not the zero-commission reference")
    return {
        "ok": not problems,
        "problems": problems,
        "trades": int(metrics["trade_count"]),
        "bars": int(result["bars_seen"]),
        "net_pnl_price_units": str(metrics["net_pnl_price_units"]),
        "net_pnl_usd_at_0.01_lot": reference_level["net_pnl_usd_at_lots"],
        "pnl_unit": "price units per one abstract unit; USD at a fixed 0.01 lot = price_units * 100 oz * 0.01",
    }


def hash_artifacts(artifacts: Path) -> dict[str, str]:
    hashes: dict[str, str] = {}
    for path in sorted(artifacts.rglob("*")):
        if path.is_file() and path.suffix in (".json", ".md"):
            hashes[str(path.relative_to(artifacts)).replace("\\", "/")] = sha256_file(path)
    return hashes


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate research database and artifacts")
    parser.add_argument("--db", required=True)
    parser.add_argument("--artifacts", required=True)
    parser.add_argument("--source", default=str(ROOT / "data" / "raw" / "aronmarkets_xauusd_m1_20171001_20261204.tsv"))
    parser.add_argument("--out", default="")
    args = parser.parse_args(argv)

    db_path = Path(args.db)
    artifacts = Path(args.artifacts)
    conn = connect(db_path)
    try:
        source_hash = sha256_file(Path(args.source)) if Path(args.source).is_file() else ""
        checks = {
            "source_sha256": {
                "ok": source_hash == EXPECTED_SOURCE_SHA,
                "observed": source_hash,
                "expected": EXPECTED_SOURCE_SHA,
            },
            "counts": check_counts(conn),
            "monotonic": check_monotonic(conn),
            "source_utc_timestamp_match": check_source_timestamps(conn, Path(args.source)),
            "m5_aggregation": check_aggregation(conn),
        }
    finally:
        conn.close()
    checks["cross_artifact"] = check_cross_artifact(artifacts)

    payload = {
        "schema": SCHEMA,
        "validated_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "db": str(db_path),
        "db_bytes": db_path.stat().st_size,
        "db_sha256": sha256_file(db_path),
        "checks": checks,
        "artifacts": hash_artifacts(artifacts),
        "ok": all(check.get("ok") for check in checks.values()),
        "provisional": [
            "historical broker server wall-clock/DST rule is unverified; server-session and server-day conclusions remain blocked",
            "commission schedule for the DEMO server is unverified",
        ],
    }
    text = json.dumps(payload, indent=2, sort_keys=True) + "\n"
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8", newline="\n")
    print(json.dumps({name: check.get("ok") for name, check in checks.items()} | {"overall": payload["ok"]}, indent=2))
    return 0 if payload["ok"] else 2


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
