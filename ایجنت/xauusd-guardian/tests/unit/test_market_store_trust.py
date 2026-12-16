"""Fail-closed trust filtering for operational MarketStore reads."""
from __future__ import annotations

from datetime import datetime, timezone

import pytest

from guardian.contracts.market import FeedRun, MarketBar, Timeframe
from guardian.storage.db import apply_migrations, connect
from guardian.storage.market_store import MarketStore

START = datetime(2026, 11, 4, 14, 0, tzinfo=timezone.utc)


@pytest.fixture()
def store(tmp_path, project_root):
    conn = connect(tmp_path / "market-trust.sqlite3")
    assert apply_migrations(conn, project_root / "migrations") == [1, 2, 3]
    return MarketStore(conn, quota_bytes=50_000_000), conn


def make_bar(minute: int) -> MarketBar:
    return MarketBar(
        symbol="XAUUSD.",
        timeframe=Timeframe.M1,
        time_utc=START.replace(minute=START.minute + minute),
        open=4000.0,
        high=4001.0,
        low=3999.0,
        close=4000.0,
        tick_volume=5,
    )


def add_run(store: MarketStore, run_id: str, status: str) -> None:
    store.record_run_start(
        FeedRun(
            run_id=run_id,
            symbol="XAUUSD.",
            kind="bars",
            timeframe=Timeframe.M1,
            started_utc=START,
        )
    )
    if status != "RUNNING":
        store.finish_run(run_id, status=status)


def test_last_bar_uses_latest_ok_run_and_ignores_newer_degraded_data(store):
    store, _ = store
    add_run(store, "ok", "OK")
    add_run(store, "degraded", "DEGRADED")
    store.upsert_bars("ok", [make_bar(0), make_bar(5)])
    store.upsert_bars("degraded", [make_bar(10)])

    result = store.last_bar("XAUUSD.", "M1")
    assert result is not None
    assert result["time_utc"].startswith("2026-11-04T14:05")


@pytest.mark.parametrize("status", ["RUNNING", "DEGRADED", "BLOCKED", "FAILED", "QUARANTINED"])
def test_last_bar_rejects_every_non_ok_run(store, status):
    store, _ = store
    add_run(store, "not-ok", status)
    store.upsert_bars("not-ok", [make_bar(0)])
    assert store.last_bar("XAUUSD.", "M1") is None


def test_last_bar_rejects_orphaned_run(store):
    store, _ = store
    store.upsert_bars("missing-run", [make_bar(0)])
    assert store.last_bar("XAUUSD.", "M1") is None


def test_health_diagnostics_include_degraded_and_orphaned_data(store):
    store, _ = store
    add_run(store, "ok", "OK")
    add_run(store, "degraded", "DEGRADED")
    store.upsert_bars("ok", [make_bar(0)])
    store.upsert_bars("degraded", [make_bar(1)])
    store.upsert_bars("orphaned", [make_bar(2)])

    health = store.health()
    assert health["bars"] == 3
    assert health["runs"] == 2