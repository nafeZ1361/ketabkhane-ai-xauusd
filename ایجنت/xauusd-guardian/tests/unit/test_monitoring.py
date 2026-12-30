"""Phase 7 monitoring: deterministic, read-only and fail-closed telemetry."""
from __future__ import annotations

import hashlib
import hashlib
import json
import os
import sqlite3
import subprocess
import sys
import subprocess
import sys
from dataclasses import replace
from types import SimpleNamespace
from pathlib import Path
from datetime import datetime, timedelta, timezone

import pytest

from guardian.application.signal_service import SignalService
from guardian.audit.trail import TamperEvidentAuditTrail
from guardian.adapters import process_probe
from guardian.contracts.market import FeedRun, MarketBar, Timeframe
import guardian.monitoring as monitoring
from guardian.monitoring import _open_readonly, run_monitoring
from guardian.storage.db import apply_migrations, connect
from guardian.storage.market_store import MarketStore

SYMBOL = "XAUUSD."
START = datetime(2026, 11, 25, 8, 0, tzinfo=timezone.utc)
NOW = datetime(2026, 11, 25, 13, 0, tzinfo=timezone.utc)


def _bars(count=60):
    values = [4000.0 + i * 0.1 for i in range(count)]
    return [
        MarketBar(
            symbol=SYMBOL, timeframe=Timeframe.M5,
            time_utc=START + timedelta(minutes=5 * i),
            open=values[i], high=values[i] + 1, low=values[i] - 1,
            close=values[i], tick_volume=10, spread_points=12,
        )
        for i in range(count)
    ]


@pytest.fixture()
def monitor_inputs(tmp_path, project_root):
    db_path = tmp_path / "guardian.sqlite3"
    conn = connect(db_path)
    apply_migrations(conn, project_root / "migrations")
    store = MarketStore(conn, quota_bytes=2_000_000_000)
    store.record_run_start(FeedRun(
        run_id="feed-monitor-1", symbol=SYMBOL, kind="bars", timeframe=Timeframe.M5,
        started_utc=NOW - timedelta(minutes=10),
    ))
    store.upsert_bars("feed-monitor-1", _bars())
    conn.execute(
        "UPDATE feed_runs SET status='OK',started_utc=?,finished_utc=?,gaps=0 WHERE run_id=?",
        ((NOW - timedelta(minutes=10)).isoformat(), (NOW - timedelta(minutes=2)).isoformat(),
         "feed-monitor-1"),
    )
    conn.commit()
    SignalService(conn).run(now=NOW)
    conn.execute(
        "UPDATE signal_runs SET created_utc=?",
        ((NOW - timedelta(minutes=1)).isoformat(),),
    )
    conn.execute(
        "INSERT INTO time_sync(created_utc,status,offset_ms,mad_ms,samples) VALUES(?,?,?,?,?)",
        ((NOW - timedelta(minutes=1)).isoformat(), "HIGH", -40.0, 1.0, 12),
    )
    conn.execute(
        "INSERT INTO audit_events(created_utc,run_id,event_type,severity,message,payload) VALUES(?,?,?,?,?,?)",
        ((NOW - timedelta(minutes=1)).isoformat(), "monitor", "MONITOR_HEALTHY", "INFO", "ok", "{}"),
    )
    conn.commit()
    conn.close()

    worker = tmp_path / "worker-state.json"
    worker.write_text(json.dumps({
        "schema_version": 1, "pid": os.getpid(), "state": "RUNNING",
        "heartbeat_utc": (NOW - timedelta(seconds=30)).isoformat(),
        "restricted": True, "integrity_rid": 8192, "ipc_authenticated": True,
    }), encoding="utf-8")
    audit = tmp_path / "audit.jsonl"
    TamperEvidentAuditTrail(audit).append("MONITOR_HEALTHY", {"status": "ok"})
    return {
        "db_path": db_path,
        "settings_path": project_root / "configs" / "config.toml",
        "worker_state_path": worker,
        "audit_path": audit,
        "heartbeat_timeout_s": 300,
        "observed_at_utc": NOW + timedelta(minutes=1),
    }


def _run(inputs):
    return run_monitoring(**inputs)


def test_complete_telemetry_is_healthy_and_typed(monitor_inputs):
    report = _run(monitor_inputs)
    assert report.overall_state == "HEALTHY"
    assert {m.name for m in report.metrics} == {
        "data_quality", "signal_health", "risk_contract", "process_liveness",
        "clock_sync", "safety_boundary", "storage_health",
    }
    assert all(m.source and m.value_type and m.unit and m.validity_rule for m in report.metrics)
    assert report.alerts == ()


def test_replay_is_deterministic_and_uses_one_clock(monitor_inputs, monkeypatch):
    # Disk free space is an input observation; freeze it to compare exact replay.
    monkeypatch.setattr(
        monitoring.shutil, "disk_usage",
        lambda path: SimpleNamespace(total=10_000_000, used=2_000_000, free=8_000_000),
    )
    first = _run(monitor_inputs).to_dict()
    second = _run(monitor_inputs).to_dict()
    assert first == second
    observed = first["observed_at_utc"]
    assert all(alert["observed_at_utc"] == observed for alert in first["alerts"])


def test_database_connection_is_read_only(monitor_inputs):
    conn = _open_readonly(monitor_inputs["db_path"])
    try:
        with pytest.raises(sqlite3.OperationalError):
            conn.execute("DELETE FROM bars")
    finally:
        conn.close()


def test_missing_worker_state_blocks_with_deterministic_alert(monitor_inputs):
    monitor_inputs["worker_state_path"].unlink()
    first = _run(monitor_inputs)
    second = _run(monitor_inputs)
    assert first.overall_state == "BLOCKED"
    a = next(x for x in first.alerts if x.metric == "process_liveness")
    b = next(x for x in second.alerts if x.metric == "process_liveness")
    assert a.alert_id == b.alert_id
    assert a.reason_code == "worker_state_missing_stale_or_invalid"


def test_stale_worker_heartbeat_blocks(monitor_inputs):
    state = json.loads(monitor_inputs["worker_state_path"].read_text())
    state["heartbeat_utc"] = (NOW - timedelta(hours=1)).isoformat()
    monitor_inputs["worker_state_path"].write_text(json.dumps(state))
    report = _run(monitor_inputs)
    metric = next(x for x in report.metrics if x.name == "process_liveness")
    assert metric.state == "BLOCKED"


def test_unknown_worker_state_key_blocks(monitor_inputs):
    state = json.loads(monitor_inputs["worker_state_path"].read_text())
    state["balance"] = 12345
    monitor_inputs["worker_state_path"].write_text(json.dumps(state))
    report = _run(monitor_inputs)
    metric = next(x for x in report.metrics if x.name == "process_liveness")
    assert metric.state == "BLOCKED"
    assert "balance" not in json.dumps(report.to_dict()).lower()


def test_tampered_audit_trail_blocks(monitor_inputs):
    path = monitor_inputs["audit_path"]
    raw = path.read_text().replace('"MONITOR_HEALTHY"', '"TAMPERED"')
    path.write_text(raw)
    report = _run(monitor_inputs)
    metric = next(x for x in report.metrics if x.name == "safety_boundary")
    assert metric.state == "BLOCKED"


def test_critical_audit_event_blocks_without_exposing_message(monitor_inputs, project_root):
    conn = connect(monitor_inputs["db_path"])
    conn.execute(
        "INSERT INTO audit_events(created_utc,run_id,event_type,severity,message,payload) VALUES(?,?,?,?,?,?)",
        (NOW.isoformat(), "monitor", "ORDER_EXECUTION_ATTEMPT token=must-not-leak", "CRITICAL",
         "password=do-not-leak", '{"token":"do-not-leak"}'),
    )
    conn.commit()
    conn.close()
    report = _run(monitor_inputs)
    metric = next(x for x in report.metrics if x.name == "safety_boundary")
    rendered = json.dumps(report.to_dict()).lower()
    assert metric.state == "BLOCKED"
    assert "do-not-leak" not in rendered
    assert "password" not in rendered


def test_low_clock_confidence_is_degraded(monitor_inputs):
    conn = connect(monitor_inputs["db_path"])
    conn.execute("UPDATE time_sync SET status='LOW'")
    conn.commit()
    conn.close()
    report = _run(monitor_inputs)
    metric = next(x for x in report.metrics if x.name == "clock_sync")
    assert metric.state == "DEGRADED"
    assert report.overall_state == "DEGRADED"



def test_newer_quarantined_feed_is_excluded(monitor_inputs):
    conn = connect(monitor_inputs["db_path"])
    conn.execute(
        "INSERT INTO feed_runs(run_id,symbol,kind,timeframe,started_utc,finished_utc,status,gaps) "
        "VALUES(?,?,?,?,?,?,?,?)",
        (
            "quarantined-newer", SYMBOL, "bars", "M5",
            (NOW - timedelta(minutes=1)).isoformat(), NOW.isoformat(),
            "QUARANTINED", 0,
        ),
    )
    conn.commit()
    conn.close()

    report = _run(monitor_inputs)
    metric = next(x for x in report.metrics if x.name == "data_quality")
    assert metric.state == "HEALTHY"
    assert metric.reason_code == "ok"



def test_future_market_bar_blocks(monitor_inputs):
    conn = connect(monitor_inputs["db_path"])
    future = MarketBar(
        symbol=SYMBOL, timeframe=Timeframe.M5, time_utc=NOW + timedelta(minutes=10),
        open=4000, high=4001, low=3999, close=4000,
    )
    store = MarketStore(conn, quota_bytes=2_000_000_000)
    store.upsert_bars("feed-monitor-1", [future])
    conn.commit()
    conn.close()
    report = _run(monitor_inputs)
    metric = next(x for x in report.metrics if x.name == "data_quality")
    assert metric.state == "BLOCKED"
    assert metric.reason_code == "future_bar_timestamp"


def test_invalid_heartbeat_timeout_is_rejected(monitor_inputs):
    monitor_inputs["heartbeat_timeout_s"] = 0
    with pytest.raises(Exception, match="heartbeat_timeout_must_be_positive"):
        _run(monitor_inputs)


def test_report_excludes_prohibited_financial_fields(monitor_inputs):
    rendered = json.dumps(_run(monitor_inputs).to_dict()).lower()
    for field in ('"balance"', '"equity"', '"margin"', '"profit"', '"account_id"', '"token"'):
        assert field not in rendered


def test_windows_pid_probe_never_sends_console_signal(monkeypatch):
    if os.name != "nt":
        pytest.skip("Windows-specific process probe")
    def forbidden_signal(*args, **kwargs):
        raise AssertionError("os.kill must not be used on Windows")
    monkeypatch.setattr(os, "kill", forbidden_signal)
    assert process_probe.process_is_alive(os.getpid()) is True


def test_dead_worker_process_blocks(monitor_inputs, monkeypatch):
    monkeypatch.setattr(process_probe, "process_is_alive", lambda pid: False)
    report = _run(monitor_inputs)
    metric = next(x for x in report.metrics if x.name == "process_liveness")
    assert metric.state == "BLOCKED"


def test_malformed_worker_json_blocks(monitor_inputs):
    monitor_inputs["worker_state_path"].write_text("{not-json", encoding="utf-8")
    report = _run(monitor_inputs)
    metric = next(x for x in report.metrics if x.name == "process_liveness")
    assert metric.state == "BLOCKED"


def test_storage_over_quota_blocks(monitor_inputs, tmp_path):
    config = tmp_path / "tiny-quota.toml"
    raw = monitor_inputs["settings_path"].read_text(encoding="utf-8")
    config.write_text(raw.replace("tick_quota_gb = 2.0", "tick_quota_gb = 0.000000001"), encoding="utf-8")
    monitor_inputs["settings_path"] = config
    report = _run(monitor_inputs)
    metric = next(x for x in report.metrics if x.name == "storage_health")
    assert metric.state == "BLOCKED"


def test_future_clock_sync_blocks(monitor_inputs):
    conn = connect(monitor_inputs["db_path"])
    conn.execute("UPDATE time_sync SET created_utc=?", ((NOW + timedelta(days=1)).isoformat(),))
    conn.commit()
    conn.close()
    report = _run(monitor_inputs)
    metric = next(x for x in report.metrics if x.name == "clock_sync")
    assert metric.state == "BLOCKED"


def test_sensitive_audit_payload_never_enters_report(monitor_inputs):
    conn = connect(monitor_inputs["db_path"])
    conn.execute(
        "INSERT INTO audit_events(created_utc,run_id,event_type,severity,message,payload) VALUES(?,?,?,?,?,?)",
        (NOW.isoformat(), "monitor", "SAFE_EVENT", "INFO",
         "token=hidden-secret", '{"account_id":"998877665544","password":"hidden-secret"}'),
    )
    conn.commit()
    conn.close()
    report = _run(monitor_inputs)
    rendered = json.dumps(report.to_dict()).lower()
    assert "hidden-secret" not in rendered
    assert "998877665544" not in rendered



def test_report_integrity_rejects_changed_state_or_alert(monitor_inputs):
    report = _run(monitor_inputs)
    assert report.verify_integrity() is True
    assert replace(report, overall_state="BLOCKED").verify_integrity() is False
    assert replace(report, report_sha256="0" * 64).verify_integrity() is False


def test_report_integrity_rejects_missing_metric(monitor_inputs):
    report = _run(monitor_inputs)
    mutated = replace(report, metrics=report.metrics[:-1])
    assert mutated.verify_integrity() is False


def test_malformed_feed_gap_counter_blocks_without_crashing(monitor_inputs):
    conn = connect(monitor_inputs["db_path"])
    conn.execute("UPDATE feed_runs SET gaps='not-an-integer' WHERE run_id='feed-monitor-1'")
    conn.commit()
    conn.close()
    report = _run(monitor_inputs)
    metric = next(x for x in report.metrics if x.name == "data_quality")
    assert metric.state == "BLOCKED"
    assert metric.reason_code == "feed_telemetry_invalid"


def test_malformed_signal_bar_count_blocks_without_crashing(monitor_inputs):
    conn = connect(monitor_inputs["db_path"])
    conn.execute("UPDATE signal_runs SET bars_seen='not-an-integer'")
    conn.commit()
    conn.close()
    report = _run(monitor_inputs)
    metric = next(x for x in report.metrics if x.name == "signal_health")
    assert metric.state == "BLOCKED"
    assert metric.reason_code == "signal_telemetry_invalid"


def test_future_bar_from_any_non_quarantined_feed_blocks(monitor_inputs):
    conn = connect(monitor_inputs["db_path"])
    conn.execute(
        "INSERT INTO feed_runs(run_id,symbol,kind,timeframe,started_utc,finished_utc,status,gaps) "
        "VALUES(?,?,?,?,?,?,?,?)",
        ("old-feed", SYMBOL, "bars", "M5",
         (NOW - timedelta(days=2)).isoformat(), (NOW - timedelta(days=2, minutes=-5)).isoformat(),
         "OK", 0),
    )
    store = MarketStore(conn, quota_bytes=2_000_000_000)
    store.upsert_bars("old-feed", [MarketBar(
        symbol=SYMBOL, timeframe=Timeframe.M5, time_utc=NOW + timedelta(days=1),
        open=4000, high=4001, low=3999, close=4000,
    )])
    conn.commit()
    conn.close()
    report = _run(monitor_inputs)
    metric = next(x for x in report.metrics if x.name == "data_quality")
    assert metric.state == "BLOCKED"
    assert metric.reason_code == "future_bar_timestamp"


def test_unknown_os_pid_probe_state_blocks(monitor_inputs, monkeypatch):
    monkeypatch.setattr(process_probe, "process_is_alive", lambda pid: None)
    report = _run(monitor_inputs)
    metric = next(x for x in report.metrics if x.name == "process_liveness")
    assert metric.state == "BLOCKED"


def test_zero_free_space_blocks_storage(monitor_inputs, monkeypatch):
    usage = monitoring.shutil.disk_usage(monitor_inputs["db_path"].parent)
    monkeypatch.setattr(
        monitoring.shutil, "disk_usage",
        lambda path: type(usage)(usage.total, usage.used, 0),
    )
    report = _run(monitor_inputs)
    metric = next(x for x in report.metrics if x.name == "storage_health")
    assert metric.state == "BLOCKED"


def test_report_integrity_detects_snapshot_tampering(monitor_inputs):
    report = _run(monitor_inputs)
    assert report.verify_integrity() is True
    tampered = replace(report, input_snapshot={"forged": True})
    assert tampered.verify_integrity() is False
    tampered_hash = replace(report, report_sha256="0" * 64)
    assert tampered_hash.verify_integrity() is False


def test_negative_clock_mad_blocks(monitor_inputs):
    conn = connect(monitor_inputs["db_path"])
    conn.execute("UPDATE time_sync SET mad_ms=-0.5")
    conn.commit()
    conn.close()
    report = _run(monitor_inputs)
    metric = next(x for x in report.metrics if x.name == "clock_sync")
    assert metric.state == "BLOCKED"
    assert metric.reason_code == "time_sync_invalid"


def test_storage_probe_os_failure_blocks(monitor_inputs, monkeypatch):
    def fail_disk_usage(*args, **kwargs):
        raise OSError("disk probe unavailable")
    monkeypatch.setattr(monitoring.shutil, "disk_usage", fail_disk_usage)
    report = _run(monitor_inputs)
    metric = next(x for x in report.metrics if x.name == "storage_health")
    assert metric.state == "BLOCKED"
    assert metric.reason_code == "storage_probe_failed"


def test_audit_snapshot_is_replayable_and_redacted(monitor_inputs):
    conn = connect(monitor_inputs["db_path"])
    conn.execute(
        "INSERT INTO audit_events(created_utc,run_id,event_type,severity,message,payload) VALUES(?,?,?,?,?,?)",
        (NOW.isoformat(), "monitor", "ORDER_EXECUTION_ATTEMPT", "CRITICAL",
         "password=must-not-leak", '{"token":"must-not-leak"}'),
    )
    conn.commit()
    conn.close()
    report = _run(monitor_inputs)
    snapshot = report.input_snapshot["sources"]["safety_boundary"]
    assert snapshot["chain_verified"] is True
    assert snapshot["blocking_events"] == 1
    assert any(event["blocking"] for event in snapshot["events"])
    rendered = json.dumps(report.to_dict()).lower()
    assert "must-not-leak" not in rendered
    assert '"payload"' not in rendered



def test_monitor_cli_writes_verified_json_markdown_and_sidecars(monitor_inputs, project_root, tmp_path):
    output = tmp_path / "reports" / "monitor.json"
    command = [
        sys.executable,
        str(project_root / "scripts" / "monitor.py"),
        "--db", str(monitor_inputs["db_path"]),
        "--config", str(monitor_inputs["settings_path"]),
        "--worker-state", str(monitor_inputs["worker_state_path"]),
        "--audit", str(monitor_inputs["audit_path"]),
        "--heartbeat-timeout-seconds", str(monitor_inputs["heartbeat_timeout_s"]),
        "--now-utc", monitor_inputs["observed_at_utc"].isoformat(),
        "--output", str(output),
    ]
    env = dict(os.environ)
    env["PYTHONPATH"] = str(project_root / "src")
    first = subprocess.run(command, cwd=project_root, env=env, capture_output=True, text=True, check=False)
    assert first.returncode == 0, first.stderr
    markdown = output.with_suffix(".md")
    json_hash_file = Path(str(output) + ".sha256")
    markdown_hash_file = Path(str(markdown) + ".sha256")
    json_bytes = output.read_bytes()
    markdown_bytes = markdown.read_bytes()
    assert json_hash_file.read_text(encoding="ascii").split()[0] == hashlib.sha256(json_bytes).hexdigest()
    assert markdown_hash_file.read_text(encoding="ascii").split()[0] == hashlib.sha256(markdown_bytes).hexdigest()
    assert json.loads(json_bytes)["overall_state"] == "HEALTHY"
    second = subprocess.run(command, cwd=project_root, env=env, capture_output=True, text=True, check=False)
    assert second.returncode == 2
    assert output.read_bytes() == json_bytes


def test_invalid_configuration_returns_complete_fail_closed_report(monitor_inputs, tmp_path):
    config = tmp_path / "invalid-config.toml"
    config.write_text("[risk\\ninvalid = true", encoding="utf-8")
    monitor_inputs["settings_path"] = config
    report = _run(monitor_inputs)
    states = {metric.name: metric.state for metric in report.metrics}
    assert set(states) == {
        "data_quality", "signal_health", "risk_contract", "process_liveness",
        "clock_sync", "safety_boundary", "storage_health",
    }
    assert states["data_quality"] == "BLOCKED"
    assert states["risk_contract"] == "BLOCKED"
    assert states["storage_health"] == "BLOCKED"
    assert report.overall_state == "BLOCKED"


def test_malformed_feed_gap_count_blocks_without_crashing(monitor_inputs):
    conn = connect(monitor_inputs["db_path"])
    conn.execute("UPDATE feed_runs SET gaps='not-an-integer'")
    conn.commit()
    conn.close()
    report = _run(monitor_inputs)
    metric = next(x for x in report.metrics if x.name == "data_quality")
    assert metric.state == "BLOCKED"
    assert metric.value["gaps"] is None


def test_malformed_signal_bar_count_blocks_without_crashing(monitor_inputs):
    conn = connect(monitor_inputs["db_path"])
    conn.execute("UPDATE signal_runs SET bars_seen='not-an-integer'")
    conn.commit()
    conn.close()
    report = _run(monitor_inputs)
    metric = next(x for x in report.metrics if x.name == "signal_health")
    assert metric.state == "BLOCKED"
    assert metric.value["bars_seen"] is None


def test_latest_successful_feed_can_reuse_existing_stored_bars(monitor_inputs):
    conn = connect(monitor_inputs["db_path"])
    conn.execute(
        "INSERT INTO feed_runs(run_id,symbol,kind,timeframe,started_utc,finished_utc,status,inserted,revised,gaps) "
        "VALUES(?,?,?,?,?,?,?,?,?,?)",
        ("feed-monitor-2", SYMBOL, "bars", "M5",
         (NOW - timedelta(minutes=4)).isoformat(),
         (NOW - timedelta(minutes=3)).isoformat(), "OK", 0, 0, 0),
    )
    conn.commit()
    conn.close()
    report = _run(monitor_inputs)
    metric = next(x for x in report.metrics if x.name == "data_quality")
    assert metric.state == "HEALTHY"
    assert metric.value["bars"] == 60


def test_negative_feed_gap_count_blocks(monitor_inputs):
    conn = connect(monitor_inputs["db_path"])
    conn.execute("UPDATE feed_runs SET gaps=-1")
    conn.commit()
    conn.close()
    report = _run(monitor_inputs)
    metric = next(x for x in report.metrics if x.name == "data_quality")
    assert metric.state == "BLOCKED"
    assert metric.value["gaps"] is None


def test_monitor_cli_writes_hashed_json_and_markdown_reports(monitor_inputs, project_root, tmp_path):
    output = tmp_path / "reports" / "monitor.json"
    command = [
        sys.executable,
        str(project_root / "scripts" / "monitor.py"),
        "--db", str(monitor_inputs["db_path"]),
        "--config", str(monitor_inputs["settings_path"]),
        "--worker-state", str(monitor_inputs["worker_state_path"]),
        "--audit", str(monitor_inputs["audit_path"]),
        "--heartbeat-timeout-seconds", str(monitor_inputs["heartbeat_timeout_s"]),
        "--now-utc", monitor_inputs["observed_at_utc"].isoformat(),
        "--output", str(output),
    ]
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    assert result.returncode == 0, result.stderr
    markdown = output.with_suffix(".md")
    json_sidecar = output.with_suffix(".json.sha256")
    markdown_sidecar = output.with_suffix(".md.sha256")
    assert output.is_file() and markdown.is_file()
    assert json_sidecar.is_file() and markdown_sidecar.is_file()
    json_hash = hashlib.sha256(output.read_bytes()).hexdigest()
    markdown_hash = hashlib.sha256(markdown.read_bytes()).hexdigest()
    assert json_sidecar.read_text(encoding="ascii").strip() == f"{json_hash}  {output.name}"
    assert markdown_sidecar.read_text(encoding="ascii").strip() == f"{markdown_hash}  {markdown.name}"
    assert json.loads(output.read_text(encoding="utf-8"))["overall_state"] == "HEALTHY"


def test_monitor_cli_never_overwrites_existing_report(monitor_inputs, project_root, tmp_path):
    output = tmp_path / "existing.json"
    output.write_text('{"owner":"preserve"}', encoding="utf-8")
    command = [
        sys.executable,
        str(project_root / "scripts" / "monitor.py"),
        "--db", str(monitor_inputs["db_path"]),
        "--config", str(monitor_inputs["settings_path"]),
        "--worker-state", str(monitor_inputs["worker_state_path"]),
        "--audit", str(monitor_inputs["audit_path"]),
        "--heartbeat-timeout-seconds", str(monitor_inputs["heartbeat_timeout_s"]),
        "--now-utc", monitor_inputs["observed_at_utc"].isoformat(),
        "--output", str(output),
    ]
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    assert result.returncode == 2
    assert output.read_text(encoding="utf-8") == '{"owner":"preserve"}'
