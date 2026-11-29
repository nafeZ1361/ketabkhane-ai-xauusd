"""Read-only operational monitoring for Phase 7 (D-048).

This module never opens a broker connection, writes to SQLite, mutates worker
state, or creates execution instructions. Unknown telemetry fails closed.
"""
from __future__ import annotations

import hashlib
import json
import shutil
import sqlite3
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any, Mapping
from urllib.parse import quote

from guardian.adapters import process_probe
from guardian.audit.trail import AuditIntegrityError, TamperEvidentAuditTrail
from guardian.config.settings import ConfigError, Settings, load_settings
from guardian.contracts.market import MarketBar, QualityStatus, Timeframe
from guardian.domain.market.quality import validate_bars
from guardian.domain.market.session import SessionCalendar
from guardian.domain.strategy import ema_cross
from guardian.observability.logging_setup import scrub_mapping

SCHEMA_VERSION = 1
DEFAULT_SYMBOL = "XAUUSD."
_REQUIRED_WORKER_KEYS = {
    "schema_version", "pid", "state", "heartbeat_utc", "restricted",
    "integrity_rid", "ipc_authenticated",
}
_BLOCKING_EVENT_MARKERS = ("critical", "violation", "execution_attempt", "order_submission", "account_financial_read", "broker_api_call", "trade_attempt")


class MonitoringError(RuntimeError):
    """Monitoring cannot produce a trustworthy report."""


def _utc(value: datetime) -> datetime:
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise MonitoringError("observation clock must be timezone-aware")
    return value.astimezone(timezone.utc)


def _parse_utc(value: Any, field: str) -> datetime:
    if type(value) is not str:
        raise ValueError(f"{field}_invalid")
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{field}_naive")
    return parsed.astimezone(timezone.utc)


def _digest(value: Any) -> str:
    raw = json.dumps(value, sort_keys=True, separators=(",", ":"), default=str, ensure_ascii=False, allow_nan=False).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def _file_digest(path: Path) -> str:
    if not path.is_file():
        return "MISSING"
    try:
        digest = hashlib.sha256()
        with path.open("rb") as handle:
            for chunk in iter(lambda: handle.read(65536), b""):
                digest.update(chunk)
        return digest.hexdigest()
    except OSError:
        return "UNREADABLE"


def _status_rank(status: str) -> int:
    return {"HEALTHY": 0, "DEGRADED": 1, "BLOCKED": 2}.get(status, 2)


@dataclass(frozen=True, slots=True)
class Alert:
    alert_id: str
    metric: str
    severity: str
    reason_code: str
    observed_at_utc: str


@dataclass(frozen=True, slots=True)
class Metric:
    name: str
    source: str
    value_type: str
    unit: str
    validity_rule: str
    state: str
    reason_code: str
    value: Mapping[str, Any]


@dataclass(frozen=True, slots=True)
class MonitoringReport:
    schema_version: int
    observed_at_utc: str
    overall_state: str
    metrics: tuple[Metric, ...]
    alerts: tuple[Alert, ...]
    input_snapshot: Mapping[str, Any]
    source_digests: Mapping[str, str]
    input_sha256: str
    report_sha256: str

    def verify_integrity(self) -> bool:
        if self.schema_version != SCHEMA_VERSION:
            return False
        try:
            if _parse_utc(self.observed_at_utc, "observed_at").isoformat() != self.observed_at_utc:
                return False
        except (TypeError, ValueError):
            return False
        metric_values = [asdict(metric) for metric in self.metrics]
        alert_values = [asdict(alert) for alert in self.alerts]
        names = [metric.name for metric in self.metrics]
        required = {
            "data_quality", "signal_health", "risk_contract", "process_liveness",
            "clock_sync", "safety_boundary", "storage_health",
        }
        if set(names) != required or len(names) != len(required):
            return False
        if any(
            metric.state not in {"HEALTHY", "DEGRADED", "BLOCKED"}
            or not all((metric.source, metric.value_type, metric.unit, metric.validity_rule, metric.reason_code))
            for metric in self.metrics
        ):
            return False
        expected_state = max((metric.state for metric in self.metrics), key=_status_rank)
        if expected_state != self.overall_state:
            return False
        expected_alerts = tuple(sorted(
            (
                _alert(metric.name, metric.state, metric.reason_code, self.observed_at_utc)
                for metric in self.metrics if metric.state != "HEALTHY"
            ),
            key=lambda alert: (alert.metric, alert.alert_id),
        ))
        if self.alerts != expected_alerts:
            return False
        input_material = {
            "observed_at_utc": self.observed_at_utc,
            "metrics": metric_values,
            "input_snapshot": self.input_snapshot,
            "source_digests": self.source_digests,
        }
        expected_input = _digest(input_material)
        report_material = {
            "schema_version": self.schema_version,
            "observed_at_utc": self.observed_at_utc,
            "overall_state": self.overall_state,
            "metrics": metric_values,
            "alerts": alert_values,
            "input_sha256": expected_input,
            "source_digests": self.source_digests,
        }
        return expected_input == self.input_sha256 and _digest(report_material) == self.report_sha256

    def to_dict(self) -> dict[str, Any]:
        return scrub_mapping(asdict(self))


def _alert(metric: str, severity: str, reason: str, observed: str) -> Alert:
    key = hashlib.sha256(f"{metric}|{reason}|{severity}".encode()).hexdigest()[:16]
    return Alert(f"mon-{key}", metric, severity, reason, observed)


def _metric(name: str, source: str, value_type: str, unit: str, rule: str,
            state: str, reason: str, value: Mapping[str, Any]) -> Metric:
    return Metric(name, source, value_type, unit, rule, state, reason, scrub_mapping(dict(value)))


def _open_readonly(path: Path) -> sqlite3.Connection:
    if not path.is_file():
        raise MonitoringError("database_missing")
    uri = "file:" + quote(str(path.resolve()).replace("\\", "/"), safe="/:") + "?mode=ro"
    conn = sqlite3.connect(uri, uri=True, timeout=2.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA query_only = ON")
    return conn


def _calendar(settings: Settings) -> SessionCalendar:
    md = settings.market_data
    if md is None:
        raise MonitoringError("market_data_config_missing")
    s = md.session
    return SessionCalendar(
        anchor=s.anchor,
        week_open_weekday=s.week_open_weekday,
        week_open_hour=s.week_open_hour,
        week_close_weekday=s.week_close_weekday,
        week_close_hour=s.week_close_hour,
        break_start_hour=s.break_start_hour,
        break_end_hour=s.break_end_hour,
    )


def _data_quality(
    conn: sqlite3.Connection, settings: Settings | None, now: datetime, symbol: str
) -> tuple[Metric, Any]:
    if settings is None or settings.market_data is None:
        return _metric(
            "data_quality", "SQLite:feed_runs+bars+strict-config", "status/count/UTC", "bars/gaps/UTC",
            "Strict market-data configuration must load before quality thresholds can be trusted",
            "BLOCKED", "market_data_config_invalid", {},
        ), {"feed": None, "bars": [], "latest_closed_utc": None}
    md = settings.market_data
    feed = conn.execute(
        "SELECT run_id,status,finished_utc,started_utc,gaps FROM feed_runs "
        "WHERE symbol=? AND lower(kind)='bars' AND timeframe='M5' "
        "ORDER BY COALESCE(finished_utc,started_utc) DESC,run_id DESC LIMIT 1",
        (symbol,),
    ).fetchone()
    rows_desc = conn.execute(
        "SELECT symbol,timeframe,time_utc,open,high,low,close,tick_volume,spread_points,real_volume "
        "FROM bars WHERE symbol=? AND timeframe='M5' AND run_id=? "
        "AND run_id NOT IN (SELECT run_id FROM feed_runs WHERE status='QUARANTINED') "
        "ORDER BY time_utc DESC LIMIT ?",
        (symbol, str(feed["run_id"]) if feed else "", 500),
    ).fetchall()
    rows = list(reversed(rows_desc))
    source = [{
        "symbol": str(row["symbol"]),
        "timeframe": str(row["timeframe"]),
        "time_utc": str(row["time_utc"]),
        "open": str(row["open"]),
        "high": str(row["high"]),
        "low": str(row["low"]),
        "close": str(row["close"]),
        "tick_volume": str(row["tick_volume"]),
        "spread_points": str(row["spread_points"]),
        "real_volume": str(row["real_volume"]),
    } for row in rows]
    if not feed:
        return _metric(
            "data_quality", "SQLite:feed_runs+bars", "status/count/UTC", "bars/gaps/UTC",
            "Latest symbol M5 feed must be completed; >=50 closed bars; session-aware gap/stale rules",
            "BLOCKED", "feed_run_missing", {"bars": len(rows)},
        ), {"feed": None, "bars": source, "latest_closed_utc": None}

    status = "HEALTHY"
    reason = "ok"
    bars: list[MarketBar] = []
    latest_closed: datetime | None = None
    gaps_value: int | None = None
    try:
        gaps_value = int(feed["gaps"])
        feed_status = str(feed["status"]).upper()
        started = _parse_utc(feed["started_utc"], "feed_started")
        finished = _parse_utc(feed["finished_utc"], "feed_finished") if feed["finished_utc"] else None
        if started > now or (finished is not None and finished > now):
            status, reason = "BLOCKED", "feed_timestamp_future"
        elif feed_status not in {"OK", "DEGRADED"} or finished is None:
            status, reason = "BLOCKED", "feed_run_not_complete"
        for row in rows:
            bars.append(MarketBar(
                symbol=row["symbol"], timeframe=Timeframe.M5,
                time_utc=_parse_utc(row["time_utc"], "bar_time"),
                open=float(row["open"]), high=float(row["high"]), low=float(row["low"]),
                close=float(row["close"]), tick_volume=int(row["tick_volume"]),
                spread_points=int(row["spread_points"]), real_volume=float(row["real_volume"]),
            ))
        if any(bar.time_utc > now for bar in bars):
            status, reason = "BLOCKED", "future_bar_timestamp"
        closed_bars = [bar for bar in bars if bar.time_utc + timedelta(minutes=5) <= now]
        latest_closed = closed_bars[-1].time_utc if closed_bars else None
        if len(closed_bars) < ema_cross.SPEC.warmup_bars:
            status, reason = "BLOCKED", "insufficient_warmup_bars"
        elif any(closed_bars[i].time_utc >= closed_bars[i + 1].time_utc for i in range(len(closed_bars) - 1)):
            status, reason = "BLOCKED", "non_monotonic_bars"
        else:
            quality = validate_bars(
                closed_bars, calendar=_calendar(settings), now_utc=now,
                gap_tolerance_bars=md.gap_tolerance_bars,
                stale_after_bars=md.stale_after_bars,
                min_bars_ratio=md.min_bars_per_day,
            )
            if quality.status in {QualityStatus.BLOCKED, QualityStatus.FAILED}:
                status, reason = "BLOCKED", "bar_quality_blocked"
            elif quality.status is QualityStatus.DEGRADED or feed_status == "DEGRADED":
                if status != "BLOCKED":
                    status, reason = "DEGRADED", "bar_quality_degraded"
    except Exception:
        status, reason = "BLOCKED", "bar_telemetry_invalid"

    try:
        gaps = int(feed["gaps"])
        if gaps < 0:
            raise ValueError("negative_gaps")
    except (TypeError, ValueError, OverflowError):
        gaps = -1
        status, reason = "BLOCKED", "feed_telemetry_invalid"
    closed_count = sum(1 for bar in bars if bar.time_utc + timedelta(minutes=5) <= now)
    value = {
        "status": status,
        "bars": closed_count,
        "latest_closed_utc": latest_closed.isoformat() if latest_closed else None,
        "feed_status": str(feed["status"]),
        "gaps": gaps,
    }
    return _metric(
        "data_quality", "SQLite:feed_runs+bars", "status/count/UTC", "bars/gaps/UTC",
        "Latest symbol M5 feed must be completed; >=50 closed bars; session-aware gap/stale rules",
        status, reason, value,
    ), {
        "feed": {
            "status": str(feed["status"]),
            "started_utc": str(feed["started_utc"]),
            "finished_utc": str(feed["finished_utc"]),
            "gaps": gaps,
        },
        "bars": source,
        "latest_closed_utc": value["latest_closed_utc"],
    }


def _signal_health(
    conn: sqlite3.Connection, now: datetime, latest_closed_bar: datetime | None, symbol: str
) -> tuple[Metric, Any]:
    run = conn.execute(
        "SELECT run_id,symbol,strategy_id,timeframe,from_utc,to_utc,bars_seen,signals,status,created_utc "
        "FROM signal_runs WHERE symbol=? AND strategy_id=? AND timeframe='M5' "
        "ORDER BY created_utc DESC,run_id DESC LIMIT 1",
        (symbol, ema_cross.SPEC.id),
    ).fetchone()
    if not run:
        return _metric(
            "signal_health", "SQLite:signal_runs+signals", "status/count/UTC", "signals/UTC",
            "Latest EMA M5 run must be OK, warm and end at latest closed bar",
            "BLOCKED", "signal_run_missing", {},
        ), None

    status, reason = "HEALTHY", "ok"
    signals: list[sqlite3.Row] = []
    bars_seen_value: int | None = None
    try:
        bars_seen_value = int(run["bars_seen"])
        expected_signals = int(run["signals"])
        start = _parse_utc(run["from_utc"], "signal_from")
        end = _parse_utc(run["to_utc"], "signal_to")
        created = _parse_utc(run["created_utc"], "signal_created")
        if latest_closed_bar is None:
            raise ValueError("latest_closed_bar_missing")
        signals = conn.execute(
            "SELECT direction,strength,reason_code,bar_time_utc FROM signals "
            "WHERE symbol=? AND timeframe='M5' AND strategy_id=? "
            "AND bar_time_utc>=? AND bar_time_utc<? ORDER BY bar_time_utc",
            (symbol, ema_cross.SPEC.id, start.isoformat(), end.isoformat()),
        ).fetchall()
        if run["status"] != "OK" or bars_seen_value < ema_cross.SPEC.warmup_bars:
            status, reason = "BLOCKED", "signal_run_invalid"
        elif end > now or created > now:
            status, reason = "BLOCKED", "signal_timestamp_future"
        elif start >= end or end != latest_closed_bar + timedelta(minutes=5):
            status, reason = "BLOCKED", "signal_window_not_latest_closed_bar"
        elif expected_signals != len(signals):
            status, reason = "BLOCKED", "signal_count_mismatch"
        else:
            for row in signals:
                direction = str(row["direction"])
                reason_code = str(row["reason_code"])
                if (direction, reason_code) not in {("LONG", "CROSS_UP"), ("SHORT", "CROSS_DOWN")}:
                    raise ValueError("signal_direction_or_reason_invalid")
                strength = Decimal(str(row["strength"]))
                if not strength.is_finite() or not Decimal(0) <= strength <= Decimal(1):
                    raise ValueError("signal_strength_invalid")
                signal_time = _parse_utc(row["bar_time_utc"], "signal_bar")
                if not start <= signal_time < end:
                    raise ValueError("signal_outside_run_window")
    except Exception:
        status, reason = "BLOCKED", "signal_telemetry_invalid"

    latest_signal = None
    if signals:
        try:
            latest_signal = _parse_utc(signals[-1]["bar_time_utc"], "signal_bar").isoformat()
        except Exception:
            latest_signal = None
    try:
        bars_seen: int | None = int(run["bars_seen"])
        if bars_seen < 0:
            raise ValueError("negative_bars_seen")
    except (TypeError, ValueError, OverflowError):
        bars_seen = None
        status, reason = "BLOCKED", "signal_telemetry_invalid"
    value = {
        "status": status,
        "signals": len(signals),
        "bars_seen": bars_seen,
        "to_utc": str(run["to_utc"]),
        "strategy_id": str(run["strategy_id"]),
        "latest_signal_utc": latest_signal,
    }
    return _metric(
        "signal_health", "SQLite:signal_runs+signals", "status/count/UTC", "signals/UTC",
        "Latest symbol EMA M5 run OK; >=50 bars; to_utc equals latest closed bar end; signal window/count/contracts agree",
        status, reason, value,
    ), {
        "run": {
            "symbol": str(run["symbol"]),
            "strategy_id": str(run["strategy_id"]),
            "timeframe": str(run["timeframe"]),
            "from_utc": str(run["from_utc"]),
            "to_utc": str(run["to_utc"]),
            "bars_seen": bars_seen,
            "signals": len(signals),
            "status": str(run["status"]),
            "created_utc": str(run["created_utc"]),
        },
        "signals": [
            {
                "direction": str(row["direction"]),
                "strength": str(row["strength"]),
                "reason_code": str(row["reason_code"]),
                "bar_time_utc": str(row["bar_time_utc"]),
            }
            for row in signals
        ],
    }


def _risk_contract(settings_path: Path) -> tuple[Metric, Any]:
    try:
        settings = load_settings(settings_path)
        r = settings.risk
        if not (0 < r.risk_percent <= 5 and 0 < r.min_effective_risk_ratio <= 1
                and r.max_spread_points >= 0 and r.require_stop_loss is True):
            raise ConfigError("risk contract outside accepted bounds")
        value = {"risk_percent": r.risk_percent, "min_effective_risk_ratio": r.min_effective_risk_ratio,
                 "max_spread_points": r.max_spread_points, "require_stop_loss": r.require_stop_loss}
        return _metric("risk_contract", "TOML:[risk]", "percent/ratio/points/boolean", "%/ratio/points",
                       "Strict settings bounds; stop loss required; no account reads",
                       "HEALTHY", "ok", value), {"risk": value}
    except Exception:
        return _metric("risk_contract", "TOML:[risk]", "percent/ratio/points/boolean", "%/ratio/points",
                       "Strict settings bounds; stop loss required; no account reads",
                       "BLOCKED", "risk_config_invalid", {}), {"risk": "invalid"}


def _worker_liveness(path: Path, now: datetime, timeout_s: int) -> tuple[Metric, Any]:
    if type(timeout_s) is not int or timeout_s <= 0:
        raise MonitoringError("heartbeat_timeout_must_be_positive")
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
        if type(raw) is not dict or set(raw) != _REQUIRED_WORKER_KEYS:
            raise ValueError("schema")
        if type(raw["schema_version"]) is not int or raw["schema_version"] != 1:
            raise ValueError("schema_version")
        pid, rid = raw["pid"], raw["integrity_rid"]
        if type(pid) is not int or pid <= 0 or type(rid) is not int or rid < 0:
            raise ValueError("pid_or_rid")
        if type(raw["restricted"]) is not bool or type(raw["ipc_authenticated"]) is not bool:
            raise ValueError("boolean")
        if raw["state"] != "RUNNING":
            raise ValueError("state")
        heartbeat = _parse_utc(raw["heartbeat_utc"], "heartbeat")
        age = (now - heartbeat).total_seconds()
        if age < 0 or age > timeout_s or not raw["restricted"] or not raw["ipc_authenticated"]:
            raise ValueError("worker_state")
        pid_alive = process_probe.process_is_alive(pid)
        if pid_alive is not True:
            raise ValueError("process_not_confirmed_alive")
        value = {
            "pid": pid, "state": "RUNNING", "heartbeat_age_seconds": age,
            "restricted": True, "integrity_rid": rid, "ipc_authenticated": True,
            "process_alive": True,
        }
        clean_worker = {
            "schema_version": 1, "pid": pid, "state": "RUNNING",
            "heartbeat_utc": heartbeat.isoformat(), "restricted": True,
            "integrity_rid": rid, "ipc_authenticated": True, "process_alive": True,
        }
        return _metric(
            "process_liveness", "worker-state-v1+read-only OS PID probe", "PID/seconds/boolean/RID",
            "pid/seconds/boolean/RID",
            "exact schema v1; PID exists; RUNNING; heartbeat within explicit timeout; restricted and authenticated",
            "HEALTHY", "ok", value,
        ), {"worker_state": clean_worker}
    except Exception:
        return _metric(
            "process_liveness", "worker-state-v1+read-only OS PID probe", "PID/seconds/boolean/RID",
            "pid/seconds/boolean/RID",
            "exact schema v1; PID exists; RUNNING; heartbeat within explicit timeout; restricted and authenticated",
            "BLOCKED", "worker_state_missing_stale_or_invalid", {},
        ), {"worker_state": "invalid"}


def _clock_sync(conn: sqlite3.Connection, now: datetime) -> tuple[Metric, Any]:
    row = conn.execute("SELECT created_utc,status,offset_ms,mad_ms,samples FROM time_sync ORDER BY created_utc DESC LIMIT 1").fetchone()
    status, reason = "BLOCKED", "time_sync_missing"
    value: dict[str, Any] = {}
    if row:
        try:
            created = _parse_utc(row["created_utc"], "time_sync_created")
            offset, mad, samples = float(row["offset_ms"]), float(row["mad_ms"]), int(row["samples"])
            if created > now or not all(map(lambda x: x == x and abs(x) != float("inf"), (offset, mad))) or mad < 0 or samples <= 0:
                raise ValueError("invalid")
            if row["status"] == "HIGH":
                status, reason = "HEALTHY", "ok"
            elif row["status"] == "LOW":
                status, reason = "DEGRADED", "low_confidence"
            else:
                status, reason = "BLOCKED", "time_sync_unknown"
            value = {"status": str(row["status"]), "offset_ms": offset, "mad_ms": mad,
                     "samples": samples, "created_utc": created.isoformat()}
        except Exception:
            status, reason = "BLOCKED", "time_sync_invalid"
    source = None if row is None else {
        "created_utc": str(row["created_utc"]),
        "status": str(row["status"]),
        "offset_ms": None if row["offset_ms"] is None else str(row["offset_ms"]),
        "mad_ms": None if row["mad_ms"] is None else str(row["mad_ms"]),
        "samples": str(row["samples"]),
    }
    return _metric("clock_sync", "SQLite:time_sync", "status/milliseconds/count/UTC", "ms/samples/UTC",
                   "Latest well-formed non-future HIGH is healthy; LOW degraded; missing/unknown blocks",
                   status, reason, value), source


def _safety_boundary(conn: sqlite3.Connection, audit_path: Path) -> tuple[Metric, Any]:
    try:
        count = TamperEvidentAuditTrail(audit_path).verify()
        if count <= 0:
            raise AuditIntegrityError("empty")
        rows = conn.execute(
            "SELECT event_type,severity,message,payload FROM audit_events ORDER BY id"
        ).fetchall()

        def is_blocking(row: sqlite3.Row) -> bool:
            material = " ".join(
                str(row[key] or "") for key in ("event_type", "severity", "message", "payload")
            ).casefold()
            return any(marker in material for marker in _BLOCKING_EVENT_MARKERS)

        bad = any(is_blocking(row) for row in rows)
        state, reason = ("BLOCKED", "safety_event_detected") if bad else ("HEALTHY", "ok")
        val = {"audit_records": count, "database_events": len(rows), "violations": int(bad)}
        return _metric(
            "safety_boundary", "JSONL-hash-chain+SQLite:audit_events", "boolean/count", "records/events",
            "Audit chain exists and verifies; critical/violation/execution/order/account-read events block",
            state, reason, val,
        ), {
            "chain_verified": True,
            "audit_records": count,
            "event_count": len(rows),
            "blocking_events": sum(1 for row in rows if is_blocking(row)),
            "events": [
                {
                    "event_type": str(row["event_type"]),
                    "severity": str(row["severity"]),
                    "blocking": is_blocking(row),
                }
                for row in rows
            ],
            "event_digest": _digest([
                {
                    "event_type": str(row["event_type"]),
                    "severity": str(row["severity"]),
                    "message": str(row["message"] or ""),
                    "payload": str(row["payload"] or ""),
                }
                for row in rows
            ]),
        }
    except Exception:
        return _metric(
            "safety_boundary", "JSONL-hash-chain+SQLite:audit_events", "boolean/count", "records/events",
            "Audit chain exists and verifies; critical/violation/execution/order/account-read events block",
            "BLOCKED", "audit_missing_invalid_or_violation", {},
        ), {"audit": "invalid"}


def _storage_health(conn: sqlite3.Connection, db_path: Path, quota_bytes: int) -> tuple[Metric, Any]:
    try:
        check = str(conn.execute("PRAGMA quick_check").fetchone()[0])
        page_count = int(conn.execute("PRAGMA page_count").fetchone()[0])
        page_size = int(conn.execute("PRAGMA page_size").fetchone()[0])
        sizes = {suffix or "db": (db_path.stat().st_size if suffix == "" else
                 (Path(str(db_path) + suffix).stat().st_size if Path(str(db_path) + suffix).exists() else 0))
                 for suffix in ("", "-wal", "-shm")}
        usage = sum(sizes.values())
        free = shutil.disk_usage(db_path.parent).free
        if check != "ok" or usage > quota_bytes or free <= 0:
            state, reason = "BLOCKED", "storage_integrity_quota_or_space"
        else:
            state, reason = "HEALTHY", "ok"
        value = {"quick_check": check, "page_count": page_count, "page_size": page_size,
                 "db_bytes": sizes["db"], "wal_bytes": sizes["-wal"], "shm_bytes": sizes["-shm"],
                 "usage_bytes": usage, "quota_bytes": quota_bytes, "free_bytes": free}
        return _metric("storage_health", "SQLite-read-only+filesystem", "status/bytes/count", "bytes/pages",
                       "quick_check=ok; usage within configured quota; free bytes positive",
                       state, reason, value), {"storage": value}
    except Exception:
        return _metric("storage_health", "SQLite-read-only+filesystem", "status/bytes/count", "bytes/pages",
                       "quick_check=ok; usage within configured quota; free bytes positive",
                       "BLOCKED", "storage_probe_failed", {}), {"storage": "invalid"}


def run_monitoring(
    *,
    db_path: str | Path,
    settings_path: str | Path,
    worker_state_path: str | Path,
    audit_path: str | Path,
    heartbeat_timeout_s: int,
    observed_at_utc: datetime,
    symbol: str = DEFAULT_SYMBOL,
) -> MonitoringReport:
    """Produce one deterministic monitoring report from read-only sources."""
    now = _utc(observed_at_utc)
    observed = now.isoformat()
    db = Path(db_path)
    config = Path(settings_path)
    worker = Path(worker_state_path)
    audit = Path(audit_path)
    if type(heartbeat_timeout_s) is not int or heartbeat_timeout_s <= 0:
        raise MonitoringError("heartbeat_timeout_must_be_positive")
    if not isinstance(symbol, str) or not symbol.strip():
        raise MonitoringError("symbol_invalid")
    try:
        settings = load_settings(config)
        quota = int((settings.market_data.tick_quota_gb if settings.market_data else 0) * 1_000_000_000)
        if quota <= 0:
            settings = None
            quota = 0
    except Exception:
        # Preserve a seven-metric fail-closed report even when configuration is unreadable.
        settings = None
        quota = 0
    conn = _open_readonly(db)
    try:
        metrics: list[Metric] = []
        snapshots: dict[str, Any] = {}
        source_digests: dict[str, str] = {}

        dq, snapshot = _data_quality(conn, settings, now, symbol)
        metrics.append(dq)
        snapshots["data_quality"] = snapshot
        source_digests["data_quality"] = _digest(snapshot)

        latest_closed_bar = None
        try:
            raw = snapshot.get("latest_closed_utc")
            latest_closed_bar = _parse_utc(raw, "latest_closed_bar") if raw else None
        except Exception:
            latest_closed_bar = None

        sh, snapshot = _signal_health(conn, now, latest_closed_bar, symbol)
        metrics.append(sh)
        snapshots["signal_health"] = snapshot
        source_digests["signal_health"] = _digest(snapshot)

        rc, snapshot = _risk_contract(config)
        metrics.append(rc)
        snapshots["risk_contract"] = snapshot
        source_digests["risk_contract"] = _digest(snapshot)

        pl, snapshot = _worker_liveness(worker, now, heartbeat_timeout_s)
        metrics.append(pl)
        snapshots["process_liveness"] = snapshot
        source_digests["process_liveness"] = _digest(snapshot)

        cs, snapshot = _clock_sync(conn, now)
        metrics.append(cs)
        snapshots["clock_sync"] = snapshot
        source_digests["clock_sync"] = _digest(snapshot)

        sb, snapshot = _safety_boundary(conn, audit)
        metrics.append(sb)
        snapshots["safety_boundary"] = snapshot
        source_digests["safety_boundary"] = _digest(snapshot)

        st, snapshot = _storage_health(conn, db, quota)
        metrics.append(st)
        snapshots["storage_health"] = snapshot
        source_digests["storage_health"] = _digest(snapshot)

        source_digests.update({
            "config_file": _file_digest(config),
            "worker_state_file": _file_digest(worker),
            "audit_trail_file": _file_digest(audit),
            "database_observation": _digest(snapshots),
        })
        overall = max((metric.state for metric in metrics), key=_status_rank)
        alert_map = {
            alert.alert_id: alert
            for alert in (
                _alert(metric.name, metric.state, metric.reason_code, observed)
                for metric in metrics if metric.state != "HEALTHY"
            )
        }
        alerts = tuple(sorted(alert_map.values(), key=lambda alert: (alert.metric, alert.alert_id)))
        safe_snapshot = scrub_mapping({
            "observed_at_utc": observed,
            "symbol": symbol,
            "timeframe": "M5",
            "heartbeat_timeout_seconds": heartbeat_timeout_s,
            "sources": snapshots,
        })
        metric_values = [asdict(metric) for metric in metrics]
        alert_values = [asdict(alert) for alert in alerts]
        input_sha = _digest({
            "observed_at_utc": observed,
            "metrics": metric_values,
            "input_snapshot": safe_snapshot,
            "source_digests": source_digests,
        })
        report_sha = _digest({
            "schema_version": SCHEMA_VERSION,
            "observed_at_utc": observed,
            "overall_state": overall,
            "metrics": metric_values,
            "alerts": alert_values,
            "input_sha256": input_sha,
            "source_digests": source_digests,
        })
        report = MonitoringReport(
            SCHEMA_VERSION, observed, overall, tuple(metrics), alerts,
            safe_snapshot, source_digests, input_sha, report_sha,
        )
        if not report.verify_integrity():
            raise MonitoringError("report_integrity_verification_failed")
        return report
    finally:
        conn.close()


def parse_observation_time(value: str | None) -> datetime:
    """Parse caller-supplied replay clock; absence uses one current UTC instant."""
    if value is None:
        return datetime.now(timezone.utc)
    return _parse_utc(value, "observed_at")
