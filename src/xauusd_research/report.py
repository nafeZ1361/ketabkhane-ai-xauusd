"""Output writers and hashing helpers."""

from __future__ import annotations

import csv
import hashlib
import json
import math
from pathlib import Path


def json_safe(value):
    """Return a copy where non-finite floats (inf/nan) become None.

    Python's json emits Infinity/NaN by default, which is not valid JSON (RFC 8259)
    and breaks strict parsers (browsers, jq). Such values are reported as null.
    """
    if isinstance(value, float):
        return value if math.isfinite(value) else None
    if isinstance(value, dict):
        return {k: json_safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [json_safe(v) for v in value]
    return value


def dumps_strict(payload, **kwargs):
    return json.dumps(json_safe(payload), ensure_ascii=False, allow_nan=False, **kwargs)


def sha256_file(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_trades(result, path):
    path = Path(path)
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["entry_time_utc", "exit_time_utc", "entry_price", "exit_price", "pnl", "bars", "reason"])
        for trade in result.trades:
            writer.writerow([trade.entry_time.isoformat(), trade.exit_time.isoformat(),
                             trade.entry_price, trade.exit_price, trade.pnl, trade.bars, trade.reason])
    return path


def write_summary(result, report, path, input_path, server_tz="eu-dst", profile=None):
    payload = {
        "strategy": result.spec.name,
        "fast": result.spec.fast,
        "slow": result.spec.slow,
        "cost_label": result.label,
        "pnl_unit": "ACCOUNT_CURRENCY" if profile else "PRICE_UNITS",
        "broker_profile": profile,
        "server_tz": server_tz,
        "time_reference": "UTC",
        "rows": report.rows,
        "gaps": report.gaps,
        "issues": [{"code": i.code, "message": i.message, "row": i.row} for i in report.issues],
        "metrics": result.metrics,
        "input_sha256": sha256_file(input_path),
    }
    Path(path).write_text(dumps_strict(payload, indent=2), encoding="utf-8")
    return Path(path)


def write_manifest(inputs, outputs, path):
    payload = {
        "inputs": [{"path": str(p), "sha256": sha256_file(p)} for p in inputs],
        "outputs": [{"path": str(p), "sha256": sha256_file(p)} for p in outputs],
    }
    Path(path).write_text(dumps_strict(payload, indent=2), encoding="utf-8")
    return Path(path)