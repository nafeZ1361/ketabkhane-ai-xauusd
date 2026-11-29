"""Pure, deterministic monitoring contracts and alert evaluation.

No filesystem, SQLite, process, broker, network, or account access belongs here.
All source observations are collected by the application layer and passed in.
"""

from __future__ import annotations

import hashlib
import json
import math
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal
from enum import Enum
from typing import Any, Mapping, Sequence

from guardian.observability.logging_setup import scrub_mapping


REQUIRED_METRICS = frozenset({
    "data_quality",
    "signal_health",
    "risk_contract",
    "process_liveness",
    "clock_sync",
    "safety_boundary",
    "storage_health",
})
VALUE_TYPES = frozenset({
    "status", "count", "seconds", "bytes", "percent", "ratio",
    "boolean", "timestamp", "points",
})


class MonitoringError(ValueError):
    """Raised when the monitoring observation contract itself is malformed."""


class MonitorState(str, Enum):
    HEALTHY = "HEALTHY"
    DEGRADED = "DEGRADED"
    BLOCKED = "BLOCKED"


class AlertSeverity(str, Enum):
    WARNING = "WARNING"
    CRITICAL = "CRITICAL"


@dataclass(frozen=True, slots=True)
class MetricObservation:
    name: str
    source: str
    value_type: str
    unit: str
    value: str | int | float | bool | None
    validity_rule: str
    valid: bool
    state: MonitorState
    reason_code: str | None
    sampled_at_utc: datetime

    def as_dict(self) -> dict[str, object]:
        value: object = self.value
        if isinstance(value, Decimal):
            value = format(value, "f")
        elif isinstance(value, datetime):
            value = value.astimezone(timezone.utc).isoformat()
        return {
            "name": self.name,
            "source": self.source,
            "value_type": self.value_type,
            "unit": self.unit,
            "value": value,
            "validity_rule": self.validity_rule,
            "valid": self.valid,
            "state": self.state.value,
            "reason_code": self.reason_code,
            "sampled_at_utc": self.sampled_at_utc.astimezone(timezone.utc).isoformat(),
        }


@dataclass(frozen=True, slots=True)
class MonitorAlert:
    alert_id: str
    metric: str
    severity: AlertSeverity
    reason_code: str
    created_at_utc: datetime

    def as_dict(self) -> dict[str, str]:
        return {
            "alert_id": self.alert_id,
            "metric": self.metric,
            "severity": self.severity.value,
            "reason_code": self.reason_code,
            "created_at_utc": self.created_at_utc.astimezone(timezone.utc).isoformat(),
        }


@dataclass(frozen=True, slots=True)
class MonitoringReport:
    observed_at_utc: datetime
    state: MonitorState
    metrics: tuple[MetricObservation, ...]
    alerts: tuple[MonitorAlert, ...]
    input_snapshot: Mapping[str, Any]
    input_sha256: str
    report_sha256: str

    def as_dict(self) -> dict[str, object]:
        payload = {
            "schema": "guardian-monitoring-report/v1",
            "clock_authority": "one caller-injected UTC observed_at_utc; all alert timestamps use this value",
            "observed_at_utc": self.observed_at_utc.astimezone(timezone.utc).isoformat(),
            "state": self.state.value,
            "metrics": [metric.as_dict() for metric in self.metrics],
            "alerts": [alert.as_dict() for alert in self.alerts],
            "input_snapshot": dict(self.input_snapshot),
            "input_sha256": self.input_sha256,
            "report_sha256": self.report_sha256,
        }
        return scrub_mapping(payload)


def _canonical(payload: Mapping[str, Any]) -> bytes:
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf-8")


def _aware_utc(value: datetime, name: str) -> datetime:
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise MonitoringError(f"{name} must be timezone-aware")
    return value.astimezone(timezone.utc)


def _value_is_valid(metric: MetricObservation) -> bool:
    value = metric.value
    if value is None:
        return not metric.valid
    if metric.value_type == "status":
        return isinstance(value, str) and bool(value.strip())
    if metric.value_type == "boolean":
        return isinstance(value, bool)
    if metric.value_type == "timestamp":
        if not isinstance(value, str):
            return False
        try:
            stamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            return False
        return stamp.tzinfo is not None and stamp.utcoffset() is not None
    if metric.value_type in {"count", "bytes"}:
        return isinstance(value, int) and not isinstance(value, bool) and value >= 0
    if metric.value_type in {"seconds", "percent", "ratio", "points"}:
        if isinstance(value, bool) or not isinstance(value, (int, float, Decimal)):
            return False
        try:
            return math.isfinite(float(value)) and float(value) >= 0
        except (TypeError, ValueError, OverflowError):
            return False
    return False


def _alert_id(metric: str, reason: str, severity: AlertSeverity) -> str:
    material = f"{metric}|{reason}|{severity.value}".encode("utf-8")
    return hashlib.sha256(material).hexdigest()[:24]


def evaluate_monitoring(
    *,
    observed_at_utc: datetime,
    metrics: Sequence[MetricObservation],
    input_snapshot: Mapping[str, Any],
) -> MonitoringReport:
    """Evaluate a complete, typed telemetry set deterministically.

    Unknown, missing, duplicate, malformed or contradictory observations block.
    No wall clock is read here; the caller supplies the single clock authority.
    """
    observed = _aware_utc(observed_at_utc, "observed_at_utc")
    if not isinstance(metrics, Sequence) or isinstance(metrics, (str, bytes)):
        raise MonitoringError("metrics must be a sequence")
    if not isinstance(input_snapshot, Mapping):
        raise MonitoringError("input_snapshot must be a mapping")

    ordered = sorted(metrics, key=lambda item: getattr(item, "name", ""))
    seen: set[str] = set()
    alerts: dict[tuple[str, str, str], MonitorAlert] = {}
    states: list[MonitorState] = []
    contract_problems: list[str] = []

    for metric in ordered:
        if not isinstance(metric, MetricObservation):
            contract_problems.append("INVALID_METRIC_OBJECT")
            continue
        if metric.name in seen:
            contract_problems.append("DUPLICATE_METRIC")
            continue
        seen.add(metric.name)

        problem: str | None = None
        if metric.name not in REQUIRED_METRICS:
            problem = "UNKNOWN_METRIC"
        elif not metric.source.strip() or not metric.unit.strip() or not metric.validity_rule.strip():
            problem = "INCOMPLETE_METRIC_CONTRACT"
        elif metric.value_type not in VALUE_TYPES:
            problem = "UNKNOWN_VALUE_TYPE"
        elif not isinstance(metric.valid, bool):
            problem = "INVALID_VALIDITY_FLAG"
        elif not isinstance(metric.state, MonitorState):
            problem = "INVALID_METRIC_STATE"
        elif not _value_is_valid(metric):
            problem = "MALFORMED_METRIC_VALUE"
        else:
            try:
                sampled = _aware_utc(metric.sampled_at_utc, f"{metric.name}.sampled_at_utc")
            except MonitoringError:
                problem = "INVALID_SAMPLE_TIMESTAMP"
            else:
                if sampled != observed:
                    problem = "CLOCK_AUTHORITY_MISMATCH"
                elif sampled > observed:
                    problem = "FUTURE_SAMPLE"
        if problem is None and not metric.valid:
            problem = metric.reason_code or "INVALID_SOURCE_DATA"
        if problem is None and metric.state is MonitorState.HEALTHY and metric.reason_code:
            problem = "CONTRADICTORY_HEALTHY_REASON"
        if problem is None and metric.state is not MonitorState.HEALTHY and not metric.reason_code:
            problem = "MISSING_REASON_CODE"

        if problem:
            states.append(MonitorState.BLOCKED)
            severity = AlertSeverity.CRITICAL
            key = (metric.name, problem, severity.value)
            alerts[key] = MonitorAlert(
                alert_id=_alert_id(metric.name, problem, severity),
                metric=metric.name,
                severity=severity,
                reason_code=problem,
                created_at_utc=observed,
            )
            continue

        states.append(metric.state)
        if metric.state is not MonitorState.HEALTHY:
            severity = AlertSeverity.CRITICAL if metric.state is MonitorState.BLOCKED else AlertSeverity.WARNING
            reason = metric.reason_code or metric.state.value
            key = (metric.name, reason, severity.value)
            alerts[key] = MonitorAlert(
                alert_id=_alert_id(metric.name, reason, severity),
                metric=metric.name,
                severity=severity,
                reason_code=reason,
                created_at_utc=observed,
            )

    missing = REQUIRED_METRICS - seen
    if missing:
        contract_problems.append("MISSING_REQUIRED_METRIC")
        for name in sorted(missing):
            severity = AlertSeverity.CRITICAL
            key = (name, "MISSING_REQUIRED_METRIC", severity.value)
            alerts[key] = MonitorAlert(
                alert_id=_alert_id(name, "MISSING_REQUIRED_METRIC", severity),
                metric=name,
                severity=severity,
                reason_code="MISSING_REQUIRED_METRIC",
                created_at_utc=observed,
            )
        states.append(MonitorState.BLOCKED)

    if contract_problems:
        severity = AlertSeverity.CRITICAL
        for problem in sorted(set(contract_problems)):
            key = ("monitoring_contract", problem, severity.value)
            alerts[key] = MonitorAlert(
                alert_id=_alert_id("monitoring_contract", problem, severity),
                metric="monitoring_contract",
                severity=severity,
                reason_code=problem,
                created_at_utc=observed,
            )
        states.append(MonitorState.BLOCKED)

    if MonitorState.BLOCKED in states:
        overall = MonitorState.BLOCKED
    elif MonitorState.DEGRADED in states:
        overall = MonitorState.DEGRADED
    else:
        overall = MonitorState.HEALTHY

    clean_metrics = tuple(metric for metric in ordered if isinstance(metric, MetricObservation))
    clean_snapshot = scrub_mapping(dict(input_snapshot))
    metric_payload = [metric.as_dict() for metric in clean_metrics]
    input_payload = {
        "observed_at_utc": observed.isoformat(),
        "metrics": metric_payload,
        "input_snapshot": clean_snapshot,
    }
    input_digest = hashlib.sha256(_canonical(input_payload)).hexdigest()
    alert_values = tuple(sorted(alerts.values(), key=lambda alert: (alert.metric, alert.reason_code, alert.alert_id)))
    report_payload = {
        "state": overall.value,
        "input_sha256": input_digest,
        "alerts": [alert.as_dict() for alert in alert_values],
    }
    report_digest = hashlib.sha256(_canonical(report_payload)).hexdigest()
    return MonitoringReport(
        observed_at_utc=observed,
        state=overall,
        metrics=clean_metrics,
        alerts=alert_values,
        input_snapshot=clean_snapshot,
        input_sha256=input_digest,
        report_sha256=report_digest,
    )
