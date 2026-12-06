"""Import the owner-provided MT5 M1 export into the standard CSV layout.

Source format (tab separated, MT5 "Export" dialog):

    <DATE>\t<TIME>\t<OPEN>\t<HIGH>\t<LOW>\t<CLOSE>\t<TICKVOL>\t<VOL>\t<SPREAD>

The raw server wall clock is preserved and a modelled UTC column is added with
``guardian.domain.market.broker_clock``. The output CSV stays local (gitignored,
>5 MB); only the script and DATA_SOURCE.md are committed.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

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


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Import owner MT5 M1 export (read-only)")
    parser.add_argument("--src", type=Path, required=True)
    parser.add_argument("--out", type=Path, default=ROOT / "data" / "XAUUSD_M1.csv")
    parser.add_argument("--limit", type=int, default=0)
    args = parser.parse_args(argv)

    if not args.src.is_file():
        print(json.dumps({"status": "BLOCKED", "error": f"missing source: {args.src}"}, ensure_ascii=False))
        return 2

    clock = BrokerClock()
    digest = hashlib.sha256()
    count = 0
    bad = 0
    ohlc_bad = 0
    first_server = last_server = None
    first_utc = last_utc = None
    args.out.parent.mkdir(parents=True, exist_ok=True)

    with args.src.open("r", encoding="utf-8", errors="replace", newline="") as src, args.out.open(
        "w", encoding="utf-8", newline=""
    ) as dst:
        reader = csv.reader(src, delimiter="\t")
        header = next(reader, None)
        if not header or not header[0].strip().upper().startswith("<DATE>"):
            print(json.dumps({"status": "BLOCKED", "error": "unexpected header"}, ensure_ascii=False))
            return 2

        writer = csv.writer(dst)
        writer.writerow(HEADER)
        for row in reader:
            if args.limit and count >= args.limit:
                break
            if len(row) < 9:
                bad += 1
                continue
            try:
                day = datetime.strptime(row[0].strip(), "%Y.%m.%d")
                clock_time = datetime.strptime(row[1].strip(), "%H:%M:%S").time()
                server = datetime.combine(day.date(), clock_time)
                epoch = int(server.replace(tzinfo=timezone.utc).timestamp())
                utc = clock.to_utc(epoch)
                o, h, l, c = (float(row[2]), float(row[3]), float(row[4]), float(row[5]))
                tickvol = int(float(row[6]))
                realvol = int(float(row[7]))
                spread = int(float(row[8]))
            except (ValueError, IndexError):
                bad += 1
                continue
            if not (h >= max(o, c) and l <= min(o, c) and l > 0):
                ohlc_bad += 1
            line = [
                epoch,
                server.isoformat(sep=" "),
                utc.isoformat(sep=" "),
                f"{o:.5f}",
                f"{h:.5f}",
                f"{l:.5f}",
                f"{c:.5f}",
                tickvol,
                spread,
                realvol,
            ]
            text = ",".join(str(v) for v in line) + "\n"
            dst.write(text)
            digest.update(text.encode("utf-8"))
            if count == 0:
                first_server, first_utc = server, utc
            last_server, last_utc = server, utc
            count += 1

    if count == 0:
        print(json.dumps({"status": "BLOCKED", "error": "no rows imported"}, ensure_ascii=False))
        return 2

    sha = digest.hexdigest()
    size = args.out.stat().st_size
    source = f"""# Data source — XAUUSD M1 (owner-provided)

- Source file: `{args.src}` ({args.src.stat().st_size} bytes)
- Owner-provided: **YES** (declared 2008-03-11 → 2026-12-04)
- Symbol: `XAUUSD.` (M1)
- Imported rows: {count}
- Malformed rows skipped: {bad}
- OHLC invariant violations: {ohlc_bad}
- First bar: server {first_server.isoformat(sep=' ')} / UTC {first_utc.isoformat(sep=' ')}
- Last bar: server {last_server.isoformat(sep=' ')} / UTC {last_utc.isoformat(sep=' ')}
- Output: `{args.out.as_posix()}` ({size} bytes)
- SHA-256: `{sha}`

## Timezone

The source stores server wall-clock timestamps. `time_server_epoch` keeps the raw
epoch encoding, `time_server` renders the wall clock, and `time_utc` applies the
modelled EU DST rule (UTC+2 winter, UTC+3 summer) from
`guardian.domain.market.broker_clock`. The model is not a per-year measured
offset; a probe that disagrees must block downstream use.

## Costs

- Spread: per-bar `spread` column from the source (points); variable.
- Commission: **UNKNOWN**. Conservative default for the reference run: 0,
  explicitly documented as an assumption.
- Slippage/swap: **UNKNOWN**.

## Limitations

- The CSV is local only: `*.csv` is gitignored and the file exceeds 5 MB.
- Provenance beyond "owner-provided" is not independently verified.
- Gaps are preserved; nothing is interpolated or repaired.
- No account, order or position API was used.
"""
    (args.out.parent / "DATA_SOURCE.md").write_text(source, encoding="utf-8", newline="\n")
    print(
        json.dumps(
            {
                "status": "PASS",
                "bars": count,
                "bad": bad,
                "ohlc_bad": ohlc_bad,
                "sha256": sha,
                "bytes": size,
                "out": str(args.out),
            },
            ensure_ascii=False,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
