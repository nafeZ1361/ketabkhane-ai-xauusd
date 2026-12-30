# XAUUSD AI Bot — Final Engineering Package (Independent Implementation)

⚠️ **Read first — provenance & safety**

- This package is a **new, independent** MetaTrader 5 Expert Advisor written for this repository.
  The files named `XAUUSD_AI_Bot(1).mq5` / `XAUUSD_AI_Bot.ex5` were **not found** in the GitHub
  repository (any branch/commit) or in the task input. Evidence: `reports/PROVENANCE.md`.
  Nothing here is claimed to be a fix of, or to match, those files.
- `InpEnableLiveTrading = false` by default → **signal-only mode; no orders are sent** until a
  user deliberately enables it after compiling and validating (see below).
- `COMPILE_STATUS = NOT_VERIFIED` — no MetaEditor exists in the audit sandbox, so **no `.ex5`
  is shipped** (`compiled/` is intentionally empty of binaries). Do not trade with this EA until
  it compiles cleanly and passes Strategy Tester validation.
- `ScorePercent` is an **uncalibrated model score, not a probability** of a profitable trade.

## Contents

```
XAUUSD_AI_Bot_Final/
├── src/XAUUSD_AI_Bot_Final.mq5     # independent EA source (1,782 lines)
├── compiled/                       # .ex5 goes here ONLY after a real MetaEditor build
├── reports/
│   ├── PROVENANCE.md               # search evidence: originals not in repo/input
│   ├── FINAL_ENGINEERING_AUDIT.md  # architecture, verified/rejected issues, 3 status axes
│   ├── BUGFIX_CHANGELOG.md
│   ├── RISK_MANAGEMENT_AUDIT.md
│   ├── TEST_REPORT.md              # all 34 mandated scenarios with honest statuses
│   ├── STRATEGY_VALIDATION.md      # NOT_VERIFIED: no tester/data here; protocol to run
│   └── KNOWN_LIMITATIONS.md
├── tools/check_sha256sums.py  # verify SHA256SUMS.txt (drift check)
├── tests/                          # python reference-model + static source tests (105, all PASS)
├── SHA256SUMS.txt
└── README.md
```

## Safety design (summary)

Equity-based lots via `OrderCalcProfit`, floored **down** to the broker volume step, rejected
(not defaulted) when invalid/below minimum; aggregate risk over open + pending orders checked
before sending; `OrderCheck` + retcode verification on every send path (market, pending,
partial close, SL/TP modify); fail-closed filters (spread, correlation, news, session, halt
states); volume-safe partial closes with persisted stages; restart recovery via GlobalVariables
(peak/day-start equity, loss streak, halt, per-position initial risk/volume/stage); circuit
breaker counts only fully-closed positions using net P/L including commission/swap/fee.
All signals use **closed bars only**; the breakout range excludes the signal bar.

## Install & validate (required before any use)

1. Open MetaEditor (MT5), compile `src/XAUUSD_AI_Bot_Final.mq5`, fix any errors/warnings,
   archive the compile log, and place the produced `.ex5` in `compiled/`.
2. Run the Python tests (reference model + static checks — they do **not** execute MQL5):
   `python -m pytest tests/ -q` → expect `105 passed`.
3. In Strategy Tester: use real-tick modelling, realistic spread/commission/swap, symbol
   XAUUSD, and record the full report — separate engineering correctness from profitability.
4. Only then consider enabling `InpEnableLiveTrading` — and only on an account/environment
   you are authorised to trade. This package does not connect to any account.

## Default risk settings (in source inputs)

Risk/trade 0.5% equity · max aggregate 2% · max 3 positions / 2 pending / 2 same-direction ·
daily-loss halt 2% · peak-drawdown halt 5% · loss-streak halt after 3 (24h) ·
SL = 2×ATR, TP = 1.5R · live trading **OFF**, pending orders **OFF**, all protective
optional filters **OFF by default** (turning one on makes it fail-closed when data is missing).

## Status

- `ENGINEERING_COMPLETION`: complete independent source + docs + passing reference/static
  tests; **conditional on successful MetaEditor compilation** (currently NOT_VERIFIED).
- `TEST_VALIDATION`: 105/105 PASS in declared scope; MQL5 execution/Tester = BLOCKED here.
- `TRADING_READINESS`: **NOT_READY** — no compile, no valid backtest, no profitability proof.
