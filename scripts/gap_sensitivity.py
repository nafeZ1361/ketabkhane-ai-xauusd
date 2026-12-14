#!/usr/bin/env python3
"""Gap-sensitivity comparison per the LOCKED pre-registration DEC-2026-027.

Rule (locked 2026-10-26, must not change after seeing results):

  1. For both versions of the data (full and gap-corrected) compute the
     moving-block bootstrap CI for PF and for Sharpe.
  2. If the CIs overlap -> the full (untouched) data version is the reference
     and the difference is not significant.
  3. If they do not overlap -> stop; root-cause the gap; NO version may be
     selected and the result is INSUFFICIENT_EVIDENCE.
  4. OOS data must never be used for this comparison.

Execution is fail-closed: the pre-registration pins ``data_corrected_sha256``
as TBD ("فایل اصلاح‌شده هنوز تولید نشده"). Until that value is recorded in
``validation/prereg/gap_sensitivity.md``, the script refuses to run (exit 3)
instead of producing an un-registered comparison.

Usage:
  python scripts/gap_sensitivity.py --full data/full.csv --corrected data/corrected.csv \
      --strategy ma_100_400 --out artifacts/gap_sensitivity.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for entry in (str(ROOT), str(ROOT / "src")):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from validation import stats as stats_mod  # noqa: E402
from xauusd_research.backtest import run_backtest  # noqa: E402
from xauusd_research.costs import BrokerProfile  # noqa: E402
from xauusd_research.schema import iter_candles  # noqa: E402
from xauusd_research.strategies import STRATEGY_BY_NAME  # noqa: E402

PREREG = ROOT / "validation" / "prereg" / "gap_sensitivity.md"


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def prereg_hashes(prereg: Path = PREREG) -> dict:
    """Parse the two pinned data hashes out of the pre-registration file."""
    text = prereg.read_text(encoding="utf-8")
    out = {}
    for name in ("data_full_sha256", "data_corrected_sha256"):
        match = re.search(rf"`{name}`\s*\|\s*`([^`]+)`", text)
        out[name] = match.group(1).strip() if match else None
    return out


def verdict_from_intervals(full: dict, corrected: dict) -> dict:
    """Apply the locked rule to bootstrap CIs for PF and Sharpe.

    Each side is ``{"pf_ci": (lo, hi), "sharpe_ci": (lo, hi)}``.
    Overlap in BOTH intervals => full data is the reference (not significant).
    Disjoint in ANY interval => INSUFFICIENT_EVIDENCE (no selection allowed).
    """
    pf_overlap = stats_mod.intervals_overlap(full["pf_ci"], corrected["pf_ci"])
    sharpe_overlap = stats_mod.intervals_overlap(full["sharpe_ci"], corrected["sharpe_ci"])
    if pf_overlap and sharpe_overlap:
        return {"pf_overlap": True, "sharpe_overlap": True,
                "verdict": "FULL_DATA_IS_REFERENCE",
                "note": "CIs overlap: difference is not significant (locked rule 2)"}
    return {"pf_overlap": pf_overlap, "sharpe_overlap": sharpe_overlap,
            "verdict": "INSUFFICIENT_EVIDENCE",
            "note": "CIs disjoint: stop and root-cause the gap; no version may be selected (rule 3)"}


def bootstrap_intervals(returns, gates, seed=11, n_boot=500):
    block = int(gates.get("bootstrap", {}).get("block_size", 60))
    alpha = float(gates.get("bootstrap", {}).get("alpha", 0.05))
    pf_ci = stats_mod.moving_block_bootstrap_ci(
        returns, stat_fn=stats_mod.profit_factor, block_size=block,
        alpha=alpha, n_boot=n_boot, seed=seed)
    sharpe_ci = stats_mod.moving_block_bootstrap_ci(
        returns, stat_fn=stats_mod.sharpe, block_size=block,
        alpha=alpha, n_boot=n_boot, seed=seed)
    return {"pf_ci": pf_ci, "sharpe_ci": sharpe_ci}


def run_comparison(full_path, corrected_path, strategy="ma_100_400", profile_path=None,
                   trend_window=500, seed=11, prereg=PREREG):
    pins = prereg_hashes(prereg)
    if not pins.get("data_corrected_sha256") or pins["data_corrected_sha256"].upper() == "TBD":
        return {"status": "PREREG_BLOCKED", "verdict": "INSUFFICIENT_EVIDENCE",
                "reason": "data_corrected_sha256 is TBD in the locked pre-registration; "
                          "register the corrected-data hash before running (DEC-2026-027)"}
    full_sha = sha256_of(Path(full_path))
    corrected_sha = sha256_of(Path(corrected_path))
    if full_sha != pins["data_full_sha256"]:
        return {"status": "HASH_MISMATCH", "verdict": "INSUFFICIENT_EVIDENCE",
                "reason": f"full data sha256 {full_sha} != pinned {pins['data_full_sha256']}"}
    if corrected_sha != pins["data_corrected_sha256"]:
        return {"status": "HASH_MISMATCH", "verdict": "INSUFFICIENT_EVIDENCE",
                "reason": f"corrected data sha256 {corrected_sha} != pinned "
                          f"{pins['data_corrected_sha256']}"}

    gates = stats_mod.load_gates()
    spec = STRATEGY_BY_NAME[strategy]
    profile = BrokerProfile.load(profile_path) if profile_path else None
    sides = {}
    for name, path in (("full", full_path), ("corrected", corrected_path)):
        candles = list(iter_candles(path))
        result = run_backtest(candles, spec, profile, trend_window)
        returns = [t.pnl for t in result.trades]
        sides[name] = bootstrap_intervals(returns, gates, seed=seed)
        sides[name]["trades"] = len(returns)
        sides[name]["net_pnl"] = round(sum(returns), 6)
    outcome = verdict_from_intervals(sides["full"], sides["corrected"])
    return {"status": "EXECUTED", "sides": sides, **outcome,
            "data_full_sha256": full_sha, "data_corrected_sha256": corrected_sha,
            "seed": seed, "gates_sha256": hashlib.sha256(
                (ROOT / "config" / "gates.yaml").read_bytes()).hexdigest()}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="DEC-2026-027 gap-sensitivity comparison")
    parser.add_argument("--full", required=True)
    parser.add_argument("--corrected", required=True)
    parser.add_argument("--strategy", default="ma_100_400", choices=sorted(STRATEGY_BY_NAME))
    parser.add_argument("--broker-profile", default=None)
    parser.add_argument("--trend-window", type=int, default=500)
    parser.add_argument("--seed", type=int, default=11)
    parser.add_argument("--out", default=None)
    args = parser.parse_args(argv)

    if not Path(args.full).is_file() or not Path(args.corrected).is_file():
        print("input data file not found", file=sys.stderr)
        return 2
    result = run_comparison(args.full, args.corrected, strategy=args.strategy,
                            profile_path=args.broker_profile,
                            trend_window=args.trend_window, seed=args.seed)
    if args.out:
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False),
                       encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if result["status"] == "PREREG_BLOCKED":
        return 3
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
