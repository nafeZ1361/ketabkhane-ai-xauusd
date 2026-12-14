# Coverage report (line coverage, stdlib tracer)

Scope: `src/xauusd_research/**/*.py` and `validation/*.py` (main + worker threads).

| module | covered | statements | missing lines |
|---|---|---|---|
| src/xauusd_research/__init__.py | 2 | 2 |  |
| src/xauusd_research/backtest.py | 74 | 74 |  |
| src/xauusd_research/cli.py | 84 | 88 | 45, 95, 96, 97 |
| src/xauusd_research/costs.py | 88 | 90 | 58, 68 |
| src/xauusd_research/fracdiff.py | 16 | 16 |  |
| src/xauusd_research/indicators/__init__.py | 4 | 4 |  |
| src/xauusd_research/indicators/catalog.py | 373 | 373 |  |
| src/xauusd_research/indicators/tv_indicators.py | 313 | 350 | 79, 85, 86, 98, 108, 132, 183, 184, 188, 189, 190, 192 |
| src/xauusd_research/meta_labeling.py | 40 | 41 | 30 |
| src/xauusd_research/ml_engine/__init__.py | 4 | 4 |  |
| src/xauusd_research/ml_engine/feedback_loop.py | 113 | 123 | 65, 132, 133, 134, 135, 136, 137, 149, 157, 158 |
| src/xauusd_research/ml_engine/regime_tree.py | 100 | 116 | 82, 106, 129, 130, 131, 132, 133, 134, 135, 138, 139, 140 |
| src/xauusd_research/regime.py | 18 | 19 | 11 |
| src/xauusd_research/report.py | 44 | 44 |  |
| src/xauusd_research/schema.py | 100 | 100 |  |
| src/xauusd_research/strategies.py | 42 | 42 |  |
| src/xauusd_research/strategy_generator.py | 47 | 49 | 33, 63 |
| src/xauusd_research/stream.py | 72 | 72 |  |
| src/xauusd_research/timezones.py | 48 | 49 | 58 |
| src/xauusd_research/ui/__init__.py | 1 | 1 |  |
| src/xauusd_research/ui/__main__.py | 0 | 19 | 1, 3, 5, 7, 10, 11, 12, 13, 14, 15, 16, 17 |
| src/xauusd_research/ui/server.py | 211 | 232 | 58, 65, 88, 96, 102, 164, 165, 166, 167, 168, 169, 183 |
| src/xauusd_research/validation.py | 71 | 72 | 72 |
| validation/__init__.py | 1 | 1 |  |
| validation/ledger.py | 22 | 22 |  |
| validation/splits.py | 44 | 44 |  |
| validation/stats.py | 255 | 276 | 104, 122, 126, 152, 156, 223, 225, 252, 253, 273, 289, 291 |
| validation/verdict.py | 7 | 12 | 12, 13, 14, 15, 16 |
| **total** | **2194** | **2335** | |

- total coverage: 93.96%
- threshold: 80%
- tests: 153, failures: 0, errors: 0
