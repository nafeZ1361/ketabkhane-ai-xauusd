"""Run the full dataset in streaming mode and report wall time and peak RSS.

Usage:
  python scripts/run_full.py --csv data/XAUUSD_M1_*.csv [--out artifacts/full_run] [--strategy ma_5_20]
"""

import argparse
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from xauusd_research.cli import run_pipeline  # noqa: E402


def _peak_rss_mb():
    """Peak resident set size in MB; Windows first, Linux/BSD via resource."""
    try:
        import ctypes
        import ctypes.wintypes as wt

        class _PMC(ctypes.Structure):
            _fields_ = [("cb", wt.DWORD), ("PageFaultCount", wt.DWORD),
                        ("PeakWorkingSetSize", ctypes.c_size_t), ("WorkingSetSize", ctypes.c_size_t),
                        ("QuotaPeakPagedPoolUsage", ctypes.c_size_t), ("QuotaPagedPoolUsage", ctypes.c_size_t),
                        ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t), ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                        ("PagefileUsage", ctypes.c_size_t), ("PeakPagefileUsage", ctypes.c_size_t)]

        counters = _PMC()
        counters.cb = ctypes.sizeof(counters)
        ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.windll.kernel32.GetCurrentProcess(),
                                                 ctypes.byref(counters), counters.cb)
        return round(counters.PeakWorkingSetSize / 1024 / 1024, 1)
    except Exception:
        try:
            import resource
            return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1)
        except Exception:
            return None


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", required=True)
    parser.add_argument("--out", default=str(ROOT / "artifacts" / "full_run"))
    parser.add_argument("--strategy", default="ma_5_20")
    parser.add_argument("--server-tz", default="eu-dst")
    args = parser.parse_args(argv)
    csv_path = Path(args.csv)
    if not csv_path.is_file():
        print(f"ERROR: input file not found: {csv_path}", file=sys.stderr)
        return 2
    started = time.perf_counter()
    code, payload = run_pipeline(csv_path, args.out, args.strategy, args.server_tz, "stream")
    elapsed = time.perf_counter() - started
    print("exit", code, "status", payload.get("status"))
    if code == 0:
        m = payload["metrics"]
        print("mode", payload["mode"], "trades", m["trades"], "net_pnl", m["net_pnl"],
              "win_rate", m["win_rate"], "max_dd", m["max_drawdown"])
    print("elapsed_seconds", round(elapsed, 1))
    print("peak_rss_mb", _peak_rss_mb())
    return code


if __name__ == "__main__":
    raise SystemExit(main())
