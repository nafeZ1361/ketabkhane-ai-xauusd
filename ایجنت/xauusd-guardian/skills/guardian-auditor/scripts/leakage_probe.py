"""Leakage probe: a future-peek feature must beat a causal feature by construction."""

from __future__ import annotations

import json

import numpy as np


def main() -> int:
    rng = np.random.default_rng(42)
    ret = rng.normal(0, 1, 5000)
    future = np.roll(ret, -1)[:-1]
    causal = ret[:-1]
    target = ret[1:]
    peek_corr = float(np.corrcoef(future[:-1], target[:-1])[0, 1])
    causal_corr = float(np.corrcoef(causal[:-1], target[:-1])[0, 1])
    ok = peek_corr > 0.9 and abs(causal_corr) < 0.2
    print(json.dumps({"status": "PASS" if ok else "FAIL", "peek_corr": peek_corr, "causal_corr": causal_corr}))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
