"""Tests for the pre-registered Donchian breakout family and config/risk.yaml wiring."""

import json
import random
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path

from xauusd_research.backtest import run_backtest
from xauusd_research.cli import run_pipeline
from xauusd_research.risk import (DEFAULT_PATH, RiskConfig, RiskState,
                                  load_risk_config, parse_risk_text)
from xauusd_research.schema import Candle
from xauusd_research.strategies import (StrategySpec, breakout_signals,
                                        breakout_specs, signals)
from xauusd_research.strategy_generator import EXECUTABLE_FAMILIES, generate
from xauusd_research.stream import run_stream

ROOT = Path(__file__).resolve().parents[1]


def _candles(n=3500, seed=7):
    rng = random.Random(seed)
    price = 1800.0
    out = []
    for i in range(n):
        drift = rng.uniform(-1.5, 1.5)
        price += drift
        out.append(Candle(datetime(2024, 1, 1) + timedelta(minutes=i),
                          price, price + 0.6, price - 0.6, price + drift * 0.2))
    return out


class TestBreakoutSignals(unittest.TestCase):
    def test_prereg_grid_has_nine_combos(self):
        specs = breakout_specs()
        self.assertEqual(len(specs), 9)
        self.assertEqual({(s.fast, s.slow) for s in specs},
                         {(n, m) for n in (20, 50, 100) for m in (10, 20, 50)})
        self.assertTrue(all(s.kind == "breakout" for s in specs))

    def test_entry_above_prior_high_and_exit_below_prior_low(self):
        base = [Candle(datetime(2024, 1, 1) + timedelta(minutes=i), 100, 101, 99, 100)
                for i in range(3)]
        breakout = Candle(base[-1].time + timedelta(minutes=1), 100, 103, 100, 102.5)
        breakdown = Candle(breakout.time + timedelta(minutes=1), 100, 100, 96, 97)
        spec = StrategySpec("bo_3_2", 3, 2, kind="breakout")
        sig = signals(base + [breakout, breakdown], spec)
        self.assertEqual(sig[3], 1)
        self.assertEqual(sig[4], -1)
        self.assertEqual(sig[:3], [0, 0, 0])

    def test_lookback_warmup_emits_no_signal(self):
        spec = StrategySpec("bo_20_10", 20, 10, kind="breakout")
        cs = _candles(15, seed=1)
        self.assertEqual(breakout_signals(cs, spec), [0] * len(cs))

    def test_trend_filter_blocks_breakout_below_trend(self):
        # 20-bar gentle downtrend, then a fresh 3-bar breakout that is still far
        # below the 20-bar trend SMA: without the filter the breakout enters,
        # with trend_window=20 the entry is blocked (same convention as MA).
        base = [Candle(datetime(2024, 1, 1) + timedelta(minutes=i),
                       400 - 2 * i, 400 - 2 * i + 1, 400 - 2 * i - 1, 400 - 2 * i)
                for i in range(20)]
        channel_high = max(c.high for c in base[-3:])  # bars 17,18,19 highs
        breakout_close = channel_high + 0.5
        breakout = Candle(base[-1].time + timedelta(minutes=1),
                          base[-1].close, breakout_close + 0.5, base[-1].close,
                          breakout_close)
        spec = StrategySpec("bo_3_2", 3, 2, kind="breakout")
        no_filter = signals(base + [breakout], spec)
        self.assertEqual(no_filter[20], 1)
        filtered = signals(base + [breakout], spec, trend_window=20)
        self.assertEqual(filtered[20], 0)

    def test_bad_lookbacks_raise(self):
        with self.assertRaises(ValueError):
            breakout_signals(_candles(5), StrategySpec("x", 0, 10, kind="breakout"))


class TestBreakoutParity(unittest.TestCase):
    def test_batch_and_stream_agree_for_all_nine_specs(self):
        cs = _candles()
        for spec in breakout_specs():
            batch = run_backtest(cs, spec)
            stream = run_stream(cs, spec)
            self.assertEqual(batch.metrics, stream.metrics, spec.name)
            self.assertEqual([(t.entry_time, t.exit_time, t.pnl) for t in batch.trades],
                             [(t.entry_time, t.exit_time, t.pnl) for t in stream.trades],
                             spec.name)

    def test_generator_marks_breakout_executable(self):
        self.assertIn("breakout", EXECUTABLE_FAMILIES)
        gen = generate(40, seed=11)
        bo = [g for g in gen if g.family == "breakout"]
        self.assertTrue(bo)
        self.assertTrue(all(g.executable for g in bo))
        self.assertTrue(all(g.spec.kind == "breakout" for g in bo))
        self.assertEqual({(g.spec.fast, g.spec.slow) for g in bo}
                         <= {(n, m) for n in (20, 50, 100) for m in (10, 20, 50)}, True)


class TestRiskConfig(unittest.TestCase):
    def test_repo_config_is_loaded(self):
        cfg = load_risk_config(DEFAULT_PATH)
        self.assertEqual(cfg.daily_loss_limit_pct, 2.0)
        self.assertEqual(cfg.max_trades_per_day, 10)
        self.assertEqual(cfg.max_spread_points, 50.0)
        self.assertEqual(cfg.daily_loss_limit(10000.0), 200.0)

    def test_parse_rejects_malformed_and_missing(self):
        with self.assertRaises(ValueError):
            parse_risk_text("daily_loss_limit_pct: abc\n")
        with self.assertRaises(ValueError):
            parse_risk_text("no colon here\n")
        with self.assertRaises(ValueError):
            load_risk_config("/nonexistent/risk.yaml")
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "risk.yaml"
            p.write_text("daily_loss_limit_pct: 2.0\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                load_risk_config(p)
            p.write_text("daily_loss_limit_pct: -1\nmax_trades_per_day: 1\nmax_spread_points: 1\n",
                         encoding="utf-8")
            with self.assertRaises(ValueError):
                load_risk_config(p)

    def test_daily_loss_cap_blocks_new_entries(self):
        state = RiskState(RiskConfig(1.0, 100, 1000.0), initial_equity=100.0)
        t = datetime(2024, 1, 1, 10, 0)
        self.assertTrue(state.entry_allowed(t))
        state.record_trade(t, -1.5)  # loss > 1% of 100
        self.assertFalse(state.entry_allowed(t))
        self.assertTrue(state.entry_allowed(t + timedelta(days=1)))  # new day resets

    def test_max_trades_per_day_and_spread_gate(self):
        cfg = RiskConfig(100.0, 1, 5.0)
        state = RiskState(cfg, initial_equity=10000.0)
        t = datetime(2024, 1, 1, 10, 0)
        self.assertFalse(state.entry_allowed(t, spread_points=6.0))
        self.assertTrue(state.entry_allowed(t, spread_points=5.0))
        state.record_trade(t, 1.0)
        self.assertFalse(state.entry_allowed(t))
        self.assertTrue(state.entry_allowed(t + timedelta(days=1)))

    def test_risk_caps_trades_and_keeps_engine_parity(self):
        cs = _candles()
        spec = StrategySpec("bo_20_10", 20, 10, kind="breakout")
        base = run_backtest(cs, spec)
        self.assertGreater(len(base.trades), 2)
        capped = run_backtest(cs, spec, risk=RiskConfig(99.0, 1, 1000.0))
        per_day = {}
        for t in capped.trades:
            per_day[t.entry_time.date()] = per_day.get(t.entry_time.date(), 0) + 1
        self.assertTrue(all(v <= 1 for v in per_day.values()))
        self.assertLess(len(capped.trades), len(base.trades))
        stream = run_stream(cs, spec, risk=RiskConfig(99.0, 1, 1000.0))
        self.assertEqual(capped.metrics, stream.metrics)

    def test_spread_gate_skips_wide_spread_entry(self):
        cs = _candles(600, seed=3)
        spec = StrategySpec("bo_20_10", 20, 10, kind="breakout")
        dirty = [Candle(c.time, c.open, c.high, c.low, c.close, c.tickvol, c.volume, 80.0)
                 for c in cs]
        blocked = run_backtest(dirty, spec, risk=RiskConfig(99.0, 100, 50.0))
        self.assertEqual(blocked.trades, [])
        self.assertGreater(len(run_backtest(cs, spec).trades), 0)


class TestCliRisk(unittest.TestCase):
    def test_cli_with_risk_config_and_breakout_strategy(self):
        fixture = ROOT / "tests" / "fixtures" / "synthetic_500.csv"
        with tempfile.TemporaryDirectory() as d:
            code, payload = run_pipeline(fixture, d, "bo_20_10", mode="memory",
                                         risk_config=str(DEFAULT_PATH), initial_equity=5000.0)
            self.assertEqual(code, 0)
            self.assertEqual(payload["strategy"], "bo_20_10")
            self.assertIn("risk_config", payload)
            self.assertEqual(payload["initial_equity"], 5000.0)
            summary = json.loads((Path(d) / "summary.json").read_text(encoding="utf-8"))
            self.assertEqual(summary["kind"], "breakout")
            code2, payload2 = run_pipeline(fixture, d + "/b", "bo_20_10", mode="stream",
                                           risk_config=str(DEFAULT_PATH), initial_equity=5000.0)
            self.assertEqual(code2, 0)
            self.assertEqual(payload2["metrics"], payload["metrics"])

    def test_cli_bad_risk_config_raises_value_error(self):
        fixture = ROOT / "tests" / "fixtures" / "synthetic_500.csv"
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                run_pipeline(fixture, d, "ma_5_20", mode="memory",
                             risk_config=str(Path(d) / "missing.yaml"))


if __name__ == "__main__":
    unittest.main()
