"""F02: duplicate timestamps and invalid candles must never be persisted."""

from __future__ import annotations

import sqlite3
from dataclasses import replace
from datetime import datetime, timedelta, timezone

import pytest

from guardian.application.market_data_service import MarketDataService, MarketRunConfig
from guardian.contracts.market import MarketBar, Timeframe
from guardian.contracts.schemas import SymbolSpec
from guardian.domain.market.broker_clock import BrokerClock
from guardian.domain.market.session import SessionCalendar
from guardian.storage.db import apply_migrations, connect
from guardian.storage.market_store import MarketStore

START = datetime(2026, 11, 4, 14, 0, tzinfo=timezone.utc)
NOW = START + timedelta(hours=1, minutes=1)

GOOD_SPEC = SymbolSpec(
    name="XAUUSD.",
    path=r"Pure\Spot Metals\Gold\XAUUSD.",
    description="Gold vs US Dollar / Spot",
    trade_mode=4,
    digits=2,
    point=0.01,
    tick_size=0.01,
    contract_size=100.0,
    currency_base="USD",
    currency_profit="USD",
    visible=True,
)

DEMO = {
    "trade_mode": "DEMO",
    "server": "AronMarkets-Demo",
    "company": "Aron Markets Ltd",
    "currency": "USD",
    "leverage": "400",
}


def series(n: int = 60, tf: Timeframe = Timeframe.M1, start: datetime = START) -> list[MarketBar]:
    step = tf.minutes
    out = []
    for i in range(n):
        out.append(
            MarketBar(
                symbol="XAUUSD.",
                timeframe=tf,
                time_utc=start + timedelta(minutes=step * i),
                open=4000.0,
                high=4001.0,
                low=3999.0,
                close=4000.5,
                tick_volume=5,
                spread_points=20,
            )
        )
    return out


class FakeMarketAdapter:
    def __init__(self, *, bars=None):
        self._bars = bars or {}
        self.broker_clock = BrokerClock()

    def estimate_server_offset(self, symbol, samples=10, pause_s=0.0):
        return (7200, 0, 10)

    def attach(self):
        return {"terminal_path": r"C:\Program Files\Aron Markets MT5", "build": 6230}

    def detach(self):
        return None

    def account_identity(self):
        return dict(DEMO)

    def symbol_specs(self):
        return [GOOD_SPEC]

    def rates(self, symbol, timeframe, count):
        return list(self._bars.get(timeframe, []))


@pytest.fixture()
def store(tmp_path, project_root):
    conn = connect(tmp_path / "market.sqlite3")
    apply_migrations(conn, project_root / "migrations")
    return MarketStore(conn, quota_bytes=50_000_000)


def service(adapter, store):
    return MarketDataService(
        adapter, store, SessionCalendar(), MarketRunConfig(), clock=lambda: NOW
    )


def test_duplicate_timestamp_batch_is_deduped_before_persistence(store):
    bars = series()
    bars.insert(10, bars[10])
    outcome = service(FakeMarketAdapter(bars={Timeframe.M1: bars}), store).collect_bars(
        [Timeframe.M1], 61
    )

    assert outcome.status == "DEGRADED"
    run = outcome.runs[0]
    assert run.status == "DEGRADED"
    assert "duplicates:1" in run.reason
    count = store._conn.execute("SELECT COUNT(*) AS c FROM bars").fetchone()["c"]
    distinct = store._conn.execute(
        "SELECT COUNT(DISTINCT time_utc) AS c FROM bars"
    ).fetchone()["c"]
    assert count == 60
    assert distinct == 60


def test_conflicting_duplicate_keeps_the_first_valid_bar(store):
    bars = series()
    conflict = replace(bars[10], close=4010.0, high=4011.0)
    batch = bars[:11] + [conflict] + bars[11:]
    outcome = service(FakeMarketAdapter(bars={Timeframe.M1: batch}), store).collect_bars(
        [Timeframe.M1], 61
    )

    assert outcome.status == "DEGRADED"
    row = store._conn.execute(
        "SELECT close FROM bars WHERE time_utc = ?", (bars[10].time_utc.isoformat(),)
    ).fetchone()
    assert row["close"] == bars[10].close
    assert store._conn.execute("SELECT COUNT(*) AS c FROM bars").fetchone()["c"] == 60


def test_invalid_candle_in_mixed_batch_is_not_persisted(store):
    bars = series()
    bars[5] = replace(bars[5], high=3990.0)
    outcome = service(FakeMarketAdapter(bars={Timeframe.M1: bars}), store).collect_bars(
        [Timeframe.M1], 60
    )

    assert outcome.status == "DEGRADED"
    assert "invalid_bars:1" in outcome.runs[0].reason
    assert store._conn.execute("SELECT COUNT(*) AS c FROM bars").fetchone()["c"] == 59


def test_repeated_duplicate_batch_submission_stays_consistent(store):
    bars = series()
    bars.insert(10, bars[10])
    adapter = FakeMarketAdapter(bars={Timeframe.M1: bars})
    first = service(adapter, store).collect_bars([Timeframe.M1], 61)
    second = service(adapter, store).collect_bars([Timeframe.M1], 61)

    assert first.status == "DEGRADED" and second.status == "DEGRADED"
    assert store._conn.execute("SELECT COUNT(*) AS c FROM bars").fetchone()["c"] == 60
    assert store._conn.execute("SELECT COUNT(*) AS c FROM bar_revisions").fetchone()["c"] == 60


def test_store_upsert_duplicate_timestamps_rolls_back(store):
    bars = series(n=3)
    duplicate_batch = bars + [bars[0]]

    with pytest.raises(sqlite3.IntegrityError):
        store.upsert_bars("run-dup", duplicate_batch)

    assert store._conn.execute("SELECT COUNT(*) AS c FROM bars").fetchone()["c"] == 0
    assert store._conn.execute("SELECT COUNT(*) AS c FROM bar_revisions").fetchone()["c"] == 0
    assert store._conn.execute("SELECT COUNT(*) AS c FROM bar_revision_payloads").fetchone()["c"] == 0
    assert store._conn.in_transaction is False


def test_integrity_error_marks_run_failed_without_partial_rows(store, monkeypatch):
    adapter = FakeMarketAdapter(bars={Timeframe.M1: series()})

    def boom(run_id, bars):
        raise sqlite3.IntegrityError("UNIQUE constraint failed: bars.symbol")

    monkeypatch.setattr(store, "upsert_bars", boom)
    outcome = service(adapter, store).collect_bars([Timeframe.M1], 60)

    assert outcome.status == "FAILED"
    run = outcome.runs[0]
    assert run.status == "FAILED"
    assert "persistence_integrity_error" in run.reason
    row = store._conn.execute(
        "SELECT status, reason FROM feed_runs WHERE run_id = ?", (run.run_id,)
    ).fetchone()
    assert row["status"] == "FAILED"
    assert "persistence_integrity_error" in row["reason"]
    assert store._conn.execute("SELECT COUNT(*) AS c FROM bars").fetchone()["c"] == 0


def test_empty_batch_fails_closed_and_persists_nothing(store):
    outcome = service(FakeMarketAdapter(bars={Timeframe.M1: []}), store).collect_bars(
        [Timeframe.M1], 60
    )

    assert outcome.status == "FAILED"
    assert outcome.runs[0].reason == "empty_series"
    assert store._conn.execute("SELECT COUNT(*) AS c FROM bars").fetchone()["c"] == 0
