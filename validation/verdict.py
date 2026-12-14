"""Deterministic verdict from pre-registered gates.

Thresholds come from the pre-registered ``config/gates.yaml`` (``verdict:``
block). Hardcoded defaults exist only as a last resort when the file has no
``verdict`` block; they mirror the original values (DEC-2026-035).
"""

from __future__ import annotations

import math
from pathlib import Path

PASS, FAIL, INSUFFICIENT = "PASS", "FAIL", "INSUFFICIENT_EVIDENCE"

DEFAULTS = {"min_trades": 30, "pf_min": 1.0, "dd_max": 1000.0}


def load_thresholds(path: Path | None = None) -> dict:
    """Read the ``verdict`` block from gates.yaml (fail-closed on parse errors)."""
    from validation.stats import load_gates

    gates = load_gates(path)
    block = gates.get("verdict") or {}
    out = {}
    for key, default in DEFAULTS.items():
        value = block.get(key, default)
        out[key] = float(value) if key != "min_trades" else int(value)
    return out


def evaluate(metrics: dict, min_trades: int | None = None, pf_min: float | None = None,
             dd_max: float | None = None, gates_path: Path | None = None) -> str:
    thresholds = load_thresholds(gates_path)
    min_trades = thresholds["min_trades"] if min_trades is None else int(min_trades)
    pf_min = thresholds["pf_min"] if pf_min is None else float(pf_min)
    dd_max = thresholds["dd_max"] if dd_max is None else float(dd_max)

    trades = int(metrics.get("trades", 0))
    if trades < min_trades:
        return INSUFFICIENT
    pf = metrics.get("profit_factor")
    # profit_factor may be None (infinite PF serialised as null) or +inf (legacy rows):
    # an infinite PF is a PASS on the ratio criterion, not a crash.
    if pf is None:
        pf_ok = True
    else:
        pf_val = float(pf)
        pf_ok = not math.isnan(pf_val) and pf_val > pf_min
    dd = float(metrics.get("max_drawdown", 0.0) or 0.0)
    if not pf_ok or dd > dd_max:
        return FAIL
    return PASS
