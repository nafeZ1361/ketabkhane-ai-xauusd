"""Collect the XAUUSD broker specification from the running MT5 terminal.

Read-only by construction: the only MetaTrader5 access is through
``guardian.adapters.mt5_readonly``, which exposes attach, terminal identity,
symbol fields and a clock probe. No order, no account financial field, no
position, no credential is read or written, and nothing is cached across runs.

The output is a *claim record*, not a fact sheet: every field states where it
came from, when, and whether it is verified. Fields the API cannot supply
(commission tiers, trading sessions) are written as ``UNKNOWN`` with the reason,
never as a zero or a default.

Usage::

    python scripts/collect_broker_spec.py --symbol XAUUSD.
    python scripts/collect_broker_spec.py --symbol XAUUSD. --dry-run   # no terminal contact
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path
from typing import Any, Mapping

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT / "src") not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT / "src"))

SCHEMA = "guardian.broker_spec.v1"
DEFAULT_SYMBOL = "XAUUSD."

#: Values that are sampled live rather than published as a constant.
VOLATILE_FIELDS = ("spread_current", "spread_float")

#: API field -> (report name, unit, note)
FIELD_MAP = {
    "trade_contract_size": ("contract_size", "troy ounces per lot", "symbol_info.trade_contract_size"),
    "digits": ("digits", "decimal places", "symbol_info.digits"),
    "point": ("point", "price units", "symbol_info.point"),
    "trade_tick_size": ("tick_size", "price units", "symbol_info.trade_tick_size"),
    "trade_tick_value": ("tick_value", "account currency per tick per lot", "symbol_info.trade_tick_value"),
    "trade_tick_value_profit": ("tick_value_profit", "account currency per tick per lot", "symbol_info.trade_tick_value_profit"),
    "trade_tick_value_loss": ("tick_value_loss", "account currency per tick per lot", "symbol_info.trade_tick_value_loss"),
    "volume_min": ("volume_min", "lots", "symbol_info.volume_min"),
    "volume_max": ("volume_max", "lots", "symbol_info.volume_max"),
    "volume_step": ("volume_step", "lots", "symbol_info.volume_step"),
    "volume_limit": ("volume_limit", "lots (aggregate open volume)", "symbol_info.volume_limit"),
    "trade_stops_level": ("stops_level", "points", "symbol_info.trade_stops_level"),
    "trade_freeze_level": ("freeze_level", "points", "symbol_info.trade_freeze_level"),
    "swap_mode": ("swap_mode", "MT5 enum", "symbol_info.swap_mode"),
    "swap_long": ("swap_long", "see swap_mode", "symbol_info.swap_long"),
    "swap_short": ("swap_short", "see swap_mode", "symbol_info.swap_short"),
    "swap_rollover3days": ("swap_rollover3days", "MT5 weekday enum", "symbol_info.swap_rollover3days"),
    "spread": ("spread_current", "points", "symbol_info.spread"),
    "spread_float": ("spread_float", "boolean flag", "symbol_info.spread_float"),
    "trade_mode": ("trade_mode", "MT5 enum", "symbol_info.trade_mode"),
    "trade_exemode": ("execution_mode", "MT5 enum", "symbol_info.trade_exemode"),
    "trade_calc_mode": ("calc_mode", "MT5 enum", "symbol_info.trade_calc_mode"),
    "filling_mode": ("filling_mode", "MT5 bitmask", "symbol_info.filling_mode"),
    "order_mode": ("order_mode", "MT5 bitmask", "symbol_info.order_mode"),
    "expiration_mode": ("expiration_mode", "MT5 bitmask", "symbol_info.expiration_mode"),
    "currency_base": ("currency_base", "ISO code", "symbol_info.currency_base"),
    "currency_profit": ("currency_profit", "ISO code", "symbol_info.currency_profit"),
    "margin_initial": ("margin_initial", "percent or currency (see broker docs)", "symbol_info.margin_initial"),
}


def _utc_now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def field_entry(
    value: Any,
    unit: str,
    *,
    source_kind: str,
    source_reference: str,
    collected_utc: str,
    state: str = "VERIFIED",
    note: str = "",
) -> dict[str, Any]:
    entry: dict[str, Any] = {
        "value": value,
        "unit": unit,
        "state": state,
        "sources": [
            {
                "kind": source_kind,
                "reference": source_reference,
                "collected_utc": collected_utc,
                "value": value,
            }
        ],
    }
    if note:
        entry["note"] = note
    return entry


def unknown_entry(unit: str, reason: str, collected_utc: str) -> dict[str, Any]:
    return {
        "value": None,
        "unit": unit,
        "state": "UNKNOWN",
        "reason": reason,
        "sources": [
            {
                "kind": "not_available",
                "reference": "python MetaTrader5 API",
                "collected_utc": collected_utc,
            }
        ],
    }


def build_payload(
    *,
    symbol: str,
    terminal: Mapping[str, Any],
    account: Mapping[str, Any],
    details: Mapping[str, Any],
    probe: Mapping[str, Any] | None,
    collected_utc: str,
    symbol_info_digest: str,
) -> dict[str, Any]:
    """Pure assembly of the specification record. No I/O, no validation bypass."""

    reference = f"mt5-python 5.0.6231 symbol_info({symbol!r}) on {account.get('server')}"

    fields: dict[str, Any] = {}
    for api_name, (name, unit, note) in FIELD_MAP.items():
        if api_name not in details or details[api_name] is None:
            continue
        volatile = name in VOLATILE_FIELDS
        fields[name] = field_entry(
            details[api_name],
            unit,
            source_kind="mt5_api",
            source_reference=f"{reference}: {note}",
            collected_utc=collected_utc,
            state="UNVERIFIED" if volatile else "VERIFIED",
            note=(
                "instantaneous value at collection time; it varies with volatility and is not a "
                "constant, so a later read will legitimately differ"
                if volatile
                else "current DEMO server value; historical server configuration may differ"
            ),
        )

    fields["symbol_name"] = field_entry(
        symbol, "identifier", source_kind="mt5_api", source_reference=reference, collected_utc=collected_utc
    )
    fields["symbol_path"] = field_entry(
        details.get("path", ""),
        "broker tree path",
        source_kind="mt5_api",
        source_reference=reference,
        collected_utc=collected_utc,
    )
    fields["symbol_description"] = field_entry(
        details.get("description", ""),
        "free text",
        source_kind="mt5_api",
        source_reference=reference,
        collected_utc=collected_utc,
    )

    fields["trading_sessions"] = unknown_entry(
        "quote/trade session table",
        "not exposed by the Python MetaTrader5 API; SymbolInfoSessionQuote/Trade are MQL5-only "
        "and executing an MQL5 script was not authorized for this collection",
        collected_utc,
    )
    fields["commission"] = unknown_entry(
        "account currency per lot",
        "not exposed by symbol_info(); commission is an account/server-level term that must come "
        "from the broker's specification dialog or official documentation",
        collected_utc,
    )
    if probe:
        fields["tick_time_utc"] = field_entry(
            probe.get("tick_time_utc"),
            "UTC timestamp",
            source_kind="mt5_api",
            source_reference="symbol_info_tick().time (UTC Unix epoch)",
            collected_utc=collected_utc,
            note="UTC quote timestamp; tick age is not a broker timezone offset",
        )
        fields["server_clock_offset_now"] = unknown_entry(
            "hours ahead of UTC",
            "Python MetaTrader5 tick.time is UTC and cannot reveal the broker's displayed wall-clock offset; use tools/mt5/GuardianServerClockProbe.mq5",
            collected_utc,
        )

    return {
        "schema": SCHEMA,
        "collected_utc": collected_utc,
        "collector": "scripts/collect_broker_spec.py",
        "identity": {
            "symbol": symbol,
            "server": account.get("server"),
            "company": account.get("company"),
            "account_currency": account.get("currency"),
            "trade_mode": account.get("trade_mode"),
            "terminal_path": terminal.get("path"),
            "terminal_build": terminal.get("build"),
            "terminal_connected": terminal.get("connected"),
            "terminal_company": terminal.get("company"),
            "symbol_info_digest": symbol_info_digest,
        },
        "fields": fields,
        "commission_tiers": [],
        "sessions": [],
        "sources": [
            {
                "kind": "mt5_api",
                "reference": reference,
                "collected_utc": collected_utc,
                "symbol": symbol,
                "server": account.get("server"),
                "company": account.get("company"),
                "method": "read-only Python MetaTrader5 API (terminal_info, account_info identity "
                "fields only, symbol_info, symbol_info_tick; tick timestamps treated as UTC)",
                "digest": symbol_info_digest,
            }
        ],
        "server_time_probe": probe,
        "notes": [
            "No order, position, balance, equity, margin or profit field was read.",
            "Every API value describes the currently attached DEMO terminal; a different server or "
            "account may publish different values.",
            "UNKNOWN means the value was not obtainable by the authorized method - it is not zero.",
        ],
    }


def collect(symbol: str, dry_run: bool) -> tuple[dict[str, Any], dict[str, Any]]:
    if dry_run:
        raise SystemExit("--dry-run performs no collection; use the builder in tests instead")

    from guardian.adapters.mt5_readonly import Mt5ReadOnlyAdapter

    collected_utc = _utc_now()
    adapter = Mt5ReadOnlyAdapter()
    adapter.attach()
    try:
        terminal = adapter.terminal_details()
        account = adapter.account_identity()
        details = adapter.symbol_details(symbol)
        if details is None:
            raise SystemExit(f"symbol {symbol!r} is not available on this terminal")
        probe = adapter.server_time_probe(symbol)
    finally:
        adapter.detach()

    digest = _sha256_text(json.dumps(details, sort_keys=True, default=str))
    payload = build_payload(
        symbol=symbol,
        terminal=terminal,
        account=account,
        details=details,
        probe=probe,
        collected_utc=collected_utc,
        symbol_info_digest=digest,
    )
    evidence = {
        "schema": "guardian.broker_spec_evidence.v1",
        "collected_utc": collected_utc,
        "terminal": terminal,
        "account_identity": account,
        "symbol_details_raw": details,
        "server_time_probe": probe,
        "symbol_info_digest": digest,
        "payload_digest": _sha256_text(json.dumps(payload, sort_keys=True, default=str)),
    }
    return payload, evidence


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Collect a read-only MT5 symbol specification")
    parser.add_argument("--symbol", default=DEFAULT_SYMBOL)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--out", default=str(PROJECT_ROOT / "data" / "metadata" / "broker_spec_xauusd.json"))
    parser.add_argument(
        "--evidence",
        default="",
        help="path for the raw evidence JSON (default evidence/broker_spec_<utc>.json)",
    )
    args = parser.parse_args(argv)

    payload, evidence = collect(args.symbol, args.dry_run)
    stamp = evidence["collected_utc"].replace("-", "").replace(":", "")
    evidence_path = Path(args.evidence) if args.evidence else PROJECT_ROOT / "evidence" / f"broker_spec_{stamp}.json"

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(payload, indent=2, sort_keys=True) + "\n"
    out.write_text(text, encoding="utf-8", newline="\n")

    evidence_path.parent.mkdir(parents=True, exist_ok=True)
    evidence_text = json.dumps(evidence, indent=2, sort_keys=True, default=str) + "\n"
    evidence_path.write_text(evidence_text, encoding="utf-8", newline="\n")

    manifest = {
        "schema": "guardian.broker_source_manifest.v1",
        "collected_utc": evidence["collected_utc"],
        "symbol": payload["identity"]["symbol"],
        "server": payload["identity"]["server"],
        "company": payload["identity"]["company"],
        "artifacts": [
            {
                "path": str(out.relative_to(PROJECT_ROOT)).replace("\\", "/"),
                "sha256": _sha256_text(text),
                "bytes": len(text.encode("utf-8")),
            },
            {
                "path": str(evidence_path.relative_to(PROJECT_ROOT)).replace("\\", "/"),
                "sha256": _sha256_text(evidence_text),
                "bytes": len(evidence_text.encode("utf-8")),
            },
        ],
        "method": "read-only Python MetaTrader5 API",
    }
    manifest_path = out.parent / "broker_source_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")

    print(json.dumps({"spec": str(out), "evidence": str(evidence_path), "manifest": str(manifest_path)}, indent=2))
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
