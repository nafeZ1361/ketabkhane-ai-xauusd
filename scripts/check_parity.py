"""Compare the batch and streaming engines on the same file (evidence tool).

Covers the strategy, optional trend-window filter, and optional broker cost profile, so
parity is checked for the same configuration that a report would use.
"""

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from xauusd_research.backtest import run_backtest  # noqa: E402
from xauusd_research.costs import BrokerProfile  # noqa: E402
from xauusd_research.schema import iter_candles, load_candles  # noqa: E402
from xauusd_research.strategies import STRATEGY_BY_NAME  # noqa: E402
from xauusd_research.stream import run_stream  # noqa: E402


def check(csv, strategy="ma_5_20", trend_window=None, profile_path=None, verbose=True) -> bool:
    spec = STRATEGY_BY_NAME[strategy]
    profile = BrokerProfile.load(profile_path) if profile_path else None

    batch = run_backtest(load_candles(csv), spec, profile, trend_window)
    streamed = run_stream(iter_candles(csv), spec, profile, trend_window)

    same_count = len(batch.trades) == len(streamed.trades)
    same_metrics = batch.metrics == streamed.metrics
    same_trades = same_count and all(
        (a.entry_time, a.exit_time, a.pnl) == (b.entry_time, b.exit_time, b.pnl)
        for a, b in zip(batch.trades, streamed.trades))
    ok = same_count and same_metrics and same_trades
    if verbose:
        print("strategy", strategy, "trend_window", trend_window, "profile", profile_path or "none")
        print("batch_trades", len(batch.trades), "stream_trades", len(streamed.trades))
        print("same_count", same_count, "same_metrics", same_metrics, "same_trades", same_trades)
        print("PARITY", "PASS" if ok else "FAIL")
    return ok


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", required=True)
    ap.add_argument("--strategy", default="ma_5_20")
    ap.add_argument("--trend-window", type=int, default=None)
    ap.add_argument("--profile", default=None, help="path to a broker profile JSON")
    args = ap.parse_args()
    return 0 if check(args.csv, args.strategy, args.trend_window, args.profile) else 1


if __name__ == "__main__":
    raise SystemExit(main())
