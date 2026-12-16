"""S3 replay harness (scripts/replay_signals.py): trusted-feed filtering + determinism.

The harness must read bars only from fully validated feed runs and produce an
identical digest for the same input. Uses a temporary database; the shipped
data/guardian.sqlite3 is never touched.
"""
from __future__ import annotations

import importlib.util
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from guardian.contracts.market import FeedRun, MarketBar, Timeframe
from guardian.storage.db import apply_migrations, connect
from guardian.storage.market_store import MarketStore

SYMBOL = "XAUUSD."
TF = Timeframe.M5
START = datetime(2026, 11, 5, 8, 0, tzinfo=timezone.utc)


@pytest.fixture()
def replay(project_root: Path):
    path = project_root / "scripts" / "replay_signals.py"
    spec = importlib.util.spec_from_file_location("replay_signals_under_test", path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _bars(start: datetime, offset: float, count: int) -> list[MarketBar]:
    return [
        MarketBar(
            symbol=SYMBOL,
            timeframe=TF,
            time_utc=start + timedelta(minutes=5 * i),
            open=offset + i,
            high=offset + i + 1,
            low=offset + i - 1,
            close=offset + i,
            tick_volume=1,
        )
        for i in range(count)
    ]


@pytest.fixture()
def db_path(tmp_path: Path, project_root: Path) -> Path:
    path = tmp_path / "replay.sqlite3"
    conn = connect(path)
    apply_migrations(conn, project_root / "migrations")
    store = MarketStore(conn, quota_bytes=50_000_000)
    store.record_run_start(
        FeedRun(run_id="run-ok", symbol=SYMBOL, kind="bars", timeframe=TF, started_utc=START)
    )
    store.upsert_bars("run-ok", _bars(START, 1000.0, 60))
    store.finish_run("run-ok", status="OK")
    # Different timestamps on purpose: revising the same bars would reassign
    # bars.run_id to run-bad and hide run-ok's data after quarantine.
    store.record_run_start(
        FeedRun(
            run_id="run-bad",
            symbol=SYMBOL,
            kind="bars",
            timeframe=TF,
            started_utc=START + timedelta(days=1),
        )
    )
    store.upsert_bars("run-bad", _bars(START + timedelta(days=1), 9000.0, 60))
    store.quarantine_run("run-bad", "test fixture: must be invisible to replay")
    conn.close()
    return path


def test_load_excludes_quarantined_runs(replay, db_path: Path):
    bars = replay.load(db_path, SYMBOL)
    assert len(bars) == 60, "only the trusted run may be read"
    assert all(bar.open < 2000.0 for bar in bars), "quarantined bars leaked into replay"


@pytest.mark.parametrize("status", ["RUNNING", "DEGRADED", "BLOCKED", "FAILED"])
def test_load_excludes_every_non_ok_run(replay, db_path: Path, status: str, tmp_path: Path):
    # Re-open the fixture database and add a distinct, non-overlapping run.
    conn = connect(db_path)
    store = MarketStore(conn, quota_bytes=50_000_000)
    run_id = f"run-{status.lower()}"
    start = START + timedelta(days=2 + ["RUNNING", "DEGRADED", "BLOCKED", "FAILED"].index(status))
    store.record_run_start(
        FeedRun(run_id=run_id, symbol=SYMBOL, kind="bars", timeframe=TF, started_utc=start)
    )
    store.upsert_bars(run_id, _bars(start, 9000.0, 60))
    if status != "RUNNING":
        store.finish_run(run_id, status=status)
    conn.close()

    bars = replay.load(db_path, SYMBOL)
    assert len(bars) == 60, f"{status} bars leaked into replay"
    assert all(bar.open < 2000.0 for bar in bars), f"{status} bars leaked into replay"


def test_digest_is_deterministic_for_same_input(replay, db_path: Path):
    bars = replay.load(db_path, SYMBOL)
    moment = datetime(2026, 11, 5, 14, 0, tzinfo=timezone.utc)
    first, n1 = replay.digest(bars, moment)
    second, n2 = replay.digest(bars, moment)
    assert (first, n1) == (second, n2)


def test_replay_cli_reports_equal_digests(replay, db_path: Path):
    result = subprocess.run(
        [
            sys.executable,
            str(Path(replay.__file__)),
            "--db",
            str(db_path),
            "--symbol",
            SYMBOL,
        ],
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert result.returncode == 0, result.stderr
    assert "replay_equal=True" in result.stdout
    assert "bars=60" in result.stdout
