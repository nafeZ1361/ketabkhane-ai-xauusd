"""S6: migration 0003 is additive; its reverse is validated and emitted, never executed."""

from __future__ import annotations

import hashlib
import shutil
import sqlite3
from datetime import datetime, timezone

import pytest

from guardian.storage.db import (
    MigrationError,
    apply_migrations,
    connect,
    discover_down_migrations,
    discover_migrations,
    migration_history,
    migration_provenance,
    emit_reverse_sql,
    reversal_plan,
)


def revert_migration(conn, migrations_dir, version, **kwargs):
    """Operator stand-in.

    The library no longer executes destructive DDL, so the test suite does what a human
    would do: emit the reviewed script and run it by hand.
    """
    script = emit_reverse_sql(conn, migrations_dir, version, **kwargs)
    try:
        conn.executescript(script)
    except Exception:
        if conn.in_transaction:
            conn.rollback()
        raise
    return version

START = datetime(2026, 11, 5, 8, 0, tzinfo=timezone.utc)
BAR_COLUMNS = (
    "symbol, timeframe, time_utc, open, high, low, close, tick_volume, "
    "spread_points, real_volume, content_sha256, first_seen_utc, last_seen_utc, run_id"
)
OWNED_INDEXES = {"idx_signals_run", "idx_signal_runs_window"}


def seed_pre_0003(conn) -> None:
    """Rows that exist before 0003 is applied and must survive a reversal."""
    conn.execute(
        "INSERT INTO feed_runs (run_id, symbol, kind, started_utc, status) VALUES (?,?,?,?,?)",
        ("run-keep", "XAUUSD.", "bars", START.isoformat(), "OK"),
    )
    conn.execute(
        f"INSERT INTO bars ({BAR_COLUMNS}) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        ("XAUUSD.", "M5", START.isoformat(), 1.0, 2.0, 0.5, 1.5, 10, 0, 0.0, "sha", "x", "y", "run-keep"),
    )
    conn.commit()


def pre_0003_snapshot(conn) -> tuple[int, int, float]:
    return (
        conn.execute("SELECT COUNT(*) AS c FROM bars").fetchone()["c"],
        conn.execute("SELECT COUNT(*) AS c FROM feed_runs").fetchone()["c"],
        conn.execute("SELECT close FROM bars").fetchone()["close"],
    )


def table_names(conn) -> set[str]:
    return {row["name"] for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}


def index_names(conn) -> set[str]:
    return {row["name"] for row in conn.execute("SELECT name FROM sqlite_master WHERE type='index'")}


def legacy_dir(tmp_path, project_root):
    """A migrations directory containing only what existed before 0003."""
    legacy = tmp_path / "legacy"
    legacy.mkdir()
    for name in ("0001_init.sql", "0002_market_data.sql"):
        shutil.copy(project_root / "migrations" / name, legacy / name)
    return legacy


def migrations_through_0003(tmp_path, project_root):
    """A migration directory frozen at the pre-0004 schema generation."""
    migrations = tmp_path / "migrations-through-0003"
    migrations.mkdir(exist_ok=True)
    for name in ("0001_init.sql", "0002_market_data.sql", "0003_signals.sql"):
        shutil.copy(project_root / "migrations" / name, migrations / name)
    rollback = migrations / "rollback"
    rollback.mkdir(exist_ok=True)
    shutil.copy(
        project_root / "migrations" / "rollback" / "0003_signals.down.sql",
        rollback / "0003_signals.down.sql",
    )
    return migrations


def prepared_db(tmp_path, project_root, name: str):
    """A database at 0001+0002 with pre-0003 rows, then 0003 applied."""
    conn = connect(tmp_path / name)
    assert apply_migrations(conn, legacy_dir(tmp_path, project_root)) == [1, 2]
    seed_pre_0003(conn)
    assert apply_migrations(conn, migrations_through_0003(tmp_path, project_root)) == [3]
    return conn


def test_revert_removes_only_the_0003_objects(tmp_path, project_root):
    conn = connect(tmp_path / "revert.sqlite3")
    assert apply_migrations(conn, legacy_dir(tmp_path, project_root)) == [1, 2]
    seed_pre_0003(conn)
    before = pre_0003_snapshot(conn)

    assert apply_migrations(conn, migrations_through_0003(tmp_path, project_root)) == [3]
    assert {"signals", "signal_runs"} <= table_names(conn)

    assert revert_migration(conn, project_root / "migrations", 3) == 3

    remaining = table_names(conn)
    assert "signals" not in remaining
    assert "signal_runs" not in remaining
    assert pre_0003_snapshot(conn) == before, "reversing 0003 must not touch pre-0003 rows"
    assert [m.version for m in migration_history(conn)] == [1, 2]
    assert "schema_migrations" in remaining


def test_reapply_after_revert_is_deterministic(tmp_path, project_root):
    conn = connect(tmp_path / "reapply.sqlite3")
    apply_migrations(conn, legacy_dir(tmp_path, project_root))
    seed_pre_0003(conn)
    before = pre_0003_snapshot(conn)

    apply_migrations(conn, migrations_through_0003(tmp_path, project_root))
    revert_migration(conn, project_root / "migrations", 3)

    assert apply_migrations(conn, migrations_through_0003(tmp_path, project_root)) == [3]
    assert {"signals", "signal_runs"} <= table_names(conn)
    assert pre_0003_snapshot(conn) == before
    assert [m.version for m in migration_history(conn)] == [1, 2, 3]
    # a second apply is a no-op, not a re-run
    assert apply_migrations(conn, migrations_through_0003(tmp_path, project_root)) == []


def test_revert_refuses_an_unapplied_version(tmp_path, project_root):
    conn = connect(tmp_path / "unapplied.sqlite3")
    apply_migrations(conn, legacy_dir(tmp_path, project_root))

    with pytest.raises(MigrationError, match="is not applied"):
        revert_migration(conn, project_root / "migrations", 3)


def test_revert_refuses_out_of_order(tmp_path, project_root):
    migrations = tmp_path / "mig"
    shutil.copytree(project_root / "migrations", migrations)
    (migrations / "0005_probe.sql").write_text("CREATE TABLE probe (id INTEGER PRIMARY KEY);\n", encoding="utf-8")
    (migrations / "rollback" / "0005_probe.down.sql").write_text("DROP TABLE probe;\n", encoding="utf-8")

    conn = connect(tmp_path / "ordering.sqlite3")
    assert apply_migrations(conn, migrations) == [1, 2, 3, 4, 5]

    with pytest.raises(MigrationError, match="later migrations"):
        revert_migration(conn, migrations, 3)
    assert {"signals", "signal_runs", "probe"} <= table_names(conn)


def test_revert_requires_exactly_one_down_file(tmp_path, project_root):
    migrations = tmp_path / "mig"
    migrations = migrations_through_0003(tmp_path, project_root)
    shutil.rmtree(migrations / "rollback")

    conn = connect(tmp_path / "nodown.sqlite3")
    apply_migrations(conn, migrations)

    with pytest.raises(MigrationError, match="exactly one down migration"):
        revert_migration(conn, migrations, 3)
    assert "signals" in table_names(conn)


def test_revert_refuses_a_forward_file_that_changed(tmp_path, project_root):
    migrations = tmp_path / "mig"
    migrations = migrations_through_0003(tmp_path, project_root)
    conn = connect(tmp_path / "tampered.sqlite3")
    apply_migrations(conn, migrations)

    target = migrations / "0003_signals.sql"
    target.write_text(target.read_text(encoding="utf-8") + "\n-- edited after apply\n", encoding="utf-8")

    with pytest.raises(MigrationError, match="changed after being applied"):
        revert_migration(conn, migrations, 3)
    assert "signals" in table_names(conn)


def test_revert_is_atomic_when_a_table_is_missing(tmp_path, project_root):
    """Negative control for the atomicity defect: a failed DROP must undo the rest.

    ``signals`` is dropped first inside the transaction; if ``signal_runs`` then
    fails, the rollback must bring ``signals`` back and leave the 0003 row in the
    ledger. A non-transactional implementation would leave the schema half gone
    while still claiming 0003 is applied.
    """
    conn = connect(tmp_path / "atomic.sqlite3")
    apply_migrations(conn, migrations_through_0003(tmp_path, project_root))

    conn.execute("DROP TABLE signal_runs")
    conn.commit()

    with pytest.raises(sqlite3.OperationalError):
        revert_migration(conn, project_root / "migrations", 3)

    assert "signals" in table_names(conn), "the first DROP must have been rolled back"
    assert [m.version for m in migration_history(conn)] == [1, 2, 3]


def test_down_file_is_never_discovered_as_a_forward_migration(tmp_path, project_root):
    forward = [p.name for p in discover_migrations(project_root / "migrations")]
    assert forward == ["0001_init.sql", "0002_market_data.sql", "0003_signals.sql", "0004_bar_revision_payloads.sql"]
    assert all(".down." not in name for name in forward)

    down = [p.name for p in discover_down_migrations(project_root / "migrations" / "rollback")]
    assert down == ["0003_signals.down.sql", "0004_bar_revision_payloads.down.sql"]

    conn = connect(tmp_path / "discovery.sqlite3")
    assert apply_migrations(conn, project_root / "migrations") == [1, 2, 3, 4]


# --------------------------------------------------------------------------- #
# S6 hardening: the reverse may not reach anything the forward did not create
# --------------------------------------------------------------------------- #


def test_down_script_may_only_drop_objects_the_forward_created(tmp_path, project_root):
    """Mutation control: a reverse that reaches a pre-0003 table must be refused.

    Without the whitelist this script would drop ``bars`` — real pre-0003 data —
    and still delete the ``schema_migrations`` row, recording a reversal that
    destroyed history.
    """
    migrations = tmp_path / "mig"
    migrations = migrations_through_0003(tmp_path, project_root)
    (migrations / "rollback" / "0003_signals.down.sql").write_text(
        "DROP TABLE signals;\nDROP TABLE signal_runs;\nDROP TABLE bars;\n", encoding="utf-8"
    )

    conn = connect(tmp_path / "foreign.sqlite3")
    assert apply_migrations(conn, legacy_dir(tmp_path, project_root)) == [1, 2]
    seed_pre_0003(conn)
    assert apply_migrations(conn, migrations) == [3]

    with pytest.raises(MigrationError, match="did not create"):
        revert_migration(conn, migrations, 3)

    assert {"signals", "signal_runs", "bars", "feed_runs"} <= table_names(conn)
    assert pre_0003_snapshot(conn) == (1, 1, 1.5)
    assert [m.version for m in migration_history(conn)] == [1, 2, 3]


def test_down_script_rejects_anything_that_is_not_a_plain_drop(tmp_path, project_root):
    migrations = tmp_path / "mig"
    migrations = migrations_through_0003(tmp_path, project_root)

    conn = connect(tmp_path / "nonstd.sqlite3")
    apply_migrations(conn, migrations)
    seed_pre_0003(conn)

    (migrations / "rollback" / "0003_signals.down.sql").write_text("DELETE FROM bars;\n", encoding="utf-8")
    with pytest.raises(MigrationError, match="not a plain DROP"):
        revert_migration(conn, migrations, 3)

    (migrations / "rollback" / "0003_signals.down.sql").write_text(
        "-- harmless looking\nDROP TABLE signals;\nALTER TABLE bars ADD COLUMN note TEXT;\n",
        encoding="utf-8",
    )
    with pytest.raises(MigrationError, match="not a plain DROP"):
        revert_migration(conn, migrations, 3)

    assert pre_0003_snapshot(conn) == (1, 1, 1.5)
    assert "signals" in table_names(conn)


def test_revert_refuses_a_drifted_table(tmp_path, project_root):
    """If the live table is not the one 0003 declares, dropping it would lose data."""
    conn = prepared_db(tmp_path, project_root, "drift.sqlite3")
    conn.execute("ALTER TABLE signals ADD COLUMN note TEXT")
    conn.commit()

    with pytest.raises(MigrationError, match="drifted"):
        revert_migration(conn, project_root / "migrations", 3)

    assert {"signals", "signal_runs"} <= table_names(conn)
    assert [m.version for m in migration_history(conn)] == [1, 2, 3]


def test_incomplete_down_script_is_refused_and_rolled_back(tmp_path, project_root):
    """Post-condition control: dropping only half of 0003 must leave no trace."""
    migrations = tmp_path / "mig"
    shutil.copytree(project_root / "migrations", migrations)
    conn = prepared_db(tmp_path, project_root, "partial.sqlite3")
    before = pre_0003_snapshot(conn)

    (migrations / "rollback" / "0003_signals.down.sql").write_text("DROP TABLE signals;\n", encoding="utf-8")

    with pytest.raises(MigrationError, match="leaves objects behind"):
        revert_migration(conn, migrations, 3)

    assert {"signals", "signal_runs"} <= table_names(conn), "the partial reversal must be rolled back"
    assert pre_0003_snapshot(conn) == before
    assert [m.version for m in migration_history(conn)] == [1, 2, 3]


def test_reversal_plan_is_reviewable_before_acting(tmp_path, project_root):
    conn = prepared_db(tmp_path, project_root, "plan.sqlite3")

    plan = reversal_plan(conn, project_root / "migrations", 3)

    assert plan.version == 3
    assert plan.forward_filename == "0003_signals.sql"
    assert plan.down_filename == "0003_signals.down.sql"
    assert plan.tables == ("signal_runs", "signals")
    assert plan.indexes == ("idx_signal_runs_window", "idx_signals_run")
    assert len(plan.drops) == 2

    down_text = (project_root / "migrations" / "rollback" / "0003_signals.down.sql").read_text(encoding="utf-8")
    assert plan.down_sha256 == "sha256:" + hashlib.sha256(down_text.encode("utf-8")).hexdigest()
    assert {"signals", "signal_runs"} <= table_names(conn), "a plan must not change the schema"


def test_forward_file_copied_into_rollback_is_not_a_candidate(tmp_path, project_root):
    """Only ``NNNN_name.down.sql`` counts; a stray forward copy leaves one candidate."""
    migrations = tmp_path / "mig"
    shutil.copytree(project_root / "migrations", migrations)
    shutil.copy(migrations / "0003_signals.sql", migrations / "rollback" / "0003_signals.sql")

    names = [p.name for p in discover_down_migrations(migrations / "rollback")]
    assert names == ["0003_signals.down.sql", "0004_bar_revision_payloads.down.sql"]

    conn = prepared_db(tmp_path, project_root, "stray.sqlite3")
    assert revert_migration(conn, migrations, 3) == 3
    assert "signals" not in table_names(conn)


def test_revert_removes_the_0003_indexes(tmp_path, project_root):
    conn = prepared_db(tmp_path, project_root, "indexes.sqlite3")
    assert OWNED_INDEXES <= index_names(conn)

    revert_migration(conn, project_root / "migrations", 3)

    assert not (OWNED_INDEXES & index_names(conn))


# --------------------------------------------------------------------------- #
# S7 finding F1: adoption of a pre-existing table must be refused at apply time
# --------------------------------------------------------------------------- #


def test_apply_refuses_to_adopt_a_preexisting_table(tmp_path, project_root):
    """F1 regression: a same-named pre-0003 table must never be adopted, so it can never be dropped.

    The pre-existing table has the same nine column names as 0003 declares but
    different types and no primary key — the shape a pre-S5 prototype would have.
    Before the fix, apply recorded 0003 anyway and the reverse deleted the rows.
    """
    conn = connect(tmp_path / "adopt.sqlite3")
    assert apply_migrations(conn, legacy_dir(tmp_path, project_root)) == [1, 2]
    conn.execute(
        "CREATE TABLE signals (symbol TEXT, timeframe TEXT, bar_time_utc TEXT, strategy_id TEXT, "
        "direction TEXT, strength REAL, reason_code TEXT, run_id INTEGER, created_utc TEXT)"
    )
    conn.execute(
        "INSERT INTO signals (symbol, timeframe, bar_time_utc, strategy_id, direction, strength, "
        "reason_code, run_id, created_utc) VALUES (?,?,?,?,?,?,?,?,?)",
        ("XAUUSD.", "M5", START.isoformat(), "legacy", "LONG", 0.5, "LEGACY", 7, START.isoformat()),
    )
    conn.commit()

    with pytest.raises(MigrationError, match="would adopt"):
        apply_migrations(conn, migrations_through_0003(tmp_path, project_root))

    assert [m.version for m in migration_history(conn)] == [1, 2], "an adoption must not be recorded"
    assert conn.execute("SELECT COUNT(*) AS c FROM signals").fetchone()["c"] == 1
    assert "signal_runs" not in table_names(conn)

    with pytest.raises(MigrationError, match="is not applied"):
        revert_migration(conn, project_root / "migrations", 3)
    assert conn.execute("SELECT COUNT(*) AS c FROM signals").fetchone()["c"] == 1


def test_revert_refuses_a_table_replaced_after_apply(tmp_path, project_root):
    """Type-only drift: same column names, different declared type, must be refused."""
    conn = prepared_db(tmp_path, project_root, "replaced.sqlite3")
    conn.execute("DROP TABLE signals")
    conn.execute(
        "CREATE TABLE signals (symbol TEXT, timeframe TEXT, bar_time_utc TEXT, strategy_id TEXT, "
        "direction TEXT, strength REAL, reason_code TEXT, run_id INTEGER, created_utc TEXT)"
    )
    conn.commit()

    with pytest.raises(MigrationError, match="drifted"):
        revert_migration(conn, project_root / "migrations", 3)

    assert "signals" in table_names(conn)
    assert [m.version for m in migration_history(conn)] == [1, 2, 3]


def test_comment_in_forward_cannot_widen_the_reverse_whitelist(tmp_path, project_root):
    """A ``--`` comment must not turn a real table into a legal DROP target."""
    migrations = tmp_path / "mig"
    shutil.copytree(project_root / "migrations", migrations)
    (migrations / "0005_probe.sql").write_text(
        "-- a comment is not a drop licence: CREATE TABLE bars\n"
        "CREATE TABLE probe (id INTEGER PRIMARY KEY);\n",
        encoding="utf-8",
    )
    (migrations / "rollback" / "0005_probe.down.sql").write_text(
        "DROP TABLE probe;\nDROP TABLE bars;\n", encoding="utf-8"
    )

    conn = connect(tmp_path / "comment.sqlite3")
    assert apply_migrations(conn, migrations) == [1, 2, 3, 4, 5]
    seed_pre_0003(conn)

    with pytest.raises(MigrationError, match="did not create"):
        revert_migration(conn, migrations, 5)

    assert "bars" in table_names(conn)
    assert pre_0003_snapshot(conn) == (1, 1, 1.5)
    assert [m.version for m in migration_history(conn)] == [1, 2, 3, 4, 5]


# --------------------------------------------------------------------------- #
# S7 round 2: SQLite identifiers are case-insensitive, and apply must be atomic
# --------------------------------------------------------------------------- #


@pytest.mark.parametrize("variant", ["SIGNALS", "Signals", "sIgNaLs"])
def test_adoption_is_refused_regardless_of_identifier_case(tmp_path, project_root, variant):
    """SQLite resolves ``SIGNALS`` to the same object as ``signals``, so the guard must too."""
    conn = connect(tmp_path / f"case_{variant}.sqlite3")
    assert apply_migrations(conn, legacy_dir(tmp_path, project_root)) == [1, 2]
    conn.execute(
        f"CREATE TABLE {variant} (symbol TEXT, timeframe TEXT, bar_time_utc TEXT, strategy_id TEXT, "
        "direction TEXT, strength TEXT, reason_code TEXT, run_id TEXT, created_utc TEXT)"
    )
    conn.execute(
        f"INSERT INTO {variant} VALUES ('XAUUSD.','M5','t','legacy','LONG','0.5','LEGACY','r','t')"
    )
    conn.commit()

    with pytest.raises(MigrationError, match="would adopt"):
        apply_migrations(conn, migrations_through_0003(tmp_path, project_root))

    assert [m.version for m in migration_history(conn)] == [1, 2]
    assert conn.execute(f"SELECT COUNT(*) AS c FROM {variant}").fetchone()["c"] == 1


def test_failed_migration_leaves_no_partial_schema(tmp_path, project_root):
    """DDL and the ledger row are one transaction: a failure must leave neither."""
    migrations = tmp_path / "mig"
    shutil.copytree(project_root / "migrations", migrations)
    (migrations / "0005_probe.sql").write_text(
        "CREATE TABLE probe (id INTEGER PRIMARY KEY, tag TEXT UNIQUE);\n"
        "INSERT INTO probe (id, tag) VALUES (1, 'a');\n"
        "INSERT INTO probe (id, tag) VALUES (2, 'a');\n",
        encoding="utf-8",
    )

    conn = connect(tmp_path / "partial.sqlite3")
    with pytest.raises(sqlite3.IntegrityError):
        apply_migrations(conn, migrations)

    assert "probe" not in table_names(conn), "a failed migration must not leave its objects behind"
    assert [m.version for m in migration_history(conn)] == [1, 2, 3, 4]


# --------------------------------------------------------------------------- #
# S7 round 3: provenance, schema qualification, quoted identifiers
# --------------------------------------------------------------------------- #


def test_legacy_database_without_provenance_refuses_revert(tmp_path, project_root):
    """A database applied by the pre-provenance build has no safe reverse; refuse it."""
    conn = connect(tmp_path / "legacy.sqlite3")
    assert apply_migrations(conn, legacy_dir(tmp_path, project_root)) == [1, 2]

    conn.execute(
        "CREATE TABLE signals (symbol TEXT, timeframe TEXT, bar_time_utc TEXT, strategy_id TEXT, "
        "direction TEXT, strength TEXT, reason_code TEXT, run_id TEXT, created_utc TEXT)"
    )
    conn.execute(
        "CREATE TABLE signal_runs (run_id TEXT PRIMARY KEY, symbol TEXT, strategy_id TEXT, "
        "timeframe TEXT, from_utc TEXT, to_utc TEXT, bars_seen INTEGER, signals INTEGER, "
        "written INTEGER, identical INTEGER, status TEXT, created_utc TEXT)"
    )
    digest = "sha256:" + hashlib.sha256(
        (project_root / "migrations" / "0003_signals.sql").read_text(encoding="utf-8").encode("utf-8")
    ).hexdigest()
    conn.execute(
        "INSERT INTO schema_migrations (version, filename, sha256, applied_at) VALUES (?,?,?,?)",
        (3, "0003_signals.sql", digest, START.isoformat()),
    )
    conn.execute(
        "INSERT INTO signals VALUES ('XAUUSD.','M5','t','legacy','LONG','0.5','LEGACY','r','t')"
    )
    conn.commit()

    with pytest.raises(MigrationError, match="no object provenance"):
        revert_migration(conn, project_root / "migrations", 3)

    assert "signals" in table_names(conn)
    assert conn.execute("SELECT COUNT(*) AS c FROM signals").fetchone()["c"] == 1
    assert [m.version for m in migration_history(conn)] == [1, 2, 3]


def test_revert_never_targets_a_temp_table(tmp_path, project_root):
    """An unqualified DROP resolves against temp first; the reverse must not be able to."""
    conn = prepared_db(tmp_path, project_root, "temp.sqlite3")
    conn.execute("DROP TABLE signals")
    conn.execute("CREATE TEMP TABLE signals (x INTEGER)")
    conn.execute("INSERT INTO temp.signals VALUES (1)")
    conn.commit()

    with pytest.raises(sqlite3.OperationalError):
        revert_migration(conn, project_root / "migrations", 3)

    assert conn.execute("SELECT COUNT(*) AS c FROM temp.signals").fetchone()["c"] == 1
    assert [m.version for m in migration_history(conn)] == [1, 2, 3]


def test_apply_refuses_adoption_of_a_quoted_declaration(tmp_path, project_root):
    """``CREATE TABLE IF NOT EXISTS "probe_q"`` must be parsed, not ignored."""
    migrations = tmp_path / "mig"
    shutil.copytree(project_root / "migrations", migrations)
    (migrations / "0005_probe.sql").write_text(
        'CREATE TABLE IF NOT EXISTS "probe_q" (id INTEGER PRIMARY KEY);\n', encoding="utf-8"
    )
    (migrations / "rollback" / "0005_probe.down.sql").write_text(
        'DROP TABLE "probe_q";\n', encoding="utf-8"
    )

    conn = connect(tmp_path / "quoted.sqlite3")
    assert apply_migrations(conn, legacy_dir(tmp_path, project_root)) == [1, 2]
    conn.execute('CREATE TABLE "PROBE_Q" (id INTEGER PRIMARY KEY, legacy TEXT)')
    conn.commit()

    with pytest.raises(MigrationError, match="would adopt"):
        apply_migrations(conn, migrations)

    assert [m.version for m in migration_history(conn)] == [1, 2, 3, 4]
    columns = {row["name"] for row in conn.execute('PRAGMA main.table_info("PROBE_Q")')}
    assert "legacy" in columns, "the pre-existing table must be left exactly as it was"


def test_down_file_may_use_quoted_and_main_qualified_names(tmp_path, project_root):
    """The parser accepts the identifier spellings SQLite accepts — on both sides."""
    migrations = tmp_path / "mig"
    shutil.copytree(project_root / "migrations", migrations)
    (migrations / "0005_probe.sql").write_text(
        'CREATE TABLE "probe_q" (id INTEGER PRIMARY KEY);\n', encoding="utf-8"
    )
    (migrations / "rollback" / "0005_probe.down.sql").write_text(
        'DROP TABLE main."probe_q";\n', encoding="utf-8"
    )

    conn = connect(tmp_path / "qualified.sqlite3")
    assert apply_migrations(conn, migrations) == [1, 2, 3, 4, 5]
    assert revert_migration(conn, migrations, 5) == 5
    assert "probe_q" not in table_names(conn)
    assert [m.version for m in migration_history(conn)] == [1, 2, 3, 4]


def test_revert_refuses_an_index_left_behind(tmp_path, project_root):
    """The index half of the post-condition is load-bearing, not decoration."""
    migrations = tmp_path / "mig"
    shutil.copytree(project_root / "migrations", migrations)
    (migrations / "0005_probe.sql").write_text(
        "CREATE TABLE probe (id INTEGER PRIMARY KEY);\n"
        "CREATE INDEX idx_probe ON bars (symbol);\n",
        encoding="utf-8",
    )
    (migrations / "rollback" / "0005_probe.down.sql").write_text(
        "DROP TABLE probe;\n", encoding="utf-8"
    )

    conn = connect(tmp_path / "index.sqlite3")
    assert apply_migrations(conn, migrations) == [1, 2, 3, 4, 5]

    with pytest.raises(MigrationError, match="leaves objects behind"):
        revert_migration(conn, migrations, 5)

    assert "idx_probe" in index_names(conn)
    assert "probe" in table_names(conn)
    assert [m.version for m in migration_history(conn)] == [1, 2, 3, 4, 5]


def test_apply_accepts_a_backticked_declaration(tmp_path, project_root):
    """SQLite accepts `name`; the parser must normalise it like "name"."""
    migrations = tmp_path / "mig_bt"
    shutil.copytree(project_root / "migrations", migrations)
    (migrations / "0005_probe.sql").write_text(
        "CREATE TABLE `probe_bt` (id TEXT NOT NULL);\n", encoding="utf-8"
    )
    conn = connect(tmp_path / "backtick.sqlite3")

    assert apply_migrations(conn, migrations) == [1, 2, 3, 4, 5]
    assert migration_provenance(conn, 5) == (("table", "probe_bt"),)


def test_backticked_declaration_still_refuses_adoption(tmp_path, project_root):
    migrations = tmp_path / "mig_bt_adopt"
    shutil.copytree(project_root / "migrations", migrations)
    (migrations / "0005_probe.sql").write_text(
        "CREATE TABLE IF NOT EXISTS `probe_bt` (id TEXT NOT NULL);\n", encoding="utf-8"
    )
    conn = connect(tmp_path / "backtick_adopt.sqlite3")
    apply_migrations(conn, migrations_through_0003(tmp_path, project_root))
    conn.execute("CREATE TABLE probe_bt (other TEXT)")
    conn.commit()

    with pytest.raises(MigrationError, match="would adopt"):
        apply_migrations(conn, migrations)

    assert [m.version for m in migration_history(conn)] == [1, 2, 3, 4]


def test_quoted_schema_prefix_creates_the_named_object(tmp_path, project_root):
    migrations = tmp_path / "mig_qs"
    shutil.copytree(project_root / "migrations", migrations)
    (migrations / "0005_probe.sql").write_text(
        'CREATE TABLE "main".probe_qs (id TEXT NOT NULL);\n', encoding="utf-8"
    )
    conn = connect(tmp_path / "quoted_schema.sqlite3")

    assert apply_migrations(conn, migrations) == [1, 2, 3, 4, 5]
    assert migration_provenance(conn, 5) == (("table", "probe_qs"),)


def test_apply_refuses_a_migration_that_creates_nothing(tmp_path, project_root):
    migrations = tmp_path / "mig_noop"
    shutil.copytree(project_root / "migrations", migrations)
    (migrations / "0005_probe.sql").write_text("SELECT 1;\n", encoding="utf-8")
    conn = connect(tmp_path / "noop.sqlite3")
    apply_migrations(conn, migrations_through_0003(tmp_path, project_root))

    with pytest.raises(MigrationError, match="changed nothing"):
        apply_migrations(conn, migrations)

    assert [m.version for m in migration_history(conn)] == [1, 2, 3, 4]


def test_block_comment_cannot_hide_an_adoption(tmp_path, project_root):
    migrations = tmp_path / "mig_block"
    shutil.copytree(project_root / "migrations", migrations)
    (migrations / "0005_probe.sql").write_text(
        "CREATE TABLE /*c*/ IF NOT EXISTS probe_c (id TEXT NOT NULL);\n", encoding="utf-8"
    )
    conn = connect(tmp_path / "block.sqlite3")
    apply_migrations(conn, migrations_through_0003(tmp_path, project_root))
    conn.execute("CREATE TABLE probe_c (other TEXT)")
    conn.commit()

    with pytest.raises(MigrationError, match="would adopt"):
        apply_migrations(conn, migrations)


def test_backticked_declaration_round_trips(tmp_path, project_root):
    migrations = tmp_path / "mig_bt_round"
    shutil.copytree(project_root / "migrations", migrations)
    (migrations / "0005_probe.sql").write_text(
        "CREATE TABLE `probe_bt` (id TEXT NOT NULL);\n", encoding="utf-8"
    )
    (migrations / "rollback" / "0005_probe.down.sql").write_text(
        "DROP TABLE probe_bt;\n", encoding="utf-8"
    )
    conn = connect(tmp_path / "bt_round.sqlite3")
    assert apply_migrations(conn, migrations) == [1, 2, 3, 4, 5]

    assert revert_migration(conn, migrations, 5) == 5
    assert [m.version for m in migration_history(conn)] == [1, 2, 3, 4]
    assert table_names(conn).isdisjoint({"probe_bt"})


def test_revert_refuses_a_cascading_child_table(tmp_path, project_root):
    conn = connect(tmp_path / "cascade.sqlite3")
    apply_migrations(conn, migrations_through_0003(tmp_path, project_root))
    conn.execute(
        "CREATE TABLE operator_child ("
        "child_id TEXT PRIMARY KEY, "
        "run_ref TEXT NOT NULL REFERENCES signal_runs(run_id) ON DELETE CASCADE)"
    )
    conn.execute("INSERT INTO signal_runs "
                 "(run_id, symbol, strategy_id, timeframe, from_utc, to_utc, bars_seen, "
                 "signals, written, identical, status, created_utc) "
                 "VALUES ('r1','XAUUSD.','ema_cross_v1','M5','a','b',1,1,1,1,'OK','c')")
    conn.execute("INSERT INTO operator_child (child_id, run_ref) VALUES ('c1','r1')")
    conn.commit()

    with pytest.raises(MigrationError, match="ON DELETE CASCADE"):
        revert_migration(conn, project_root / "migrations", 3)

    assert conn.execute("SELECT COUNT(*) FROM operator_child").fetchone()[0] == 1
    assert [m.version for m in migration_history(conn)] == [1, 2, 3]


def test_down_script_rejects_a_quoted_non_main_schema(tmp_path, project_root):
    migrations = tmp_path / "mig_quoted_schema"
    shutil.copytree(project_root / "migrations", migrations)
    (migrations / "rollback" / "0003_signals.down.sql").write_text(
        'DROP TABLE "temp"."signals";\nDROP TABLE signal_runs;\n', encoding="utf-8"
    )
    conn = connect(tmp_path / "quoted_schema.sqlite3")
    apply_migrations(conn, migrations_through_0003(tmp_path, project_root))

    with pytest.raises(MigrationError, match="may only touch main"):
        revert_migration(conn, migrations, 3)


def test_single_quoted_identifier_is_refused_by_name(tmp_path, project_root):
    """The refusal must name the statement, not a phantom object `if`."""
    migrations = tmp_path / "mig_sq"
    shutil.copytree(project_root / "migrations", migrations)
    (migrations / "0005_probe.sql").write_text(
        "CREATE TABLE IF NOT EXISTS 'probe_sq' (id TEXT NOT NULL);\n", encoding="utf-8"
    )
    conn = connect(tmp_path / "single_quote.sqlite3")
    apply_migrations(conn, migrations_through_0003(tmp_path, project_root))
    conn.execute("CREATE TABLE probe_sq (operator_col TEXT)")
    conn.commit()

    with pytest.raises(MigrationError, match="does not support") as caught:
        apply_migrations(conn, migrations)

    assert "'if'" not in str(caught.value)
    assert [m.version for m in migration_history(conn)] == [1, 2, 3, 4]


def test_create_view_is_refused(tmp_path, project_root):
    migrations = tmp_path / "mig_view"
    shutil.copytree(project_root / "migrations", migrations)
    (migrations / "0005_probe.sql").write_text(
        "CREATE VIEW probe_v AS SELECT symbol FROM bars;\n", encoding="utf-8"
    )
    conn = connect(tmp_path / "view.sqlite3")
    apply_migrations(conn, migrations_through_0003(tmp_path, project_root))

    with pytest.raises(MigrationError, match="does not support"):
        apply_migrations(conn, migrations)

    assert [m.version for m in migration_history(conn)] == [1, 2, 3, 4]


def test_create_trigger_is_refused(tmp_path, project_root):
    migrations = tmp_path / "mig_trigger"
    shutil.copytree(project_root / "migrations", migrations)
    (migrations / "0005_probe.sql").write_text(
        "CREATE TRIGGER probe_tr AFTER INSERT ON bars BEGIN SELECT 1; END;\n",
        encoding="utf-8",
    )
    conn = connect(tmp_path / "trigger.sqlite3")
    apply_migrations(conn, migrations_through_0003(tmp_path, project_root))

    with pytest.raises(MigrationError, match="does not support"):
        apply_migrations(conn, migrations)

    assert [m.version for m in migration_history(conn)] == [1, 2, 3, 4]


def test_revert_refuses_a_set_default_child_table(tmp_path, project_root):
    conn = connect(tmp_path / "set_default.sqlite3")
    apply_migrations(conn, migrations_through_0003(tmp_path, project_root))
    conn.execute(
        "CREATE TABLE operator_child ("
        "child_id TEXT PRIMARY KEY, "
        "run_ref TEXT NOT NULL DEFAULT 'none' "
        "REFERENCES signal_runs(run_id) ON DELETE SET DEFAULT)"
    )
    conn.execute("INSERT INTO signal_runs "
                 "(run_id, symbol, strategy_id, timeframe, from_utc, to_utc, bars_seen, "
                 "signals, written, identical, status, created_utc) "
                 "VALUES ('r1','XAUUSD.','ema_cross_v1','M5','a','b',1,1,1,1,'OK','c')")
    conn.execute("INSERT INTO operator_child (child_id, run_ref) VALUES ('c1','r1')")
    conn.commit()

    with pytest.raises(MigrationError, match="SET DEFAULT"):
        revert_migration(conn, project_root / "migrations", 3)

    assert conn.execute("SELECT run_ref FROM operator_child").fetchone()[0] == "r1"
    assert [m.version for m in migration_history(conn)] == [1, 2, 3]


def test_revert_never_touches_an_attached_schema(tmp_path, project_root):
    side = tmp_path / "attached.db"
    other = sqlite3.connect(str(side))
    other.execute("CREATE TABLE signals (keep TEXT)")
    other.execute("INSERT INTO signals VALUES ('keep')")
    other.commit()
    other.close()

    conn = connect(tmp_path / "attach.sqlite3")
    apply_migrations(conn, migrations_through_0003(tmp_path, project_root))
    conn.execute("ATTACH DATABASE '%s' AS side" % str(side).replace("\\", "/"))

    script = emit_reverse_sql(conn, project_root / "migrations", 3)

    assert "side" not in script, "the emitted script must never name another schema"
    conn.executescript(script)

    assert conn.execute("SELECT COUNT(*) FROM side.signals").fetchone()[0] == 1
    assert "signals" not in table_names(conn)


def test_revert_refuses_a_same_shape_replacement(tmp_path, project_root):
    """F1: drop the owned table, rebuild it with the same nine columns, keep a row."""
    conn = connect(tmp_path / "f1.sqlite3")
    apply_migrations(conn, migrations_through_0003(tmp_path, project_root))
    conn.execute("DROP TABLE main.signals")
    conn.execute(
        "CREATE TABLE signals (symbol TEXT, timeframe TEXT, bar_time_utc TEXT, "
        "strategy_id TEXT, direction TEXT, strength TEXT, reason_code TEXT, run_id TEXT, "
        "created_utc TEXT)"
    )
    conn.execute("INSERT INTO signals VALUES ('XAUUSD.','M5','t','s','LONG','1','r','run','c')")
    conn.commit()

    with pytest.raises(MigrationError, match="Refusing to drop a replacement object"):
        revert_migration(conn, project_root / "migrations", 3)

    assert conn.execute("SELECT COUNT(*) FROM main.signals").fetchone()[0] == 1
    assert [m.version for m in migration_history(conn)] == [1, 2, 3]


def test_revert_refuses_a_byte_identical_replacement(tmp_path, project_root):
    """Same DDL, same page, same rowid: only schema_version can distinguish it."""
    conn = connect(tmp_path / "f1b.sqlite3")
    apply_migrations(conn, migrations_through_0003(tmp_path, project_root))
    ddl = (project_root / "migrations" / "0003_signals.sql").read_text(encoding="utf-8")
    conn.execute("DROP TABLE main.signals")
    conn.execute("DROP TABLE main.signal_runs")
    conn.executescript(ddl)
    conn.execute("INSERT INTO signals VALUES ('XAUUSD.','M5','t','s','LONG','1','r','run','c')")
    conn.commit()

    with pytest.raises(MigrationError, match="Refusing to drop a replacement object"):
        revert_migration(conn, project_root / "migrations", 3)

    assert conn.execute("SELECT COUNT(*) FROM main.signals").fetchone()[0] == 1
    assert [m.version for m in migration_history(conn)] == [1, 2, 3]


def test_reapply_records_a_fresh_identity(tmp_path, project_root):
    """apply -> revert -> reapply -> revert must keep working."""
    conn = connect(tmp_path / "reapply.sqlite3")
    assert apply_migrations(conn, migrations_through_0003(tmp_path, project_root)) == [1, 2, 3]

    assert revert_migration(conn, project_root / "migrations", 3) == 3
    assert apply_migrations(conn, migrations_through_0003(tmp_path, project_root)) == [3]
    assert revert_migration(conn, project_root / "migrations", 3) == 3

    assert [m.version for m in migration_history(conn)] == [1, 2]


def test_the_library_never_executes_destructive_ddl(tmp_path, project_root):
    """revert_migration is gone: calling it must refuse and change nothing."""
    import guardian.storage.db as db_module

    conn = prepared_db(tmp_path, project_root, "noexec.sqlite3")
    before = pre_0003_snapshot(conn)

    with pytest.raises(MigrationError, match="automated reversal has been removed"):
        db_module.revert_migration(conn, project_root / "migrations", 3)

    assert pre_0003_snapshot(conn) == before
    assert [m.version for m in migration_history(conn)] == [1, 2, 3]


def test_emitted_script_is_self_contained_and_inert(tmp_path, project_root):
    conn = prepared_db(tmp_path, project_root, "emit.sqlite3")
    before = pre_0003_snapshot(conn)

    script = emit_reverse_sql(conn, project_root / "migrations", 3)

    assert 'DROP TABLE main."signals";' in script
    assert 'DROP TABLE main."signal_runs";' in script
    # indexes disappear with their table, so the script need not name them
    assert 'idx_signals_run' not in script
    assert "DELETE FROM main.schema_migrations WHERE version = 3;" in script
    assert "DELETE FROM main.schema_objects WHERE version = 3;" in script
    assert "DELETE FROM main.schema_object_identity WHERE version = 3;" in script
    assert script.lstrip().startswith("--")
    assert script.rstrip().endswith("COMMIT;")

    # emitting must not touch the database
    assert pre_0003_snapshot(conn) == before
    assert [m.version for m in migration_history(conn)] == [1, 2, 3]


def test_emitted_script_targets_main_despite_a_temp_homonym(tmp_path, project_root):
    """W3: an unqualified DELETE would hit a TEMP table and leave the ledger row behind."""
    conn = prepared_db(tmp_path, project_root, "temp-homonym.sqlite3")
    script = emit_reverse_sql(conn, project_root / "migrations", 3)

    # A session-local table with the ledger's name, created after emission.
    conn.execute("CREATE TEMP TABLE schema_migrations (version INTEGER)")
    conn.execute("INSERT INTO temp.schema_migrations (version) VALUES (3)")
    conn.commit()

    conn.executescript(script)

    # the homonym survives; the real ledger row for 0003 is gone
    assert conn.execute("SELECT COUNT(*) FROM temp.schema_migrations").fetchone()[0] == 1
    versions = [r[0] for r in conn.execute("SELECT version FROM main.schema_migrations ORDER BY version")]
    assert versions == [1, 2]
