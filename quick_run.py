#!/usr/bin/env python3
"""Quickstart smoke runner on the deterministic synthetic fixture.

Honest reporting (DEC-2026-037):
  - exit 0 only when the pipeline ran and produced at least one trade;
  - exit 1 when the run was valid but produced 0 trades (the numbers are printed
    either way; "ZERO errors" is never claimed on an empty result);
  - non-zero on any schema/data error.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from xauusd_research.backtest import run_backtest  # noqa: E402
from xauusd_research.costs import BrokerProfile  # noqa: E402
from xauusd_research.schema import SchemaError, load_candles  # noqa: E402
from xauusd_research.strategies import STRATEGY_BY_NAME  # noqa: E402


def main(argv=None) -> int:
    print("=" * 60)
    print("  XAUUSD Quantitative Research Quickstart Runner (synthetic fixture)")
    print("=" * 60)
    fixture_path = ROOT / "tests" / "fixtures" / "synthetic_500.csv"
    profile_path = ROOT / "config" / "scenario_s3.json"
    try:
        candles = load_candles(fixture_path, tz_policy="eu-dst")
    except (SchemaError, FileNotFoundError) as exc:
        print(f"ERROR: cannot load fixture: {exc}", file=sys.stderr)
        return 2
    print(f"> Loaded {len(candles)} candles from {fixture_path.name}")
    profile = BrokerProfile.load(profile_path)
    print(f"> Broker Profile: {profile.profile_id} (Cost: {profile.cost_per_trade():.2f} USD)")
    # ma_5_20 actually trades on a 500-candle fixture; ma_100_400 + trend 500 needs
    # ~900 bars (slow + trend) and produces zero trades here (was misleading before).
    spec = STRATEGY_BY_NAME["ma_5_20"]
    print(f"> Running Strategy: {spec.name} (no trend filter)")
    result = run_backtest(candles, spec, profile=profile)
    m = result.metrics
    pf = m["profit_factor"]
    pf_text = "inf" if pf is None else f"{pf:.2f}"
    print("-" * 60)
    print(f"  Trades       : {m['trades']}")
    print(f"  Net PnL      : {m['net_pnl']} USD")
    print(f"  Win Rate     : {m['win_rate'] * 100:.1f} %")
    print(f"  Profit Factor: {pf_text}")
    print(f"  Max Drawdown : {m['max_drawdown']} USD")
    print("=" * 60)
    if m["trades"] == 0:
        print("Completed, but the strategy produced NO trades on this fixture — nothing to conclude.")
        return 1
    print("Completed: pipeline ran and produced trades (synthetic data, not market evidence).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
