"""Export XAUUSD M1 history from the local MT5 terminal (read-only).

Writes a CSV with the raw server timestamp preserved and a modelled UTC column,
then a DATA_SOURCE.md with the SHA-256 and limitations. No account or order API
is used. The CSV stays local: it is gitignored and larger than the repository's
5 MB limit.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from guardian.adapters.mt5_export import DEFAULT_TERMINAL, ExportError, fetch_m1, fetch_m1_latest  # noqa: E402
from guardian.domain.market.broker_clock import BrokerClock  # noqa: E402

HEADER = [
    "time_server_epoch",
    "time_server",
    "time_utc",
    "open",
    "high",
    "low",
    "close",
    "tick_volume",
    "spread",
    "real_volume",
]


def _parse_utc(value: str) -> datetime:
    text = value.strip().replace("Z", "+00:00")
    parsed = datetime.fromisoformat(text)
    if parsed.tzinfo is None:
        raise argparse.ArgumentTypeError("timestamp must include a timezone")
    return parsed.astimezone(timezone.utc)


def _server_wall(epoch_s: int) -> datetime:
    return datetime.fromtimestamp(epoch_s, tz=timezone.utc).replace(tzinfo=None)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Export MT5 M1 history to CSV (read-only)")
    parser.add_argument("--symbol", default="XAUUSD.")
    parser.add_argument("--start", type=_parse_utc, default=None, help="UTC start; omit for the latest --max-bars bars")
    parser.add_argument("--max-bars", type=int, default=80000, help="bars to request when --start is omitted")
    parser.add_argument("--end", type=_parse_utc, default=datetime.now(timezone.utc))
    parser.add_argument("--out", type=Path, default=ROOT / "data" / "XAUUSD_M1.csv")
    parser.add_argument("--terminal", default=DEFAULT_TERMINAL)
    parser.add_argument("--limit", type=int, default=0, help="export only the first N bars (smoke test)")
    args = parser.parse_args(argv)

    started = datetime.now(timezone.utc)
    try:
        if args.start is None:
            rates, meta = fetch_m1_latest(args.symbol, args.max_bars, args.terminal)
        else:
            rates, meta = fetch_m1(args.symbol, args.start, args.end, args.terminal)
    except (ExportError, OSError) as exc:
        print(json.dumps({"status": "BLOCKED", "error": str(exc)}, ensure_ascii=False))
        return 2

    args.out.parent.mkdir(parents=True, exist_ok=True)
    clock = BrokerClock()
    digest = hashlib.sha256()
    count = 0
    first_server = last_server = None
    first_utc = last_utc = None

    with args.out.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(HEADER)
        for row in rates:
            if args.limit and count >= args.limit:
                break
            epoch = int(row["time"])
            server = _server_wall(epoch)
            utc = clock.to_utc(epoch)
            line = [
                epoch,
                server.isoformat(sep=" "),
                utc.isoformat(sep=" "),
                f"{float(row['open']):.5f}",
                f"{float(row['high']):.5f}",
                f"{float(row['low']):.5f}",
                f"{float(row['close']):.5f}",
                int(row["tick_volume"]),
                int(row["spread"]),
                int(row["real_volume"]),
            ]
            text = ",".join(str(v) for v in line) + "\n"
            fh.write(text)
            digest.update(text.encode("utf-8"))
            if count == 0:
                first_server, first_utc = server, utc
            last_server, last_utc = server, utc
            count += 1

    if count == 0:
        print(json.dumps({"status": "BLOCKED", "error": "no bars written"}))
        return 2

    sha = digest.hexdigest()
    size = args.out.stat().st_size
    window_utc = "latest available bars" if args.start is None else f"{args.start.isoformat()} → {args.end.isoformat()}"
    source = f"""# Data source — XAUUSD M1

- Source terminal: `{meta['terminal_path']}` (build {meta['terminal_build']})
- Symbol: `{meta['symbol']}` (digits {meta['digits']}, point {meta['point']})
- Timeframe: M1
- Requested window (UTC): {window_utc}
- Requested window (server wall): {meta['request_start_server']} → {meta['request_end_server']}
- Extraction time (UTC): {started.isoformat()}
- Bars: {count}
- First bar: server {first_server.isoformat(sep=' ')} / UTC {first_utc.isoformat(sep=' ')}
- Last bar: server {last_server.isoformat(sep=' ')} / UTC {last_utc.isoformat(sep=' ')}
- File: `{args.out.as_posix()}` ({size} bytes)
- SHA-256: `{sha}`

## Timezone

MT5 stores server wall-clock timestamps. This export keeps the raw epoch in
`time_server_epoch`, renders the server wall clock in `time_server`, and derives
`time_utc` with the modelled EU DST rule (UTC+2 winter, UTC+3 summer) from
`guardian.domain.market.broker_clock`. The model is not a per-year measured
offset; a probe that disagrees with it must block any downstream use.

## Costs

- Spread: per-bar `spread` column from MT5 (points); it is variable and not a
  constant assumption.
- Commission: **UNKNOWN** for this account. No number is invented here.
- Slippage/swap: **UNKNOWN**. Must be an explicit parameter in any backtest.

## Limitations

- The CSV is local only: `*.csv` is gitignored and the file exceeds the 5 MB
  repository limit. Only this document and the export script are committed.
- No account, balance, equity, margin, profit, order, position or trade API was
  called.
- Gaps are preserved as gaps; nothing is interpolated, sorted or repaired.
"""
    (args.out.parent / "DATA_SOURCE.md").write_text(source, encoding="utf-8", newline="\n")
    print(json.dumps({"status": "PASS", "bars": count, "sha256": sha, "bytes": size, "out": str(args.out)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
