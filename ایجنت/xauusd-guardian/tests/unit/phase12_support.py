"""Shared builders for the Phase 12 tests.

Records are synthesized here, never read from ``approvals/``: a test that relies
on the real A-08/A-09 records would break the moment the owner grants a new
approval. Tests that *must* inspect the real chain (gate, records) read it from
disk explicitly and assert only fail-closed properties.

The digest form matches ``scripts/record_approval.py`` and
``scripts/phase12_records.py``: SHA-256 over ``json.dumps(body, sort_keys=True)``
of every key except ``record_sha256``.
"""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from typing import Any, Mapping

NOW = datetime(2026, 12, 3, 12, 0, tzinfo=timezone.utc)
SYMBOL = "XAUUSD."
SERVER = "AronMarkets-Demo"
WINDOW_START = NOW - timedelta(hours=1)
WINDOW_END = NOW + timedelta(hours=1)
GRANTED = "2026-12-01T00:00:00+00:00"
EXPIRES = "2026-12-10T00:00:00+00:00"


def digest(body: Mapping[str, Any]) -> str:
    payload = json.dumps({k: v for k, v in body.items() if k != "record_sha256"}, sort_keys=True)
    return "sha256:" + hashlib.sha256(payload.encode("utf-8")).hexdigest()


def seal(body: dict[str, Any]) -> dict[str, Any]:
    body.pop("record_sha256", None)
    body["record_sha256"] = digest(body)
    return body


def scope(
    *,
    symbol: str = SYMBOL,
    server: str = SERVER,
    mode: str = "DEMO",
    start: str = WINDOW_START.isoformat(),
    end: str = WINDOW_END.isoformat(),
) -> dict[str, str]:
    return {
        "symbol": symbol,
        "server": server,
        "mode": mode,
        "window_start_utc": start,
        "window_end_utc": end,
    }


def account_data_scope(
    *,
    symbol: str = SYMBOL,
    server: str = SERVER,
    mode: str = "DEMO",
    start: str = WINDOW_START.isoformat(),
    end: str = WINDOW_END.isoformat(),
) -> dict[str, Any]:
    value: dict[str, Any] = scope(
        symbol=symbol, server=server, mode=mode, start=start, end=end
    )
    value.update({
        "fields": [
            "balance", "equity", "open_positions", "pending_orders",
            "closed_deal_history", "deposits", "withdrawals",
        ],
        "read_frequency": "ONE_FRESH_SNAPSHOT_PER_ANALYSIS_DECISION",
        "retention": "EPHEMERAL_MEMORY_ONLY",
        "background_polling": False,
        "cross_decision_reuse": False,
        "max_snapshot_age_seconds": 120,
        "history_window_start_utc": "2026-12-03T00:00:00Z",
        "history_window_end_utc": "2026-12-03T14:30:00Z",
    })
    return value


def approval(
    approval_id: str,
    *,
    record_type: str = "EXECUTION_AUTHORIZATION",
    decision: str = "GRANTED",
    prev_sha256: str = "GENESIS",
    prerequisites: tuple[str, ...] = (),
    single_use: bool = False,
    phase: int = 12,
    granted_utc: str = GRANTED,
    expires_utc: str = EXPIRES,
    record_scope: Mapping[str, Any] | None = None,
    **extra: Any,
) -> dict[str, Any]:
    body: dict[str, Any] = {
        "approval_id": approval_id,
        "record_type": record_type,
        "decision": decision,
        "phase": phase,
        "scope": dict(record_scope) if record_scope is not None else scope(),
        "granted_utc": granted_utc,
        "expires_utc": expires_utc,
        "prerequisites": list(prerequisites),
        "single_use": single_use,
        "prev_sha256": prev_sha256,
    }
    body.update(extra)
    return seal(body)


def risk_record(
    approval_id: str = "A-01",
    *,
    prev_sha256: str = "GENESIS",
    decision: str = "ACCEPTED",
    **kwargs: Any,
) -> dict[str, Any]:
    return approval(
        approval_id,
        record_type="RISK_AUTHORIZATION",
        decision=decision,
        prev_sha256=prev_sha256,
        **kwargs,
    )


def chain(
    *,
    execution_id: str = "A-07",
    with_risk: bool = True,
    single_use: bool = True,
    expires_utc: str = EXPIRES,
    record_scope: Mapping[str, Any] | None = None,
) -> tuple[tuple[dict[str, Any], ...], dict[str, Any] | None]:
    """Return a synthetic A-04 -> risk -> execution chain."""

    items: list[dict[str, Any]] = []
    account_scope = account_data_scope(
        symbol=str((record_scope or {}).get("symbol", SYMBOL)),
        server=str((record_scope or {}).get("server", SERVER)),
        mode=str((record_scope or {}).get("mode", "DEMO")),
        start=str((record_scope or {}).get("window_start_utc", WINDOW_START.isoformat())),
        end=str((record_scope or {}).get("window_end_utc", WINDOW_END.isoformat())),
    )
    account_record = approval(
        "A-04",
        record_type="ACCOUNT_DATA_AUTHORIZATION",
        decision="GRANTED",
        prev_sha256="GENESIS",
        prerequisites=(),
        single_use=False,
        record_scope=account_scope,
    )
    items.append(account_record)
    previous = account_record["record_sha256"]
    risk: dict[str, Any] | None = None
    if with_risk:
        risk = risk_record(
            "A-06",
            prev_sha256=previous,
            prerequisites=("A-04",),
            single_use=False,
            record_scope=record_scope,
        )
        items.append(risk)
        previous = risk["record_sha256"]
    execution = approval(
        execution_id,
        prev_sha256=previous,
        prerequisites=("A-04", "A-06") if risk is not None else ("A-04",),
        single_use=single_use,
        expires_utc=expires_utc,
        record_scope=record_scope,
    )
    items.append(execution)
    return tuple(items), risk


def build_request(
    module: Any,
    *,
    records: tuple[dict[str, Any], ...] | None = None,
    risk: dict[str, Any] | None = None,
    consumed: frozenset[str] = frozenset(),
    now: datetime = NOW,
    mode: Any = None,
    symbol: str = SYMBOL,
    expected_symbol: str = SYMBOL,
    server: str = SERVER,
    expected_server: str = SERVER,
    requested_lots: str = "0.10",
    max_lots: str = "0.50",
    risk_fraction: str = "0.0025",
    risk_cap: str = "0.0025",
    aggregate: str = "0.30",
    max_aggregate: str = "1.00",
    data_state: Any = None,
    spread: int = 20,
    max_spread: int = 40,
    kill_switch: bool = False,
    stop_present: bool = True,
    stop_points: Any = Decimal("300"),
    stop_side_valid: bool = True,
    response: Any = None,
    window: tuple[datetime, datetime] = (WINDOW_START, WINDOW_END),
    authorization: Any = None,
) -> Any:
    """Build a request from the given (possibly mutated) module."""

    if records is None:
        records, risk = chain_placeholder()
    return module.ExecutionRequest(
        now_utc=now,
        window=module.ExecutionWindow(window[0], window[1]),
        account=module.AccountScope(
            mode=module.ExecutionMode.DEMO if mode is None else mode,
            symbol=symbol,
            expected_symbol=expected_symbol,
            server=server,
            expected_server=expected_server,
        ),
        authorization=(
            module.AuthorizationEvidence(
                chain=records, risk_contract=risk, consumed_digests=consumed
            )
            if authorization is None
            else authorization
        ),
        risk=module.RiskLimits(
            requested_lots=Decimal(requested_lots),
            max_lots=Decimal(max_lots),
            requested_risk_fraction=Decimal(risk_fraction),
            risk_fraction_cap=Decimal(risk_cap),
            aggregate_exposure_lots=Decimal(aggregate),
            max_aggregate_exposure_lots=Decimal(max_aggregate),
        ),
        market=module.MarketConditions(
            data_state=module.DataState.FRESH if data_state is None else data_state,
            spread_points=spread,
            max_spread_points=max_spread,
            kill_switch_engaged=kill_switch,
            stop_loss_present=stop_present,
            stop_loss_points=stop_points,
            stop_loss_side_valid=stop_side_valid,
        ),
        response=module.ResponseClass.ACK_SUCCESS if response is None else response,
    )


def chain_placeholder() -> tuple[tuple[dict[str, Any], ...], dict[str, Any]]:
    records, risk = chain()
    assert risk is not None
    return records, risk
