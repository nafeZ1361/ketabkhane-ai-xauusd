"""Fail-closed composition of accepted Guardian research and safety contracts.

Phase 8 only coordinates already accepted components. It has no broker,
account, order, network, or execution capability. RESEARCH_READY is not
permission to trade and does not activate DEMO/LIVE.
"""
from __future__ import annotations

import hashlib
import json
import os
import platform
import re
import sys
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Mapping, Sequence

from guardian.contracts.firewall import (
    FIREWALL_SCHEMA_VERSION,
    FirewallRequest,
)
from guardian.contracts.market import MarketBar
from guardian.contracts.schemas import SCHEMA_VERSION
from guardian.domain.backtest import BacktestError, BacktestSpec, run_backtest
from guardian.firewall.kill_switch import KillSwitchState, KillSwitchStore
from guardian.firewall.policy import PolicyContext, authorize_request
from guardian.monitoring import MonitoringReport, SCHEMA_VERSION as MONITORING_SCHEMA_VERSION

INTEGRATION_SCHEMA_VERSION = 2
CONFIG_SCHEMA_VERSION = 1
EXPECTED_COMPONENT_VERSIONS = {
    "guardian": SCHEMA_VERSION,
    "config": CONFIG_SCHEMA_VERSION,
    "firewall": FIREWALL_SCHEMA_VERSION,
    "monitoring": MONITORING_SCHEMA_VERSION,
    "integration": INTEGRATION_SCHEMA_VERSION,
}
_REVISION = re.compile(r"^[0-9a-f]{40}$")
_SHA256 = re.compile(r"^[0-9a-f]{64}$")


class IntegrationError(RuntimeError):
    """Integration evidence is invalid, conflicting, or cannot be persisted safely."""


def _canonical_bytes(value: Mapping[str, Any]) -> bytes:
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
    ).encode("utf-8")


def _sha256(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


@dataclass(frozen=True, slots=True)
class IntegrationRequest:
    bars: Sequence[MarketBar]
    backtest_spec: BacktestSpec
    monitoring_report: MonitoringReport
    firewall_request: FirewallRequest
    policy_context: PolicyContext
    kill_switch_store: KillSwitchStore
    expected_kill_switch_generation: int
    software_revision: str
    component_versions: Mapping[str, int]
    observed_at_utc: datetime
    monitoring_max_age_seconds: int


@dataclass(frozen=True, slots=True)
class IntegrationResult:
    schema_version: int
    state: str
    reason_codes: tuple[str, ...]
    integration_id: str
    input_sha256: str
    report_sha256: str
    software_revision: str | None
    component_versions: Mapping[str, int]
    runtime_provenance: Mapping[str, str]
    observed_at_utc: str | None
    backtest: Mapping[str, Any] | None
    backtest_spec: Mapping[str, Any] | None
    monitoring_input_sha256: str | None
    monitoring_report_sha256: str | None
    monitoring_source_digests: Mapping[str, str]
    firewall_request: Mapping[str, Any] | None
    firewall_reason_code: str | None
    kill_switch_version: int | None
    kill_switch_state: str | None
    kill_switch_generation: int | None
    kill_switch_updated_at_utc: str | None

    def _material(self) -> dict[str, Any]:
        return {
            "schema_version": self.schema_version,
            "state": self.state,
            "reason_codes": list(self.reason_codes),
            "integration_id": self.integration_id,
            "input_sha256": self.input_sha256,
            "software_revision": self.software_revision,
            "component_versions": dict(self.component_versions),
            "runtime_provenance": dict(self.runtime_provenance),
            "observed_at_utc": self.observed_at_utc,
            "backtest": self.backtest,
            "backtest_spec": self.backtest_spec,
            "monitoring_input_sha256": self.monitoring_input_sha256,
            "monitoring_report_sha256": self.monitoring_report_sha256,
            "monitoring_source_digests": dict(self.monitoring_source_digests),
            "firewall_request": self.firewall_request,
            "firewall_reason_code": self.firewall_reason_code,
            "kill_switch_version": self.kill_switch_version,
            "kill_switch_state": self.kill_switch_state,
            "kill_switch_generation": self.kill_switch_generation,
            "kill_switch_updated_at_utc": self.kill_switch_updated_at_utc,
        }

    def verify_integrity(self) -> bool:
        try:
            if type(self.schema_version) is not int or self.schema_version != INTEGRATION_SCHEMA_VERSION:
                return False
            if type(self.state) is not str or self.state not in {"RESEARCH_READY", "BLOCKED"}:
                return False
            if type(self.reason_codes) is not tuple or any(type(x) is not str for x in self.reason_codes):
                return False
            if type(self.input_sha256) is not str or not _SHA256.fullmatch(self.input_sha256):
                return False
            if type(self.report_sha256) is not str or not _SHA256.fullmatch(self.report_sha256):
                return False
            if type(self.integration_id) is not str or self.integration_id != self.input_sha256[:24]:
                return False

            if self.state == "RESEARCH_READY":
                required_spec = {
                    "symbol", "strategy_id", "strategy_version", "timeframe", "point_size",
                    "slippage_points", "commission_per_round_trip", "fill_convention",
                    "spread_source", "position_model", "commission_model", "terminal_handling",
                }
                if (
                    self.reason_codes
                    or type(self.software_revision) is not str or not _REVISION.fullmatch(self.software_revision)
                    or type(self.component_versions) is not dict or self.component_versions != EXPECTED_COMPONENT_VERSIONS
                    or type(self.backtest) is not dict or type(self.backtest_spec) is not dict
                    or set(self.backtest_spec) != required_spec
                    or set(self.backtest) != {
                        "symbol", "strategy", "timeframe", "bars_seen", "signals_seen",
                        "trade_count", "wins", "losses", "breakeven", "win_rate",
                        "input_sha256", "content_sha256", "units_notice",
                    }
                    or type(self.monitoring_input_sha256) is not str
                    or not _SHA256.fullmatch(self.monitoring_input_sha256)
                    or type(self.monitoring_report_sha256) is not str
                    or not _SHA256.fullmatch(self.monitoring_report_sha256)
                    or type(self.monitoring_source_digests) is not dict
                    or not self.monitoring_source_digests
                    or any(type(value) is not str or not _SHA256.fullmatch(value) for value in self.monitoring_source_digests.values())
                    or type(self.runtime_provenance) is not dict
                    or set(self.runtime_provenance) != {"python_implementation", "python_version", "operating_system", "architecture"}
                    or not all(type(value) is str and value for value in self.runtime_provenance.values())
                    or type(self.firewall_request) is not dict
                    or self.firewall_reason_code != "POLICY_STATUS_ONLY"
                    or self.kill_switch_version != 1 or self.kill_switch_state != "CLEAR"
                    or type(self.kill_switch_generation) is not int or self.kill_switch_generation < 1
                    or type(self.kill_switch_updated_at_utc) is not str
                    or type(self.observed_at_utc) is not str
                ):
                    return False
                if not _SHA256.fullmatch(self.backtest.get("input_sha256", "")):
                    return False
                if not _SHA256.fullmatch(self.backtest.get("content_sha256", "")):
                    return False
            else:
                if (
                    len(self.reason_codes) != 1 or self.backtest is not None or self.backtest_spec is not None
                    or self.monitoring_input_sha256 is not None or self.monitoring_report_sha256 is not None or self.monitoring_source_digests
                    or self.firewall_request is not None or self.kill_switch_version is not None
                    or self.kill_switch_state is not None or self.kill_switch_generation is not None
                    or self.kill_switch_updated_at_utc is not None or self.firewall_reason_code is not None
                    or self.software_revision is not None or self.component_versions
                    or self.runtime_provenance or self.observed_at_utc is not None
                ):
                    return False

            return _sha256(_canonical_bytes(self._material())) == self.report_sha256
        except Exception:
            return False

    def to_dict(self) -> dict[str, Any]:
        value = self._material()
        value["report_sha256"] = self.report_sha256
        return value


def _blocked(reason: str) -> IntegrationResult:
    material = {
        "schema_version": INTEGRATION_SCHEMA_VERSION,
        "state": "BLOCKED",
        "reason_codes": [reason],
        "integration_id": _sha256(reason.encode("utf-8"))[:24],
        "input_sha256": _sha256(reason.encode("utf-8")),
        "software_revision": None,
        "component_versions": {},
        "runtime_provenance": {},
        "observed_at_utc": None,
        "backtest": None,
        "backtest_spec": None,
        "monitoring_input_sha256": None,
        "monitoring_report_sha256": None,
        "monitoring_source_digests": {},
        "firewall_request": None,
        "firewall_reason_code": None,
        "kill_switch_version": None,
        "kill_switch_state": None,
        "kill_switch_generation": None,
        "kill_switch_updated_at_utc": None,
    }
    return IntegrationResult(
        schema_version=INTEGRATION_SCHEMA_VERSION,
        state="BLOCKED",
        reason_codes=(reason,),
        integration_id=material["integration_id"],
        input_sha256=material["input_sha256"],
        report_sha256=_sha256(_canonical_bytes(material)),
        software_revision=None,
        component_versions={},
        runtime_provenance={},
        observed_at_utc=None,
        backtest=None,
        backtest_spec=None,
        monitoring_input_sha256=None,
        monitoring_report_sha256=None,
        monitoring_source_digests={},
        firewall_request=None,
        firewall_reason_code=None,
        kill_switch_version=None,
        kill_switch_state=None,
        kill_switch_generation=None,
        kill_switch_updated_at_utc=None,
    )


def run_integration(request: IntegrationRequest) -> IntegrationResult:
    """Compose a verified research result; every invalid or ambiguous input blocks."""
    if type(request) is not IntegrationRequest:
        return _blocked("INTEGRATION_INPUT_INVALID")

    try:
        versions = dict(request.component_versions)
        if set(versions) != set(EXPECTED_COMPONENT_VERSIONS):
            return _blocked("COMPONENT_VERSION_SET_INVALID")
        for key, expected in EXPECTED_COMPONENT_VERSIONS.items():
            value = versions[key]
            if type(value) is not int or value != expected:
                return _blocked("COMPONENT_VERSION_MISMATCH")

        if type(request.software_revision) is not str or not _REVISION.fullmatch(request.software_revision):
            return _blocked("SOFTWARE_REVISION_INVALID")
        if type(request.backtest_spec) is not BacktestSpec:
            return _blocked("BACKTEST_SPEC_INVALID")
        if not isinstance(request.bars, Sequence) or isinstance(request.bars, (str, bytes)):
            return _blocked("HISTORICAL_BARS_INVALID")
        for bar in request.bars:
            if (
                type(bar) is not MarketBar
                or type(bar.schema_version) is not int
                or bar.schema_version != SCHEMA_VERSION
            ):
                return _blocked("HISTORICAL_BAR_SCHEMA_MISMATCH")

        if type(request.observed_at_utc) is not datetime or request.observed_at_utc.tzinfo is None or request.observed_at_utc.utcoffset() is None:
            return _blocked("INTEGRATION_CLOCK_INVALID")
        if type(request.monitoring_max_age_seconds) is not int or request.monitoring_max_age_seconds <= 0:
            return _blocked("MONITORING_MAX_AGE_INVALID")
        observed_utc = request.observed_at_utc.astimezone(timezone.utc)
        if not request.bars:
            return _blocked("HISTORICAL_BARS_EMPTY")
        for bar in request.bars:
            if type(bar) is not MarketBar:
                return _blocked("HISTORICAL_BAR_INVALID")
            if type(bar.schema_version) is not int or bar.schema_version != SCHEMA_VERSION:
                return _blocked("HISTORICAL_BAR_SCHEMA_MISMATCH")
            if bar.symbol != request.backtest_spec.symbol or bar.timeframe != request.backtest_spec.timeframe:
                return _blocked("HISTORICAL_BAR_CONTRACT_MISMATCH")
            if type(bar.time_utc) is not datetime or bar.time_utc.tzinfo is None or bar.time_utc.utcoffset() is None:
                return _blocked("HISTORICAL_BAR_TIME_INVALID")
            if bar.time_utc.astimezone(timezone.utc) + timedelta(minutes=request.backtest_spec.timeframe.minutes) > observed_utc:
                return _blocked("HISTORICAL_BAR_NOT_CLOSED")
        if type(request.monitoring_report) is not MonitoringReport:
            return _blocked("MONITORING_REPORT_INVALID")
        if not request.monitoring_report.verify_integrity():
            return _blocked("MONITORING_REPORT_INTEGRITY_FAILED")
        snapshot = request.monitoring_report.input_snapshot
        if (
            not isinstance(snapshot, Mapping)
            or snapshot.get("symbol") != request.backtest_spec.symbol
            or snapshot.get("timeframe") != request.backtest_spec.timeframe.value
        ):
            return _blocked("MONITORING_SCOPE_MISMATCH")
        try:
            monitor_time = datetime.fromisoformat(request.monitoring_report.observed_at_utc.replace("Z", "+00:00"))
            if monitor_time.tzinfo is None or monitor_time.utcoffset() is None:
                return _blocked("MONITORING_REPORT_TIME_INVALID")
            age_seconds = (request.observed_at_utc.astimezone(timezone.utc) - monitor_time.astimezone(timezone.utc)).total_seconds()
            if age_seconds < 0 or age_seconds > request.monitoring_max_age_seconds:
                return _blocked("MONITORING_REPORT_STALE")
        except (TypeError, ValueError, OverflowError):
            return _blocked("MONITORING_REPORT_TIME_INVALID")
        if request.monitoring_report.overall_state != "HEALTHY":
            return _blocked("MONITORING_NOT_HEALTHY")
        snapshot = request.monitoring_report.input_snapshot
        if (
            not isinstance(snapshot, Mapping)
            or snapshot.get("symbol") != request.backtest_spec.symbol
            or snapshot.get("timeframe") != request.backtest_spec.timeframe.value
        ):
            return _blocked("MONITORING_CONTEXT_MISMATCH")

        if type(request.kill_switch_store) is not KillSwitchStore:
            return _blocked("KILL_SWITCH_STORE_INVALID")
        try:
            ks = request.kill_switch_store.read()
        except Exception:
            return _blocked("KILL_SWITCH_STORE_READ_FAILED")
        if type(ks) is not KillSwitchState:
            return _blocked("KILL_SWITCH_STATE_INVALID")
        if (
            type(ks.version) is not int or ks.version != 1
            or type(ks.generation) is not int or ks.generation < 1
            or type(ks.state) is not str or ks.state not in {"ACTIVE", "CLEAR"}
            or type(ks.updated_at_utc) is not str
        ):
            return _blocked("KILL_SWITCH_STATE_INVALID")
        try:
            stamp = datetime.fromisoformat(ks.updated_at_utc.replace("Z", "+00:00"))
            if stamp.tzinfo is None or stamp.utcoffset() is None:
                return _blocked("KILL_SWITCH_STATE_INVALID")
        except (TypeError, ValueError):
            return _blocked("KILL_SWITCH_STATE_INVALID")
        # ACTIVE is the dominant deny condition, even when the caller's
        # expected generation is stale relative to the activated store.
        if ks.state != "CLEAR":
            return _blocked("KILL_SWITCH_ACTIVE")
        if type(request.expected_kill_switch_generation) is not int or request.expected_kill_switch_generation < 1:
            return _blocked("KILL_SWITCH_GENERATION_INVALID")
        if ks.generation != request.expected_kill_switch_generation:
            return _blocked("KILL_SWITCH_GENERATION_MISMATCH")

        if type(request.firewall_request) is not FirewallRequest or type(request.policy_context) is not PolicyContext:
            return _blocked("FIREWALL_STATUS_INPUT_INVALID")
        firewall = request.firewall_request
        if firewall.message_type != "POLICY_STATUS" or dict(firewall.payload):
            return _blocked("FIREWALL_STATUS_INPUT_INVALID")
        if type(firewall.issued_at_utc) is not datetime or firewall.issued_at_utc.tzinfo is None or firewall.issued_at_utc.utcoffset() is None:
            return _blocked("FIREWALL_STATUS_INPUT_INVALID")
        firewall_age = (observed_utc - firewall.issued_at_utc.astimezone(timezone.utc)).total_seconds()
        if firewall_age < 0 or firewall_age > request.monitoring_max_age_seconds:
            return _blocked("FIREWALL_STATUS_REQUEST_STALE")
        decision = authorize_request(firewall, context=request.policy_context)
        if not decision.allowed or decision.reason_code != "POLICY_STATUS_ONLY":
            return _blocked("FIREWALL_STATUS_POLICY_DENIED")

        backtest = run_backtest(request.bars, request.backtest_spec)
        # The store, not a caller-supplied state object, is authoritative. Re-read
        # after the potentially long backtest so a concurrent activation or
        # recovery cannot yield a stale RESEARCH_READY envelope.
        try:
            latest_ks = request.kill_switch_store.read()
        except Exception:
            return _blocked("KILL_SWITCH_STORE_READ_FAILED")
        if type(latest_ks) is not KillSwitchState or latest_ks != ks or latest_ks.active:
            return _blocked("KILL_SWITCH_STATE_CHANGED_DURING_INTEGRATION")
        observed = request.observed_at_utc.astimezone(timezone.utc).isoformat()
        runtime = {
            "python_implementation": sys.implementation.name,
            "python_version": platform.python_version(),
            "operating_system": platform.system(),
            "architecture": platform.machine() or platform.architecture()[0] or "unknown",
        }
        monitoring_digests = dict(request.monitoring_report.source_digests)
        monitoring_input_sha = request.monitoring_report.input_sha256
        config_digest = monitoring_digests.get("config_file")
        if type(config_digest) is not str or not _SHA256.fullmatch(config_digest):
            return _blocked("CONFIG_PROVENANCE_MISSING")
        backtest_spec_value = {
            "symbol": request.backtest_spec.symbol,
            "strategy_id": request.backtest_spec.strategy_id,
            "strategy_version": request.backtest_spec.strategy_version,
            "timeframe": request.backtest_spec.timeframe.value,
            "point_size": format(request.backtest_spec.point_size, "f"),
            "slippage_points": format(request.backtest_spec.slippage_points, "f"),
            "commission_per_round_trip": format(request.backtest_spec.commission_per_round_trip, "f"),
            "fill_convention": "MT5 BID OHLC; buys pay BID+spread+slippage; sells receive BID-slippage",
            "spread_source": "per-bar spread_points",
            "position_model": "one abstract unit; no leverage or account compounding",
            "commission_model": "explicit price-unit commission per completed round trip",
            "terminal_handling": "open position closed at final available bar close",
        }
        firewall_value = {
            "request_id": firewall.request_id,
            "message_type": firewall.message_type,
            "issued_at_utc": firewall.issued_at_utc.astimezone(timezone.utc).isoformat(),
            "payload_sha256": _sha256(_canonical_bytes(dict(firewall.payload))),
        }
        input_material = {
            "schema_version": INTEGRATION_SCHEMA_VERSION,
            "component_versions": versions,
            "runtime_provenance": runtime,
            "monitoring_source_digests": monitoring_digests,
            "software_revision": request.software_revision,
            "observed_at_utc": request.observed_at_utc.astimezone(timezone.utc).isoformat(),
            "monitoring_max_age_seconds": request.monitoring_max_age_seconds,
            "backtest_input_sha256": backtest.input_sha256,
            "backtest_content_sha256": backtest.content_sha256,
            "backtest_spec": backtest_spec_value,
            "monitoring_input_sha256": monitoring_input_sha,
            "monitoring_report_sha256": request.monitoring_report.report_sha256,
            "firewall_request": firewall_value,
            "policy_context": {"phase": request.policy_context.phase, "account_mode": request.policy_context.account_mode},
            "firewall_reason_code": decision.reason_code,
            "kill_switch": {
                "version": ks.version,
                "state": ks.state,
                "generation": ks.generation,
                "expected_generation": request.expected_kill_switch_generation,
                "updated_at_utc": ks.updated_at_utc,
            },
        }
        input_sha = _sha256(_canonical_bytes(input_material))
        integration_id = input_sha[:24]
        raw_backtest = backtest.as_dict()
        raw_metrics = raw_backtest["metrics"]
        # Persist only non-financial aggregate metadata and cryptographic
        # commitments. Individual trades and P&L fields remain in-memory.
        backtest_value = {
            "symbol": raw_backtest["symbol"],
            "strategy": raw_backtest["strategy"],
            "timeframe": raw_backtest["timeframe"],
            "bars_seen": raw_backtest["bars_seen"],
            "signals_seen": raw_backtest["signals_seen"],
            "trade_count": raw_metrics["trade_count"],
            "wins": raw_metrics["wins"],
            "losses": raw_metrics["losses"],
            "breakeven": raw_metrics["breakeven"],
            "win_rate": raw_metrics["win_rate"],
            "input_sha256": raw_backtest["input_sha256"],
            "content_sha256": raw_backtest["content_sha256"],
            "units_notice": raw_backtest["units_notice"],
        }
        material = {
            "schema_version": INTEGRATION_SCHEMA_VERSION,
            "state": "RESEARCH_READY",
            "reason_codes": [],
            "integration_id": integration_id,
            "input_sha256": input_sha,
            "software_revision": request.software_revision,
            "component_versions": versions,
            "runtime_provenance": runtime,
            "observed_at_utc": observed,
            "backtest": backtest_value,
            "backtest_spec": backtest_spec_value,
            "monitoring_input_sha256": monitoring_input_sha,
            "monitoring_report_sha256": request.monitoring_report.report_sha256,
            "monitoring_source_digests": monitoring_digests,
            "firewall_request": firewall_value,
            "firewall_reason_code": decision.reason_code,
            "kill_switch_version": ks.version,
            "kill_switch_state": ks.state,
            "kill_switch_generation": ks.generation,
            "kill_switch_updated_at_utc": ks.updated_at_utc,
        }
        result = IntegrationResult(
            schema_version=INTEGRATION_SCHEMA_VERSION,
            state="RESEARCH_READY",
            reason_codes=(),
            integration_id=integration_id,
            input_sha256=input_sha,
            report_sha256=_sha256(_canonical_bytes(material)),
            software_revision=request.software_revision,
            component_versions=versions,
            runtime_provenance=runtime,
            observed_at_utc=observed,
            backtest=backtest_value,
            backtest_spec=backtest_spec_value,
            monitoring_input_sha256=monitoring_input_sha,
            monitoring_report_sha256=request.monitoring_report.report_sha256,
            monitoring_source_digests=monitoring_digests,
            firewall_request=firewall_value,
            firewall_reason_code=decision.reason_code,
            kill_switch_version=ks.version,
            kill_switch_state=ks.state,
            kill_switch_generation=ks.generation,
            kill_switch_updated_at_utc=ks.updated_at_utc,
        )
        if not result.verify_integrity():
            return _blocked("INTEGRATION_REPORT_INTEGRITY_FAILED")
        return result
    except BacktestError:
        return _blocked("BACKTEST_VALIDATION_FAILED")
    except Exception:
        # Do not echo exception details from untrusted component inputs.
        return _blocked("INTEGRATION_COMPONENT_FAILURE")


def write_evidence_once(path: str | os.PathLike[str], result: IntegrationResult) -> tuple[bool, str]:
    """Create canonical evidence once; identical retries are no-ops, conflicts block."""
    if type(result) is not IntegrationResult or not result.verify_integrity():
        raise IntegrationError("integration result integrity check failed")
    destination = Path(path)
    if destination.suffix.lower() != ".json":
        raise IntegrationError("evidence path must end in .json")
    encoded = _canonical_bytes(result.to_dict()) + b"\n"
    digest = _sha256(encoded)
    destination.parent.mkdir(parents=True, exist_ok=True)
    sidecar = Path(str(destination) + ".sha256")
    sidecar_bytes = f"{digest}  {destination.name}\n".encode("ascii")
    for target, expected in ((destination, encoded), (sidecar, sidecar_bytes)):
        if target.exists():
            try:
                if target.read_bytes() != expected:
                    raise IntegrationError("evidence identity collision")
            except OSError as exc:
                raise IntegrationError("existing evidence cannot be read") from exc

    def create_once(target: Path, payload: bytes) -> bool:
        try:
            descriptor = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        except FileExistsError:
            try:
                existing = target.read_bytes()
            except OSError as exc:
                raise IntegrationError("existing evidence cannot be read") from exc
            if existing != payload:
                raise IntegrationError("evidence identity collision")
            return False
        try:
            with os.fdopen(descriptor, "wb") as stream:
                stream.write(payload)
                stream.flush()
                os.fsync(stream.fileno())
        except Exception as exc:
            try:
                target.unlink()
            except OSError:
                pass
            raise IntegrationError("evidence write failed") from exc
        return True

    created_json = create_once(destination, encoded)
    create_once(sidecar, sidecar_bytes)
    return created_json, digest
