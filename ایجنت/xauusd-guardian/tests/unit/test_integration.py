"""Phase 8 integration: deterministic composition, fail-closed and idempotent evidence."""
from __future__ import annotations

import ast
import hashlib
import inspect
import json
import os
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path

import pytest

from guardian.application.signal_service import SignalService
from guardian.audit.trail import TamperEvidentAuditTrail
from guardian.contracts.firewall import FirewallRequest
from guardian.contracts.market import FeedRun, MarketBar, Timeframe
from guardian.contracts.schemas import SCHEMA_VERSION
from guardian.domain.backtest import BacktestSpec
from guardian.firewall.kill_switch import KillSwitchStore
from guardian.firewall.policy import PolicyContext
from guardian.monitoring import SCHEMA_VERSION as MONITORING_SCHEMA_VERSION, run_monitoring
from guardian.storage.db import apply_migrations, connect
from guardian.storage.market_store import MarketStore
from guardian.domain.backtest import BacktestError
from guardian.firewall.kill_switch import KillSwitchState
from guardian.contracts.firewall import FIREWALL_SCHEMA_VERSION
from guardian.integration import (
    EXPECTED_COMPONENT_VERSIONS,
    INTEGRATION_SCHEMA_VERSION,
    IntegrationError,
    IntegrationRequest,
    run_integration,
    write_evidence_once,
)

SYMBOL = "XAUUSD."
NOW = datetime(2026, 11, 25, 13, 1, tzinfo=timezone.utc)
VERSIONS = dict(EXPECTED_COMPONENT_VERSIONS)


def _monitor_bars(count: int = 60) -> list[MarketBar]:
    values = [4000.0 + index * 0.1 for index in range(count)]
    start = datetime(2026, 11, 25, 8, 0, tzinfo=timezone.utc)
    return [
        MarketBar(
            symbol=SYMBOL, timeframe=Timeframe.M5,
            time_utc=start + timedelta(minutes=5 * index),
            open=values[index], high=values[index] + 1, low=values[index] - 1,
            close=values[index], tick_volume=10, spread_points=12,
        )
        for index in range(count)
    ]


def _backtest_bars() -> list[MarketBar]:
    closes = (
        [float(150 - i) for i in range(50)]
        + [float(102 + i) for i in range(40)]
        + [float(141 - i) for i in range(40)]
        + [float(102 + i) for i in range(40)]
    )
    start = datetime(2026, 1, 5, tzinfo=timezone.utc)
    return [
        MarketBar(
            symbol=SYMBOL, timeframe=Timeframe.M5,
            time_utc=start + timedelta(minutes=5 * index),
            open=value, high=value + 1, low=value - 1, close=value,
            tick_volume=10, spread_points=2, real_volume=0.0,
        )
        for index, value in enumerate(closes)
    ]


@pytest.fixture()
def integration_request(tmp_path: Path, project_root: Path) -> IntegrationRequest:
    db_path = tmp_path / "guardian.sqlite3"
    conn = connect(db_path)
    apply_migrations(conn, project_root / "migrations")
    store = MarketStore(conn, quota_bytes=2_000_000_000)
    store.record_run_start(FeedRun(
        run_id="phase8-feed", symbol=SYMBOL, kind="bars", timeframe=Timeframe.M5,
        started_utc=NOW - timedelta(minutes=10),
    ))
    store.upsert_bars("phase8-feed", _monitor_bars())
    conn.execute(
        "UPDATE feed_runs SET status='OK',started_utc=?,finished_utc=?,gaps=0 WHERE run_id=?",
        ((NOW - timedelta(minutes=10)).isoformat(), (NOW - timedelta(minutes=2)).isoformat(), "phase8-feed"),
    )
    conn.commit()
    SignalService(conn).run(now=NOW)
    conn.execute("UPDATE signal_runs SET created_utc=?", ((NOW - timedelta(minutes=1)).isoformat(),))
    conn.execute(
        "INSERT INTO time_sync(created_utc,status,offset_ms,mad_ms,samples) VALUES(?,?,?,?,?)",
        ((NOW - timedelta(minutes=1)).isoformat(), "HIGH", -40.0, 1.0, 12),
    )
    conn.execute(
        "INSERT INTO audit_events(created_utc,run_id,event_type,severity,message,payload) VALUES(?,?,?,?,?,?)",
        ((NOW - timedelta(minutes=1)).isoformat(), "phase8", "MONITOR_HEALTHY", "INFO", "ok", "{}"),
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
    report = run_monitoring(
        db_path=db_path,
        settings_path=project_root / "configs" / "config.toml",
        worker_state_path=worker,
        audit_path=audit,
        heartbeat_timeout_s=300,
        observed_at_utc=NOW,
    )
    assert report.overall_state == "HEALTHY"

    switch = KillSwitchStore(tmp_path / "kill-switch.json")
    clear_state = switch.recover(expected_generation=0)
    assert clear_state.state == "CLEAR"
    firewall_request = FirewallRequest(
        request_id="phase8-policy-status",
        message_type="POLICY_STATUS",
        issued_at_utc=NOW,
        payload={},
    )
    return IntegrationRequest(
        bars=tuple(_backtest_bars()),
        backtest_spec=BacktestSpec(
            symbol=SYMBOL,
            point_size=Decimal("0.01"),
            slippage_points=Decimal("1"),
            commission_per_round_trip=Decimal("0.03"),
        ),
        monitoring_report=report,
        firewall_request=firewall_request,
        policy_context=PolicyContext(phase=5, account_mode="DEMO"),
        kill_switch_state=clear_state,
        expected_kill_switch_generation=clear_state.generation,
        software_revision="a" * 40,
        component_versions=VERSIONS,
        observed_at_utc=NOW,
        monitoring_max_age_seconds=60,
    )


def test_debug_report_integrity_contract(integration_request, monkeypatch):
    import guardian.integration as integration

    monkeypatch.setattr(integration.IntegrationResult, "verify_integrity", lambda self: True)
    result = run_integration(integration_request)
    required_spec = {
        "symbol", "strategy_id", "strategy_version", "timeframe", "point_size",
        "slippage_points", "commission_per_round_trip", "fill_convention",
        "spread_source", "position_model", "commission_model", "terminal_handling",
    }
    required_backtest = {
        "symbol", "strategy", "timeframe", "bars_seen", "signals_seen",
        "trade_count", "wins", "losses", "breakeven", "win_rate",
        "input_sha256", "content_sha256", "units_notice",
    }
    checks = {
        "reason_codes_empty": not result.reason_codes,
        "software_revision": bool(integration._REVISION.fullmatch(result.software_revision or "")),
        "component_versions": result.component_versions == integration.EXPECTED_COMPONENT_VERSIONS,
        "backtest_type": type(result.backtest) is dict,
        "backtest_spec_type": type(result.backtest_spec) is dict,
        "backtest_spec_keys": set(result.backtest_spec or {}) == required_spec,
        "backtest_keys": set(result.backtest or {}) == required_backtest,
        "monitoring_input_sha": bool(integration._SHA256.fullmatch(result.monitoring_input_sha256 or "")),
        "monitoring_report_sha": bool(integration._SHA256.fullmatch(result.monitoring_report_sha256 or "")),
        "monitoring_digests": bool(result.monitoring_source_digests) and all(
            type(v) is str and bool(integration._SHA256.fullmatch(v))
            for v in result.monitoring_source_digests.values()
        ),
        "runtime_keys": set(result.runtime_provenance) == {
            "python_implementation", "python_version", "operating_system", "architecture"
        },
        "runtime_values": all(type(v) is str and v for v in result.runtime_provenance.values()),
        "firewall_request_type": type(result.firewall_request) is dict,
        "firewall_reason": result.firewall_reason_code == "POLICY_STATUS_ONLY",
        "kill_version": result.kill_switch_version == 1,
        "kill_state": result.kill_switch_state == "CLEAR",
        "kill_generation": type(result.kill_switch_generation) is int and result.kill_switch_generation >= 1,
        "kill_updated": type(result.kill_switch_updated_at_utc) is str,
        "observed": type(result.observed_at_utc) is str,
        "backtest_input_sha": bool(integration._SHA256.fullmatch((result.backtest or {}).get("input_sha256", ""))),
        "backtest_content_sha": bool(integration._SHA256.fullmatch((result.backtest or {}).get("content_sha256", ""))),
        "report_hash": integration._sha256(integration._canonical_bytes(result._material())) == result.report_sha256,
    }
    print("DEBUG_INTEGRITY_CHECKS", json.dumps(checks, sort_keys=True))
    print("DEBUG_REPORT_SHA", result.report_sha256)
    print("DEBUG_EXPECTED_SHA", integration._sha256(integration._canonical_bytes(result._material())))
    assert all(checks.values())

def test_integration_composes_accepted_components_and_is_deterministic(integration_request):
    first = run_integration(integration_request)
    second = run_integration(integration_request)
    assert first.state == "RESEARCH_READY", first.reason_codes
    assert first.reason_codes == ()
    assert first.verify_integrity()
    assert first.integration_id == second.integration_id
    assert first.report_sha256 == second.report_sha256
    assert first.backtest["trade_count"] > 0
    assert "trades" not in first.backtest
    assert not {
        "gross_pnl_price_units", "net_pnl_price_units", "expectancy_price_units",
        "profit_factor", "max_drawdown_price_units",
    } & set(first.backtest)
    assert first.monitoring_input_sha256 == integration_request.monitoring_report.input_sha256
    assert first.kill_switch_state == "CLEAR"
    assert first.firewall_request["message_type"] == "POLICY_STATUS"
    assert first.backtest_spec["fill_convention"].startswith("MT5 BID OHLC")
    assert first.backtest_spec["commission_model"].startswith("explicit price-unit")
    assert "config_file" in first.monitoring_source_digests
    assert len(first.monitoring_source_digests["config_file"]) == 64
    assert first.runtime_provenance["python_version"]
    assert first.firewall_reason_code == "POLICY_STATUS_ONLY"
    assert first.kill_switch_generation == 1
    assert first.observed_at_utc == NOW.isoformat()
    assert first.component_versions == EXPECTED_COMPONENT_VERSIONS


@pytest.mark.parametrize(
    ("field", "value", "reason"),
    [
        ("component_versions", {"guardian": True, "config": 1, "firewall": 1, "monitoring": 1, "integration": 1},
         "COMPONENT_VERSION_MISMATCH"),
        ("software_revision", "not-a-commit", "SOFTWARE_REVISION_INVALID"),
    ],
)
def test_invalid_provenance_and_versions_fail_closed(integration_request, field, value, reason):
    result = run_integration(replace(integration_request, **{field: value}))
    assert result.state == "BLOCKED"
    assert result.reason_codes == (reason,)
    assert result.backtest is None
    assert result.verify_integrity()


@pytest.mark.parametrize(
    "versions",
    [
        {**VERSIONS, "unexpected": 1},
        {key: value for key, value in VERSIONS.items() if key != "config"},
    ],
)
def test_unknown_or_missing_component_versions_fail_closed(integration_request, versions):
    result = run_integration(replace(integration_request, component_versions=versions))
    assert result.state == "BLOCKED"
    assert result.reason_codes == ("COMPONENT_VERSION_SET_INVALID",)
    assert result.backtest is None


def test_policy_status_payload_is_not_accepted(integration_request):
    request = FirewallRequest(
        request_id="phase8-status-payload",
        message_type="POLICY_STATUS",
        issued_at_utc=NOW,
        payload={"include_account": True},
    )
    result = run_integration(replace(integration_request, firewall_request=request))
    assert result.state == "BLOCKED"
    assert result.reason_codes == ("FIREWALL_STATUS_INPUT_INVALID",)



def test_historical_bar_schema_mismatch_blocks_before_backtest(integration_request):
    bars = list(integration_request.bars)
    bars[0] = replace(bars[0], schema_version=999)
    result = run_integration(replace(integration_request, bars=tuple(bars)))
    assert result.state == "BLOCKED"
    assert result.reason_codes == ("HISTORICAL_BAR_SCHEMA_MISMATCH",)
    assert result.backtest is None


def test_future_or_forming_historical_bar_blocks(integration_request):
    bars = list(integration_request.bars)
    bars[-1] = replace(bars[-1], time_utc=NOW)
    result = run_integration(replace(integration_request, bars=tuple(bars)))
    assert result.state == "BLOCKED"
    assert result.reason_codes == ("HISTORICAL_BAR_NOT_CLOSED",)
    assert result.backtest is None


def test_stale_firewall_status_request_blocks(integration_request):
    stale = replace(
        integration_request.firewall_request,
        issued_at_utc=NOW - timedelta(minutes=2),
    )
    result = run_integration(replace(integration_request, firewall_request=stale))
    assert result.state == "BLOCKED"
    assert result.reason_codes == ("FIREWALL_STATUS_REQUEST_STALE",)
    assert result.backtest is None



def test_monitoring_symbol_and_timeframe_must_match_backtest(integration_request):
    foreign_bars = tuple(replace(bar, symbol="EURUSD") for bar in integration_request.bars)
    foreign_spec = replace(integration_request.backtest_spec, symbol="EURUSD")
    result = run_integration(replace(
        integration_request, bars=foreign_bars, backtest_spec=foreign_spec
    ))
    assert result.state == "BLOCKED"
    assert result.reason_codes == ("MONITORING_SCOPE_MISMATCH",)
    assert result.backtest is None



def test_monitoring_integrity_failure_blocks_without_partial_backtest(integration_request):
    changed = replace(integration_request.monitoring_report, report_sha256="0" * 64)
    result = run_integration(replace(integration_request, monitoring_report=changed))
    assert result.state == "BLOCKED"
    assert result.reason_codes == ("MONITORING_REPORT_INTEGRITY_FAILED",)
    assert result.backtest is None


def test_stale_monitoring_report_blocks_with_explicit_replay_clock(integration_request):
    stale_clock = NOW + timedelta(minutes=2)
    result = run_integration(replace(integration_request, observed_at_utc=stale_clock))
    assert result.state == "BLOCKED"
    assert result.reason_codes == ("MONITORING_REPORT_STALE",)
    assert result.backtest is None


def test_missing_or_nonpositive_monitoring_age_limit_blocks(integration_request):
    result = run_integration(replace(integration_request, monitoring_max_age_seconds=0))
    assert result.state == "BLOCKED"
    assert result.reason_codes == ("MONITORING_MAX_AGE_INVALID",)


def test_active_kill_switch_blocks_and_is_never_cleared(integration_request, tmp_path):
    store = KillSwitchStore(tmp_path / "active-switch.json")
    active = store.activate()
    result = run_integration(replace(integration_request, kill_switch_state=active, expected_kill_switch_generation=active.generation))
    assert result.state == "BLOCKED"
    assert result.reason_codes == ("KILL_SWITCH_ACTIVE",)
    assert store.read().active is True


def test_stale_kill_switch_generation_blocks(integration_request):
    result = run_integration(replace(integration_request, expected_kill_switch_generation=99))
    assert result.state == "BLOCKED"
    assert result.reason_codes == ("KILL_SWITCH_GENERATION_MISMATCH",)
    assert result.backtest is None



def test_firewall_execution_operation_is_denied(integration_request):
    denied = FirewallRequest(
        request_id="phase8-forbidden",
        message_type="ORDER_SEND",
        issued_at_utc=NOW,
        payload={},
    )
    result = run_integration(replace(integration_request, firewall_request=denied))
    assert result.state == "BLOCKED"
    assert result.reason_codes == ("FIREWALL_STATUS_INPUT_INVALID",)


def test_monitoring_degraded_or_blocked_never_becomes_research_ready(integration_request):
    changed = replace(integration_request.monitoring_report, overall_state="BLOCKED")
    result = run_integration(replace(integration_request, monitoring_report=changed))
    assert result.state == "BLOCKED"
    assert result.backtest is None


def test_create_once_evidence_is_idempotent_and_detects_collision(integration_request, tmp_path):
    first = run_integration(integration_request)
    path = tmp_path / "evidence" / f"{first.integration_id}.json"
    created, digest = write_evidence_once(path, first)
    assert created is True
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
    sidecar = Path(str(path) + ".sha256")
    assert sidecar.read_text(encoding="ascii") == f"{digest}  {path.name}\n"
    created_again, digest_again = write_evidence_once(path, first)
    assert created_again is False
    assert digest_again == digest
    assert path.read_bytes().endswith(b"\n")
    persisted = json.loads(path.read_text(encoding="utf-8"))
    assert "trades" not in persisted["backtest"]

    different = run_integration(replace(integration_request, software_revision="b" * 40))
    assert different.integration_id != first.integration_id
    with pytest.raises(IntegrationError, match="collision"):
        write_evidence_once(path, different)


def test_evidence_writer_rejects_invalid_result_and_non_json_path(integration_request, tmp_path):
    result = run_integration(integration_request)
    with pytest.raises(IntegrationError):
        write_evidence_once(tmp_path / "bad.txt", result)
    tampered = replace(result, report_sha256="f" * 64)
    with pytest.raises(IntegrationError):
        write_evidence_once(tmp_path / "bad.json", tampered)


def test_component_crash_produces_one_blocked_envelope(integration_request, monkeypatch):
    import guardian.integration as integration

    def crash(*args, **kwargs):
        raise RuntimeError("private component detail must not leak")

    monkeypatch.setattr(integration, "run_backtest", crash)
    result = integration.run_integration(integration_request)
    assert result.state == "BLOCKED"
    assert result.reason_codes == ("INTEGRATION_COMPONENT_FAILURE",)
    assert result.backtest is None
    assert "private component detail" not in json.dumps(result.to_dict())



def test_historical_bar_closure_uses_declared_timeframe():
    source = inspect.getsource(run_integration)
    assert "request.backtest_spec.timeframe.minutes" in source


def test_integration_module_has_no_broker_network_or_order_surface():
    import guardian.integration as integration

    tree = ast.parse(inspect.getsource(integration))
    forbidden = {"MetaTrader5", "requests", "httpx", "socket", "order_send", "order_check", "order_modify"}
    names = {
        node.id for node in ast.walk(tree) if isinstance(node, ast.Name)
    } | {
        node.attr for node in ast.walk(tree) if isinstance(node, ast.Attribute)
    }
    imports = {
        alias.name.split(".")[0]
        for node in ast.walk(tree)
        if isinstance(node, (ast.Import, ast.ImportFrom))
        for alias in node.names
    }
    assert not (forbidden & names)
    assert not (forbidden & imports)
