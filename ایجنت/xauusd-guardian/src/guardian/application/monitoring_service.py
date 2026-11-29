"""Read-only operational telemetry collection and monitoring application service."""

from __future__ import annotations

import hashlib
import json
import math
import os
import shutil
import sqlite3
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any, Callable, Mapping
from urllib.parse import quote

from guardian.adapters.process_probe import process_is_alive
from guardian.audit.trail import AuditIntegrityError, TamperEvidentAuditTrail
from guardian.config.settings import ConfigError, Settings, load_settings
from guardian.contracts.market import MarketBar, Timeframe
from guardian.domain.market.quality import validate_bars
from guardian.domain.market.session import SessionCalendar
from guardian.domain.monitoring import MetricObservation, MonitorState, MonitoringReport, evaluate_monitoring
from guardian.domain.strategy.ema_cross import SPEC as EMA_SPEC
from guardian.observability.logging_setup import scrub_mapping


M5_MINUTES = Timeframe.M5.minutes
BAR_LIMIT = 500
QUARANTINED_RUNS = "SELECT run_id FROM feed_runs WHERE status = 'QUARANTINED'"
CRITICAL_EVENT_SQL = (
    "SELECT COUNT(*) FROM audit_events WHERE upper(severity) = 'CRITICAL' "
    "OR upper(event_type) LIKE '%VIOLATION%' "
    "OR upper(event_type) LIKE '%EXECUTION_ATTEMPT%' "
    "OR upper(event_type) LIKE '%ORDER_SUBMISSION%' "
    "OR upper(event_type) LIKE '%ACCOUNT_FINANCIAL_READ%'"
)


def _iso(value: datetime) -> str:
    return value.astimezone(timezone.utc).isoformat()


def _parse_utc(value: object, field: str) -> datetime:
    if not isinstance(value, str) or not value:
        raise ValueError(f"{field} missing")
    try:
        result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{field} malformed") from exc
    if result.tzinfo is None or result.utcoffset() is None:
        raise ValueError(f"{field} must be timezone-aware")
    return result.astimezone(timezone.utc)


def _finite_number(value: object) -> bool:
    if isinstance(value, bool) or not isinstance(value, (int, float, Decimal)):
        return False
    try:
        return math.isfinite(float(value))
    except (ValueError, TypeError, OverflowError):
        return False


def _json_digest(value: Mapping[str, Any]) -> str:
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def _file_digest(path: Path | None) -> str | None:
    if path is None or not path.is_file():
        return None
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _readonly_connection(db_path: Path) -> sqlite3.Connection:
    uri_path = quote(str(db_path.resolve()).replace("\\", "/"), safe="/:")
    connection = sqlite3.connect(f"file:{uri_path}?mode=ro", uri=True)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA query_only = ON")
    return connection


def _metric(
    now: datetime,
    name: str,
    source: str,
    value_type: str,
    unit: str,
    value: str | int | float | bool | None,
    validity_rule: str,
    *,
    state: MonitorState = MonitorState.HEALTHY,
    valid: bool = True,
    reason_code: str | None = None,
) -> MetricObservation:
    return MetricObservation(
        name=name,
        source=source,
        value_type=value_type,
        unit=unit,
        value=value,
        validity_rule=validity_rule,
        valid=valid,
        state=state,
        reason_code=reason_code,
        sampled_at_utc=now,
    )


def _load_worker_state(path: Path) -> dict[str, object]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    required = {
        "schema_version", "pid", "state", "heartbeat_utc",
        "restricted", "integrity_rid", "ipc_authenticated",
    }
    if not isinstance(raw, dict) or set(raw) != required:
        raise ValueError("worker-state schema mismatch")
    if type(raw["schema_version"]) is not int or raw["schema_version"] != 1:
        raise ValueError("worker-state version mismatch")
    if type(raw["pid"]) is not int or raw["pid"] <= 0:
        raise ValueError("worker PID invalid")
    if raw["state"] not in {"RUNNING", "STOPPED"}:
        raise ValueError("worker state invalid")
    heartbeat = _parse_utc(raw["heartbeat_utc"], "heartbeat_utc")
    if type(raw["restricted"]) is not bool or type(raw["ipc_authenticated"]) is not bool:
        raise ValueError("worker security flags invalid")
    if type(raw["integrity_rid"]) is not int or raw["integrity_rid"] < 0:
        raise ValueError("worker integrity RID invalid")
    return {
        "schema_version": 1,
        "pid": raw["pid"],
        "state": raw["state"],
        "heartbeat_utc": _iso(heartbeat),
        "restricted": raw["restricted"],
        "integrity_rid": raw["integrity_rid"],
        "ipc_authenticated": raw["ipc_authenticated"],
    }


class MonitoringService:
    """Collect telemetry from read-only sources and produce a reproducible report."""

    def __init__(
        self,
        *,
        process_probe: Callable[[int], bool | None] = process_is_alive,
        storage_probe: Callable[[sqlite3.Connection, Path, int], Mapping[str, object]] | None = None,
    ) -> None:
        self._process_probe = process_probe
        self._storage_probe = storage_probe or self._default_storage_probe

    @staticmethod
    def _default_storage_probe(
        connection: sqlite3.Connection,
        db_path: Path,
        quota_bytes: int,
    ) -> Mapping[str, object]:
        quick_rows = connection.execute("PRAGMA quick_check").fetchall()
        quick_check = str(quick_rows[0][0]) if quick_rows else "missing"
        page_count = int(connection.execute("PRAGMA page_count").fetchone()[0])
        page_size = int(connection.execute("PRAGMA page_size").fetchone()[0])
        usage = page_count * page_size
        for suffix in ("-wal", "-shm"):
            try:
                usage += os.path.getsize(str(db_path) + suffix)
            except OSError:
                pass
        free = shutil.disk_usage(db_path.parent).free
        return {
            "quick_check": quick_check,
            "page_count": page_count,
            "page_size": page_size,
            "usage_bytes": int(usage),
            "quota_bytes": int(quota_bytes),
            "free_bytes": int(free),
        }

    @staticmethod
    def _session_calendar(settings: Settings) -> SessionCalendar:
        session = settings.market_data.session  # type: ignore[union-attr]
        return SessionCalendar(
            anchor=session.anchor,
            week_open_weekday=session.week_open_weekday,
            week_open_hour=session.week_open_hour,
            week_close_weekday=session.week_close_weekday,
            week_close_hour=session.week_close_hour,
            break_start_hour=session.break_start_hour,
            break_end_hour=session.break_end_hour,
        )

    def collect(
        self,
        *,
        db_path: str | Path,
        config_path: str | Path,
        worker_state_path: str | Path,
        audit_trail_path: str | Path,
        symbol: str,
        observed_at_utc: datetime,
        heartbeat_timeout_seconds: int,
    ) -> MonitoringReport:
        if observed_at_utc.tzinfo is None or observed_at_utc.utcoffset() is None:
            raise ValueError("observed_at_utc must be timezone-aware")
        now = observed_at_utc.astimezone(timezone.utc)
        if type(heartbeat_timeout_seconds) is not int or heartbeat_timeout_seconds <= 0:
            raise ValueError("heartbeat_timeout_seconds must be a positive integer")
        db_file = Path(db_path)
        config_file = Path(config_path)
        worker_file = Path(worker_state_path)
        audit_file = Path(audit_trail_path)

        metrics: list[MetricObservation] = []
        snapshot: dict[str, Any] = {
            "schema_version": 1,
            "observed_at_utc": _iso(now),
            "symbol": symbol,
            "timeframe": Timeframe.M5.value,
            "heartbeat_timeout_seconds": heartbeat_timeout_seconds,
        }
        settings: Settings | None = None
        settings_error: str | None = None
        try:
            settings = load_settings(config_file)
            if settings.logging.redact is not True:
                raise ConfigError("mandatory redaction is disabled")
            snapshot["risk_config"] = {
                "risk_percent": settings.risk.risk_percent,
                "min_effective_risk_ratio": settings.risk.min_effective_risk_ratio,
                "max_spread_points": settings.risk.max_spread_points,
                "require_stop_loss": settings.risk.require_stop_loss,
                "redaction_required": settings.logging.redact,
            }
        except Exception as exc:
            settings_error = type(exc).__name__
            snapshot["config"] = {"valid": False, "error_type": settings_error}

        # Risk-contract health uses only static risk policy; account/balance/equity fields are never read.
        if settings is None:
            metrics.append(_metric(
                now, "risk_contract", "toml:[risk]", "status", "status", "INVALID",
                "strict config parses; risk_percent in (0,5], min_effective_risk_ratio in (0,1], "
                "max_spread_points >= 0, require_stop_loss=true",
                state=MonitorState.BLOCKED, valid=False, reason_code="RISK_CONFIG_INVALID",
            ))
        else:
            risk = settings.risk
            risk_ok = (
                _finite_number(risk.risk_percent)
                and 0 < risk.risk_percent <= 5
                and _finite_number(risk.min_effective_risk_ratio)
                and 0 < risk.min_effective_risk_ratio <= 1
                and risk.max_spread_points >= 0
                and risk.require_stop_loss is True
            )
            metrics.append(_metric(
                now, "risk_contract", "toml:[risk]", "status", "status",
                "VALID" if risk_ok else "INVALID",
                "strict config bounds; require_stop_loss=true; no account financial inputs",
                state=MonitorState.HEALTHY if risk_ok else MonitorState.BLOCKED,
                valid=True, reason_code=None if risk_ok else "RISK_CONTRACT_INVALID",
            ))

        connection: sqlite3.Connection | None = None
        db_error: str | None = None
        try:
            if not db_file.is_file():
                raise FileNotFoundError("database file missing")
            connection = _readonly_connection(db_file)
        except Exception as exc:
            db_error = type(exc).__name__
            snapshot["database"] = {"available": False, "error_type": db_error}

        bars: list[MarketBar] = []
        latest_feed: dict[str, object] | None = None
        quality_payload: dict[str, object] = {}
        if connection is None:
            metrics.append(_metric(
                now, "data_quality", "sqlite:bars+feed_runs", "status", "status", "UNKNOWN",
                "at least 50 ordered valid M5 bars; non-quarantined latest feed OK/DEGRADED; session-aware quality check",
                state=MonitorState.BLOCKED, valid=False, reason_code="DATABASE_UNAVAILABLE",
            ))
        elif settings is None or settings.market_data is None:
            metrics.append(_metric(
                now, "data_quality", "sqlite:bars+feed_runs", "status", "status", "UNKNOWN",
                "configured market-data session and thresholds required",
                state=MonitorState.BLOCKED, valid=False, reason_code="MARKET_DATA_CONFIG_MISSING",
            ))
        else:
            try:
                rows = connection.execute(
                    "SELECT symbol,timeframe,time_utc,open,high,low,close,tick_volume,spread_points,real_volume "
                    "FROM bars WHERE symbol = ? AND timeframe = ? "
                    f"AND run_id NOT IN ({QUARANTINED_RUNS}) ORDER BY time_utc DESC LIMIT ?",
                    (symbol, Timeframe.M5.value, BAR_LIMIT),
                ).fetchall()
                for row in reversed(rows):
                    stamp = _parse_utc(row["time_utc"], "bar.time_utc")
                    bars.append(MarketBar(
                        symbol=row["symbol"], timeframe=Timeframe.M5, time_utc=stamp,
                        open=row["open"], high=row["high"], low=row["low"], close=row["close"],
                        tick_volume=row["tick_volume"], spread_points=row["spread_points"],
                        real_volume=row["real_volume"],
                    ))
                feed_row = connection.execute(
                    "SELECT status,started_utc,finished_utc,inserted,revised,gaps "
                    "FROM feed_runs WHERE symbol = ? AND lower(kind) = 'bars' AND timeframe = ? "
                    "ORDER BY started_utc DESC LIMIT 1",
                    (symbol, Timeframe.M5.value),
                ).fetchone()
                if feed_row is not None:
                    latest_feed = {
                        "status": str(feed_row["status"]).upper(),
                        "started_utc": _iso(_parse_utc(feed_row["started_utc"], "feed.started_utc")),
                        "finished_utc": None if feed_row["finished_utc"] is None else _iso(_parse_utc(feed_row["finished_utc"], "feed.finished_utc")),
                        "inserted": int(feed_row["inserted"]),
                        "revised": int(feed_row["revised"]),
                        "gaps": int(feed_row["gaps"]),
                    }
                calendar = self._session_calendar(settings)
                quality = validate_bars(
                    bars,
                    calendar=calendar,
                    now_utc=now,
                    gap_tolerance_bars=settings.market_data.gap_tolerance_bars,
                    stale_after_bars=settings.market_data.stale_after_bars,
                    min_bars_ratio=0.5,
                )
                future_bar = any(bar.time_utc > now for bar in bars)
                reasons: list[str] = []
                state = MonitorState.HEALTHY
                valid = True
                reason_code = None
                if len(bars) < EMA_SPEC.warmup_bars:
                    state, reason_code = MonitorState.BLOCKED, "INSUFFICIENT_M5_BARS"
                elif future_bar:
                    state, reason_code = MonitorState.BLOCKED, "FUTURE_BAR_TIMESTAMP"
                elif latest_feed is None:
                    state, reason_code = MonitorState.BLOCKED, "LATEST_FEED_RUN_MISSING"
                elif latest_feed["status"] not in {"OK", "DEGRADED"} or latest_feed["finished_utc"] is None:
                    state, reason_code = MonitorState.BLOCKED, "LATEST_FEED_RUN_NOT_COMPLETE"
                elif quality.status.value in {"BLOCKED", "FAILED"}:
                    state, reason_code = MonitorState.BLOCKED, "MARKET_QUALITY_BLOCKED"
                elif quality.status.value == "DEGRADED" or latest_feed["status"] == "DEGRADED":
                    state, reason_code = MonitorState.DEGRADED, "MARKET_QUALITY_DEGRADED"
                quality_payload = {
                    "status": quality.status.value,
                    "expected_bars": quality.expected_bars,
                    "received_bars": quality.received_bars,
                    "invalid_bars": quality.invalid_bars,
                    "duplicates": quality.duplicates,
                    "gaps": quality.gaps,
                    "max_gap_bars": quality.max_gap_bars,
                    "reasons": list(quality.reasons),
                }
                snapshot["data"] = {
                    "feed_run": latest_feed,
                    "quality": quality_payload,
                    "bars": [{
                        "time_utc": _iso(bar.time_utc),
                        "open": str(bar.open), "high": str(bar.high), "low": str(bar.low), "close": str(bar.close),
                        "tick_volume": bar.tick_volume, "spread_points": bar.spread_points,
                        "real_volume": str(bar.real_volume),
                    } for bar in bars],
                }
                metrics.append(_metric(
                    now, "data_quality", "sqlite:bars+feed_runs;validate_bars", "status", "status",
                    quality.status.value,
                    ">=50 ordered valid M5 bars; quarantined runs excluded; configured session/gap/stale rules; latest feed OK/DEGRADED",
                    state=state, valid=valid, reason_code=reason_code,
                ))
            except Exception as exc:
                snapshot["data"] = {"valid": False, "error_type": type(exc).__name__}
                metrics.append(_metric(
                    now, "data_quality", "sqlite:bars+feed_runs;validate_bars", "status", "status", "INVALID",
                    "ordered, timezone-aware, valid M5 bars and complete feed-run telemetry",
                    state=MonitorState.BLOCKED, valid=False, reason_code="DATA_TELEMETRY_MALFORMED",
                ))

        # Signal health: compare the latest deterministic signal run with the latest closed M5 bar.
        if connection is None:
            metrics.append(_metric(
                now, "signal_health", "sqlite:signal_runs+signals", "status", "status", "UNKNOWN",
                "latest ema_cross_v1 M5 run matches latest closed M5 bar and stored signal count",
                state=MonitorState.BLOCKED, valid=False, reason_code="DATABASE_UNAVAILABLE",
            ))
        else:
            try:
                run = connection.execute(
                    "SELECT run_id,strategy_id,timeframe,from_utc,to_utc,bars_seen,signals,status,created_utc "
                    "FROM signal_runs WHERE symbol = ? AND strategy_id = ? AND timeframe = ? "
                    "ORDER BY created_utc DESC LIMIT 1",
                    (symbol, EMA_SPEC.id, Timeframe.M5.value),
                ).fetchone()
                closed_bars = [bar for bar in bars if bar.time_utc + timedelta(minutes=M5_MINUTES) <= now]
                if run is None or len(closed_bars) < EMA_SPEC.warmup_bars:
                    signal_state, signal_reason, signal_valid = MonitorState.BLOCKED, "SIGNAL_RUN_MISSING_OR_INSUFFICIENT", False
                    signal_value = "UNKNOWN"
                    signal_snapshot: dict[str, object] = {"valid": False, "reason_code": signal_reason}
                else:
                    run_from = _parse_utc(run["from_utc"], "signal_run.from_utc")
                    run_to = _parse_utc(run["to_utc"], "signal_run.to_utc")
                    created = _parse_utc(run["created_utc"], "signal_run.created_utc")
                    expected_to = closed_bars[-1].time_utc + timedelta(minutes=M5_MINUTES)
                    signal_rows = connection.execute(
                        "SELECT bar_time_utc,direction,strength,reason_code FROM signals "
                        "WHERE symbol = ? AND timeframe = ? AND strategy_id = ? "
                        "AND bar_time_utc >= ? AND bar_time_utc < ? ORDER BY bar_time_utc",
                        (symbol, Timeframe.M5.value, EMA_SPEC.id, _iso(run_from), _iso(run_to)),
                    ).fetchall()
                    signal_records: list[dict[str, str]] = []
                    malformed = False
                    for item in signal_rows:
                        stamp = _parse_utc(item["bar_time_utc"], "signal.bar_time_utc")
                        direction = str(item["direction"])
                        strength = Decimal(str(item["strength"]))
                        reason = str(item["reason_code"])
                        if direction not in {"LONG", "SHORT"} or not strength.is_finite() or not Decimal(0) <= strength <= Decimal(1) or not reason.strip():
                            malformed = True
                        signal_records.append({
                            "bar_time_utc": _iso(stamp),
                            "direction": direction,
                            "strength": str(strength),
                            "reason_code": reason,
                        })
                    consistent = (
                        str(run["status"]).upper() == "OK"
                        and int(run["bars_seen"]) >= EMA_SPEC.warmup_bars
                        and int(run["signals"]) >= 0
                        and run_from < run_to
                        and run_to == expected_to
                        and created <= now
                        and len(signal_rows) == int(run["signals"])
                        and not malformed
                    )
                    signal_state = MonitorState.HEALTHY if consistent else MonitorState.BLOCKED
                    signal_reason = None if consistent else "SIGNAL_RUN_STALE_OR_CONTRADICTORY"
                    signal_valid = True
                    signal_value = "OK" if consistent else "INVALID"
                    signal_snapshot = {
                        "run": {
                            "strategy_id": str(run["strategy_id"]),
                            "timeframe": str(run["timeframe"]),
                            "from_utc": _iso(run_from),
                            "to_utc": _iso(run_to),
                            "bars_seen": int(run["bars_seen"]),
                            "signals": int(run["signals"]),
                            "status": str(run["status"]),
                            "created_utc": _iso(created),
                        },
                        "latest_closed_bar_end_utc": _iso(expected_to),
                        "signals": signal_records,
                    }
                snapshot["signals"] = signal_snapshot
                metrics.append(_metric(
                    now, "signal_health", "sqlite:signal_runs+signals", "status", "status", signal_value,
                    "latest ema_cross_v1 M5 run OK; >=50 bars; to_utc equals latest closed M5 bar end; signal count and contracts agree",
                    state=signal_state, valid=signal_valid, reason_code=signal_reason,
                ))
            except Exception as exc:
                snapshot["signals"] = {"valid": False, "error_type": type(exc).__name__}
                metrics.append(_metric(
                    now, "signal_health", "sqlite:signal_runs+signals", "status", "status", "INVALID",
                    "timezone-aware signal run; valid direction/strength; matching latest closed bar and count",
                    state=MonitorState.BLOCKED, valid=False, reason_code="SIGNAL_TELEMETRY_MALFORMED",
                ))

        # Worker telemetry and OS liveness are separate facts; both must be valid.
        try:
            worker = _load_worker_state(worker_file)
            heartbeat = _parse_utc(worker["heartbeat_utc"], "heartbeat_utc")
            age = (now - heartbeat).total_seconds()
            pid_alive = self._process_probe(int(worker["pid"]))
            worker_reason = None
            worker_state = MonitorState.HEALTHY
            if heartbeat > now:
                worker_state, worker_reason = MonitorState.BLOCKED, "WORKER_HEARTBEAT_IN_FUTURE"
            elif age > heartbeat_timeout_seconds:
                worker_state, worker_reason = MonitorState.BLOCKED, "WORKER_HEARTBEAT_STALE"
            elif worker["state"] != "RUNNING":
                worker_state, worker_reason = MonitorState.BLOCKED, "WORKER_NOT_RUNNING"
            elif pid_alive is False:
                worker_state, worker_reason = MonitorState.BLOCKED, "WORKER_PROCESS_DEAD"
            elif pid_alive is None:
                worker_state, worker_reason = MonitorState.BLOCKED, "WORKER_PROCESS_STATUS_UNKNOWN"
            elif worker["restricted"] is not True:
                worker_state, worker_reason = MonitorState.BLOCKED, "WORKER_TOKEN_UNRESTRICTED"
            elif worker["ipc_authenticated"] is not True:
                worker_state, worker_reason = MonitorState.BLOCKED, "WORKER_IPC_NOT_AUTHENTICATED"
            snapshot["worker"] = {**worker, "process_alive": pid_alive, "heartbeat_age_seconds": age}
            metrics.append(_metric(
                now, "process_liveness", "worker-state.json+read-only OS PID probe", "status", "status",
                str(worker["state"]),
                "exact schema v1; PID exists; RUNNING; heartbeat age <= explicit timeout; restricted=true; IPC authenticated=true",
                state=worker_state, valid=True, reason_code=worker_reason,
            ))
        except Exception as exc:
            snapshot["worker"] = {"valid": False, "error_type": type(exc).__name__}
            metrics.append(_metric(
                now, "process_liveness", "worker-state.json+read-only OS PID probe", "status", "status", "UNKNOWN",
                "exact schema v1 and live process; positive PID; aware heartbeat; restricted and IPC-authenticated",
                state=MonitorState.BLOCKED, valid=False, reason_code="WORKER_TELEMETRY_INVALID",
            ))

        # Clock synchronization is a distinct persisted source, not inferred from the host clock.
        if connection is None:
            metrics.append(_metric(
                now, "clock_sync", "sqlite:time_sync", "status", "status", "UNKNOWN",
                "latest HIGH/LOW time_sync row with finite offset/MAD and positive sample count",
                state=MonitorState.BLOCKED, valid=False, reason_code="DATABASE_UNAVAILABLE",
            ))
        else:
            try:
                row = connection.execute(
                    "SELECT created_utc,status,offset_ms,mad_ms,samples FROM time_sync ORDER BY created_utc DESC LIMIT 1"
                ).fetchone()
                if row is None:
                    raise ValueError("time-sync row missing")
                created = _parse_utc(row["created_utc"], "time_sync.created_utc")
                status = str(row["status"]).upper()
                offset = row["offset_ms"]
                mad = row["mad_ms"]
                samples = row["samples"]
                if created > now or status not in {"HIGH", "LOW"} or not _finite_number(offset) or not _finite_number(mad) or type(samples) is not int or samples <= 0:
                    raise ValueError("time-sync row malformed")
                state = MonitorState.HEALTHY if status == "HIGH" else MonitorState.DEGRADED
                reason = None if status == "HIGH" else "CLOCK_SYNC_LOW"
                if latest_feed is not None and created < _parse_utc(str(latest_feed["started_utc"]), "feed.started_utc"):
                    state, reason = MonitorState.DEGRADED, "CLOCK_SYNC_PRECEDES_LATEST_FEED"
                snapshot["clock_sync"] = {
                    "created_utc": _iso(created), "status": status,
                    "offset_ms": float(offset), "mad_ms": float(mad), "samples": samples,
                }
                metrics.append(_metric(
                    now, "clock_sync", "sqlite:time_sync", "status", "status", status,
                    "latest row HIGH/LOW; finite offset/MAD; samples > 0; not future; not older than latest feed start",
                    state=state, valid=True, reason_code=reason,
                ))
            except Exception as exc:
                snapshot["clock_sync"] = {"valid": False, "error_type": type(exc).__name__}
                metrics.append(_metric(
                    now, "clock_sync", "sqlite:time_sync", "status", "status", "UNKNOWN",
                    "latest timezone-aware HIGH/LOW row with finite offset/MAD and positive sample count",
                    state=MonitorState.BLOCKED, valid=False, reason_code="CLOCK_SYNC_INVALID_OR_MISSING",
                ))

        # Audit chain and DB safety events: never select or serialize message/payload columns.
        audit_count = 0
        audit_valid = False
        audit_error: str | None = None
        try:
            if not audit_file.is_file() or audit_file.stat().st_size == 0:
                raise AuditIntegrityError("audit trail missing or empty")
            audit_count = TamperEvidentAuditTrail(audit_file).verify()
            if audit_count <= 0:
                raise AuditIntegrityError("audit trail has no records")
            audit_valid = True
        except Exception as exc:
            audit_error = type(exc).__name__
        if connection is None:
            critical_count = -1
            audit_db_valid = False
        else:
            try:
                critical_count = int(connection.execute(CRITICAL_EVENT_SQL).fetchone()[0])
                audit_db_valid = True
            except Exception:
                critical_count = -1
                audit_db_valid = False
        safety_ok = audit_valid and audit_db_valid and critical_count == 0
        safety_reason = None
        if not audit_valid:
            safety_reason = "AUDIT_CHAIN_INVALID_OR_MISSING"
        elif not audit_db_valid:
            safety_reason = "AUDIT_EVENT_SOURCE_UNAVAILABLE"
        elif critical_count > 0:
            safety_reason = "SAFETY_BOUNDARY_EVENT_DETECTED"
        snapshot["safety"] = {
            "audit_chain_valid": audit_valid,
            "audit_record_count": audit_count,
            "audit_error_type": audit_error,
            "critical_event_count": critical_count,
            "audit_event_source_valid": audit_db_valid,
        }
        metrics.append(_metric(
            now, "safety_boundary", "audit-trail.jsonl+sqlite:audit_events", "count", "critical_events",
            max(0, critical_count),
            "audit chain exists and verifies; DB source readable; zero critical/violation/execution/order/account-read events",
            state=MonitorState.HEALTHY if safety_ok else MonitorState.BLOCKED,
            valid=audit_valid and audit_db_valid,
            reason_code=safety_reason,
        ))

        # Storage health is measured without writes or migration/maintenance calls.
        if connection is None or settings is None or settings.market_data is None:
            metrics.append(_metric(
                now, "storage_health", "sqlite:read-only PRAGMA+filesystem", "bytes", "bytes", None,
                "quick_check=ok; usage<=configured quota; free bytes > 0",
                state=MonitorState.BLOCKED, valid=False, reason_code="STORAGE_SOURCE_UNAVAILABLE",
            ))
        else:
            try:
                quota_bytes = int(settings.market_data.tick_quota_gb * (1024 ** 3))
                storage = dict(self._storage_probe(connection, db_file, quota_bytes))
                usage = int(storage["usage_bytes"])
                quota = int(storage["quota_bytes"])
                free = int(storage["free_bytes"])
                quick = str(storage["quick_check"]).lower()
                storage_ok = quick == "ok" and usage <= quota and free > 0
                storage_reason = None
                if quick != "ok":
                    storage_reason = "DATABASE_QUICK_CHECK_FAILED"
                elif usage > quota:
                    storage_reason = "STORAGE_QUOTA_EXCEEDED"
                elif free <= 0:
                    storage_reason = "DISK_SPACE_EXHAUSTED"
                snapshot["storage"] = {
                    "quick_check": quick,
                    "page_count": int(storage.get("page_count", 0)),
                    "page_size": int(storage.get("page_size", 0)),
                    "usage_bytes": usage,
                    "quota_bytes": quota,
                    "free_bytes": free,
                }
                metrics.append(_metric(
                    now, "storage_health", "sqlite:read-only PRAGMA+filesystem", "bytes", "bytes", usage,
                    "quick_check=ok; usage<=configured quota; free bytes > 0",
                    state=MonitorState.HEALTHY if storage_ok else MonitorState.BLOCKED,
                    valid=True, reason_code=storage_reason,
                ))
            except Exception as exc:
                snapshot["storage"] = {"valid": False, "error_type": type(exc).__name__}
                metrics.append(_metric(
                    now, "storage_health", "sqlite:read-only PRAGMA+filesystem", "bytes", "bytes", None,
                    "quick_check=ok; usage<=configured quota; free bytes > 0",
                    state=MonitorState.BLOCKED, valid=False, reason_code="STORAGE_PROBE_FAILED",
                ))

        if connection is not None:
            connection.close()

        snapshot["source_digests"] = {
            "config_sha256": _file_digest(config_file),
            "worker_state_sha256": _file_digest(worker_file),
            "audit_trail_sha256": _file_digest(audit_file),
            "database_observation_sha256": _json_digest({
                key: snapshot.get(key) for key in ("data", "signals", "clock_sync", "safety", "storage")
            }),
        }
        clean_snapshot = scrub_mapping(snapshot)
        return evaluate_monitoring(
            observed_at_utc=now,
            metrics=metrics,
            input_snapshot=clean_snapshot,
        )
