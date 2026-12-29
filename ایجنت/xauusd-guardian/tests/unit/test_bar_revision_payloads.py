"""R43-02: complete bar revision payload identity and reversible additive migration."""

from __future__ import annotations

import shutil
from datetime import datetime, timezone

from guardian.contracts.market import MarketBar, Timeframe
from guardian.storage.db import apply_migrations, connect, emit_reverse_sql, migration_history
from guardian.storage.market_store import MarketStore

START = datetime(2026, 12, 25, 12, 0, tzinfo=timezone.utc)


def migrations_through_0004(tmp_path, project_root):
    directory = tmp_path / "legacy-migrations"
    directory.mkdir(exist_ok=True)
    for name in ("0001_init.sql", "0002_market_data.sql", "0003_signals.sql", "0004_signal_lifecycle.sql"):
        shutil.copy(project_root / "migrations" / name, directory / name)
    (directory / "rollback").mkdir(exist_ok=True)
    shutil.copy(
        project_root / "migrations" / "rollback" / "0003_signals.down.sql",
        directory / "rollback" / "0003_signals.down.sql",
    )
    return directory


def _seed_legacy_revisions(conn):
    stamp = START.isoformat()
    conn.execute(
        "INSERT INTO feed_runs (run_id, symbol, kind, timeframe, started_utc, status) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        ("legacy-run", "XAUUSD.", "bars", "M1", stamp, "OK"),
    )
    conn.execute(
        "INSERT INTO bars (symbol, timeframe, time_utc, open, high, low, close, tick_volume, "
        "spread_points, real_volume, content_sha256, first_seen_utc, last_seen_utc, run_id) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        ("XAUUSD.", "M1", stamp, 4000.0, 4001.0, 3999.0, 4000.5, 10, 19, 25.0,
         "legacy-digest-2", stamp, stamp, "legacy-run"),
    )
    conn.executemany(
        "INSERT INTO bar_revisions (symbol, timeframe, time_utc, seen_utc, open, high, low, "
        "close, tick_volume, content_sha256, run_id) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        [
            ("XAUUSD.", "M1", stamp, stamp, 4000.0, 4001.0, 3999.0, 4000.0, 10,
             "legacy-digest-1", "legacy-run"),
            ("XAUUSD.", "M1", stamp, stamp, 4000.0, 4001.0, 3999.0, 4000.5, 10,
             "legacy-digest-2", "legacy-run"),
        ],
    )
    conn.commit()


def test_0005_marks_unrecoverable_legacy_payloads_unknown_and_reverses_safely(tmp_path, project_root):
    conn = connect(tmp_path / "legacy.sqlite3")
    assert apply_migrations(conn, migrations_through_0004(tmp_path, project_root)) == [1, 2, 3, 4]
    _seed_legacy_revisions(conn)
    before_bars = [tuple(row) for row in conn.execute("SELECT * FROM bars")]
    before_revisions = [tuple(row) for row in conn.execute("SELECT * FROM bar_revisions")]

    assert apply_migrations(conn, project_root / "migrations") == [5]
    assert apply_migrations(conn, project_root / "migrations") == []

    rows = conn.execute(
        "SELECT spread_points, real_volume, payload_status FROM bar_revision_payloads "
        "ORDER BY content_sha256"
    ).fetchall()
    assert [(r["spread_points"], r["real_volume"], r["payload_status"]) for r in rows] == [
        (None, None, "LEGACY_UNKNOWN"),
        (None, None, "LEGACY_UNKNOWN"),
    ]
    assert [tuple(row) for row in conn.execute("SELECT * FROM bars")] == before_bars
    assert [tuple(row) for row in conn.execute("SELECT * FROM bar_revisions")] == before_revisions
    assert conn.execute("PRAGMA foreign_key_check").fetchall() == []

    reverse_sql = emit_reverse_sql(conn, project_root / "migrations", 5)
    assert 'DROP TABLE main."bar_revision_payloads";' in reverse_sql
    assert conn.execute("SELECT COUNT(*) FROM bar_revision_payloads").fetchone()[0] == 2
    conn.executescript(reverse_sql)  # test-only operator simulation of the reviewed script

    assert conn.execute("SELECT COUNT(*) FROM bars").fetchone()[0] == 1
    assert conn.execute("SELECT COUNT(*) FROM bar_revisions").fetchone()[0] == 2
    assert "bar_revision_payloads" not in {
        row["name"] for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")
    }
    assert [m.version for m in migration_history(conn)] == [1, 2, 3, 4]


def test_market_store_captures_new_and_revised_payloads_in_one_identity(tmp_path, project_root):
    conn = connect(tmp_path / "current.sqlite3")
    assert apply_migrations(conn, project_root / "migrations") == [1, 2, 3, 4, 5]
    store = MarketStore(conn, quota_bytes=50_000_000)

    def bar(spread, real_volume):
        return MarketBar(
            symbol="XAUUSD.",
            timeframe=Timeframe.M1,
            time_utc=START,
            open=4000.0,
            high=4001.0,
            low=3999.0,
            close=4000.5,
            tick_volume=10,
            spread_points=spread,
            real_volume=real_volume,
        )

    assert store.upsert_bars("run-1", [bar(11, 3.0)]).inserted == 1
    assert store.upsert_bars("run-2", [bar(13, 7.0)]).revised == 1
    assert store.upsert_bars("run-3", [bar(11, 3.0)]).revised == 1

    rows = conn.execute(
        "SELECT spread_points, real_volume, payload_status FROM bar_revision_payloads "
        "ORDER BY spread_points"
    ).fetchall()
    assert [(r["spread_points"], r["real_volume"], r["payload_status"]) for r in rows] == [
        (11, 3.0, "CAPTURED"),
        (13, 7.0, "CAPTURED"),
    ]
    assert conn.execute("SELECT COUNT(*) FROM bar_revisions").fetchone()[0] == 2
    assert conn.execute("SELECT COUNT(*) FROM bar_revision_payloads").fetchone()[0] == 2
    assert conn.execute("PRAGMA foreign_key_check").fetchall() == []
