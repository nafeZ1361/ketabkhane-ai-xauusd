# 10 — Performance Report

- Implementation commit described: `3058c17fcab7adfb993c960a6db608d70ee86772`
- Verdict: `PASS_WITH_BLOCKERS` for a small synthetic benchmark; large-data performance `NOT_RUN`.

## Reproducible synthetic measurement

Command from the repository root: `python "ایجنت/xauusd-guardian/evidence/final-delivery-20261227/verification/reproduce_synthetic.py" --output-dir "ایجنت/xauusd-guardian/evidence/final-delivery-20261227/verification"`. It runs 20 `run_pipeline` iterations per mode on `tests/fixtures/synthetic_500.csv`, strategy `ma_5_20`, `trend_window=20`, profile `config/scenario_s3.json`, with temporary output directories.

| Mode | Iterations | Median seconds | Min | Max |
|---|---:|---:|---:|---:|
| memory | 20 | 0.005382 | 0.004993 | 0.006338 |
| stream | 20 | 0.005976 | 0.005760 | 0.008195 |

Python 3.11.2 on Linux; maximum RSS of the benchmark process was 19,932 KiB. Each run produced 17 synthetic trades. Full values and the exact reproduction command are in `verification/performance.json`; the script and its output are in `verification/reproduce_synthetic.py` and `verification/reproduce_synthetic.stdout.log`.

No optimization was made and no throughput claim is made for real M1 datasets. Memory/stream correctness was separately checked by byte-identical artifacts in `verification/end_to_end.json`. Large-file runtime, memory, database, API latency, and ML training benchmarks remain `NOT_RUN` because the required data and pipeline are absent. RSS is a process-level Linux measurement, not a Windows or universal memory guarantee.
