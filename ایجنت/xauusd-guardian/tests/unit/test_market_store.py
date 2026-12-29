"""Persistence: idempotency, revisions, dedupe, quota, run lifecycle."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from guardian.contracts.market import FeedRun, MarketBar, MarketTick, Timeframe
from guardian.storage.db import apply_migrations, connect
from guardian.storage.market_store import MarketStore, QuotaExceeded

START = datetime(2026, 11, 4, 14, 0, tzinfo=timezone.utc)


@pytest.fixture()
def store(tmp_path, project_root):
    conn = connect(tmp_path / "market.sqlite3")
    applied = apply_migrations(conn, project_root / "migrations")
    assert applied == [1, 2, 3, 4, 5], applied
    return MarketStore(conn, quota_bytes=50_000_000), conn


def bar(i=0, close=None, tf=Timeframe.M1, spread=0, real_volume=0.0):
    return MarketBar(
        symbol="XAUUSD.",
        timeframe=tf,
        time_utc=START + timedelta(minutes=i),
        open=4000.0,
        high=4001.0,
        low=3999.0,
        close=close if close is not None else 4000.0,
        tick_volume=5,
        spread_points=spread,
        real_volume=real_volume,
    )


def tick(ms=1_800_000_000_000, bid=4000.0, ask=4000.2):
    return MarketTick(symbol="XAUUSD.", time_utc=START, time_msc=ms, bid=bid, ask=ask)


def test_bars_are_idempotent(store):
    s, conn = store
    first = s.upsert_bars("run-1", [bar(0), bar(1)])
    assert (first.inserted, first.revised) == (2, 0)

    again = s.upsert_bars("run-2", [bar(0), bar(1)])
    assert (again.inserted, again.revised, again.unchanged) == (0, 0, 2)
    assert conn.execute("SELECT COUNT(*) FROM bars").fetchone()[0] == 2


def test_revised_bar_keeps_the_old_version(store):
    s, conn = store
    s.upsert_bars("run-1", [bar(0, close=4000.0)])
    result = s.upsert_bars("run-2", [bar(0, close=4050.0)])

    assert result.revised == 1
    assert conn.execute("SELECT COUNT(*) FROM bar_revisions").fetchone()[0] == 2
    current = conn.execute("SELECT close FROM bars").fetchone()[0]
    assert current == 4050.0


def test_ticks_dedupe_on_the_stated_key(store):
    s, conn = store
    inserted = s.insert_ticks("run-1", [tick(), tick(), tick(ask=4000.4)])
    assert inserted == 2
    assert conn.execute("SELECT COUNT(*) FROM ticks").fetchone()[0] == 2


def test_quota_is_enforced_per_chunk(store):
    s, _ = store
    s._quota = 1_000  # type: ignore[attr-defined]
    with pytest.raises(QuotaExceeded, match="quota"):
        s.insert_ticks("run-1", [tick(ms=1_800_000_000_000 + i) for i in range(100)])


def test_run_lifecycle_and_health(store):
    s, conn = store
    run = FeedRun(run_id="r1", symbol="XAUUSD.", kind="bars", timeframe=Timeframe.M1, started_utc=START)
    s.record_run_start(run)
    s.finish_run("r1", status="OK", inserted=2, gaps=0)

    row = conn.execute("SELECT status, inserted, finished_utc FROM feed_runs WHERE run_id='r1'").fetchone()
    assert row["status"] == "OK"
    assert row["inserted"] == 2
    assert row["finished_utc"] is not None

    health = s.health()
    assert health["bars"] == 0 and health["runs"] == 1


def test_gaps_and_quarantine_are_recorded(store):
    s, conn = store
    s.record_gaps("r1", "XAUUSD.", "M1", [(START, 3)])
    s.quarantine("r1", "XAUUSD.", "H1", "DAILY_RESOLUTION_DETECTED")

    assert conn.execute("SELECT SUM(bars_missing) FROM data_gaps").fetchone()[0] == 3
    assert conn.execute("SELECT reason FROM quarantined_series").fetchone()[0] == "DAILY_RESOLUTION_DETECTED"


def test_last_bar_is_returned(store):
    s, _ = store
    s.upsert_bars("r1", [bar(0), bar(5)])
    last = s.last_bar("XAUUSD.", "M1")
    assert last is not None
    assert last["time_utc"].startswith("2026-11-04T14:05")

def test_spread_only_revision_updates_persisted_bar(store):
    s, conn = store
    s.upsert_bars("run-1", [bar(0, spread=10)])
    result = s.upsert_bars("run-2", [bar(0, spread=12)])
    assert result.revised == 1
    row = conn.execute("SELECT spread_points, content_sha256 FROM bars").fetchone()
    assert row["spread_points"] == 12
    assert conn.execute("SELECT COUNT(*) FROM bar_revisions").fetchone()[0] == 2
    payloads = conn.execute(
        "SELECT spread_points, real_volume, payload_status FROM bar_revision_payloads "
        "ORDER BY spread_points"
    ).fetchall()
    assert [(r["spread_points"], r["real_volume"], r["payload_status"]) for r in payloads] == [
        (10, 0.0, "CAPTURED"),
        (12, 0.0, "CAPTURED"),
    ]


def test_real_volume_only_revision_updates_persisted_bar(store):
    s, conn = store
    s.upsert_bars("run-1", [bar(0, real_volume=3.0)])
    result = s.upsert_bars("run-2", [bar(0, real_volume=7.0)])
    assert result.revised == 1
    row = conn.execute("SELECT real_volume FROM bars").fetchone()
    assert row["real_volume"] == 7.0
    payloads = conn.execute(
        "SELECT spread_points, real_volume, payload_status FROM bar_revision_payloads "
        "ORDER BY real_volume"
    ).fetchall()
    assert [(r["spread_points"], r["real_volume"], r["payload_status"]) for r in payloads] == [
        (0, 3.0, "CAPTURED"),
        (0, 7.0, "CAPTURED"),
    ]


def test_duplicate_timestamp_in_same_batch_is_not_inserted_twice(store):
    s, conn = store
    result = s.upsert_bars("run-1", [bar(0), bar(0)])
    assert (result.inserted, result.revised, result.unchanged) == (1, 0, 1)
    assert conn.execute("SELECT COUNT(*) FROM bars").fetchone()[0] == 1
    assert conn.execute("SELECT COUNT(*) FROM bar_revisions").fetchone()[0] == 1
    assert conn.execute("SELECT COUNT(*) FROM bar_revision_payloads").fetchone()[0] == 1


def test_duplicate_timestamp_with_revision_in_same_batch_is_serialized(store):
    s, conn = store
    result = s.upsert_bars("run-1", [bar(0, spread=10), bar(0, spread=12)])
    assert (result.inserted, result.revised, result.unchanged) == (1, 1, 0)
    assert conn.execute("SELECT spread_points FROM bars").fetchone()[0] == 12
    assert conn.execute("SELECT COUNT(*) FROM bar_revisions").fetchone()[0] == 2
    assert conn.execute("SELECT COUNT(*) FROM bar_revision_payloads").fetchone()[0] == 2


def test_legacy_digest_is_upgraded_without_false_market_revision(store):
    import hashlib

    s, conn = store
    current = bar(0, spread=10, real_volume=3.0)
    s.upsert_bars("run-1", [current])
    legacy_raw = (
        f"{current.open!r}|{current.high!r}|{current.low!r}|"
        f"{current.close!r}|{current.tick_volume}"
    )
    legacy = "sha256:" + hashlib.sha256(legacy_raw.encode("utf-8")).hexdigest()
    conn.execute("UPDATE bars SET content_sha256 = ?", (legacy,))
    conn.commit()

    result = s.upsert_bars("run-2", [current])
    assert (result.inserted, result.revised, result.unchanged) == (0, 0, 1)
    assert conn.execute("SELECT content_sha256 FROM bars").fetchone()[0] == current.content_sha256
    assert conn.execute("SELECT COUNT(*) FROM bar_revisions").fetchone()[0] == 1


def test_upsert_batch_rolls_back_when_revision_payload_write_fails(store):
    import sqlite3

    s, conn = store
    conn.execute("DROP TABLE bar_revision_payloads")
    conn.commit()

    with pytest.raises(sqlite3.OperationalError, match="bar_revision_payloads"):
        s.upsert_bars("run-1", [bar(0)])

    assert conn.execute("SELECT COUNT(*) FROM bars").fetchone()[0] == 0
    assert conn.execute("SELECT COUNT(*) FROM bar_revisions").fetchone()[0] == 0
