"""Generate a deterministic synthetic OHLC fixture (not market data).

Default: the 500-candle fixture under ``tests/fixtures/``.
A local (gitignored) sample for the bigger pipeline tests:

    python scripts/make_fixture.py --rows 300000 --out data/sample_300k.tsv
"""

import argparse
import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUT = ROOT / "tests" / "fixtures" / "synthetic_500.csv"
HEADER = ["DATE", "TIME", "OPEN", "HIGH", "LOW", "CLOSE", "TICKVOL", "VOL", "SPREAD"]


def write_fixture(out: Path, rows: int, seed: int, start: datetime, decimals: int = 5) -> Path:
    rng = random.Random(seed)
    price = 1800.0
    stamp = start
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(HEADER)
        for _ in range(rows):
            open_ = price
            close = open_ + rng.uniform(-1.2, 1.2)
            high = max(open_, close) + rng.uniform(0.0, 0.8)
            low = min(open_, close) - rng.uniform(0.0, 0.8)
            writer.writerow([stamp.strftime("%Y.%m.%d"), stamp.strftime("%H:%M:%S"),
                             f"{open_:.{decimals}f}", f"{high:.{decimals}f}",
                             f"{low:.{decimals}f}", f"{close:.{decimals}f}", "10", "0", "20"])
            price = close
            stamp += timedelta(minutes=1)
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description="write a deterministic synthetic OHLC fixture")
    ap.add_argument("--rows", type=int, default=500, help="number of candles (default 500)")
    ap.add_argument("--seed", type=int, default=20261025, help="random seed (default 20261025)")
    ap.add_argument("--out", default=str(DEFAULT_OUT), help="output path")
    args = ap.parse_args()
    if args.rows <= 0:
        print("ERROR: --rows must be positive")
        return 2
    out = Path(args.out)
    write_fixture(out, args.rows, args.seed, datetime(2024, 1, 1, 0, 0))
    print("fixture written:", out, f"rows={args.rows}", f"seed={args.seed}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
