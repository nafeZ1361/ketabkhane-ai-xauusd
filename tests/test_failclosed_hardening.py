"""Fail-closed hardening regressions (Master Mission, §10.2 candidates).

Each test encodes a defect reproduced before the fix: non-finite values were
accepted at the schema, validator, config, ML and signal boundaries, where
NaN comparisons (all False) silently turned corrupt input into tradable
output. Every case here must now be rejected explicitly.
"""

import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

from xauusd_research.backtest import run_backtest
from xauusd_research.costs import BrokerProfile, UnknownSpecError
from xauusd_research.fracdiff import frac_diff_ffd, get_weights
from xauusd_research.meta_labeling import get_triple_barriers
from xauusd_research.regime import calculate_atr, is_major_session
from xauusd_research.schema import Candle, SchemaError, load_candles
from xauusd_research.strategies import StrategySpec, signals
from xauusd_research.stream import run_stream
from xauusd_research.validation import validate

BASE_TIME = datetime(2026, 1, 1, tzinfo=timezone.utc)


def candle(minute=0, close=100.0):
    return Candle(time=BASE_TIME + timedelta(minutes=minute), open=close,
                  high=close + 1.0, low=close - 1.0, close=close)


BASE_PROFILE = dict(profile_id="t", symbol="XAUUSD", contract_size=100.0, point_size=0.01,
                    tick_size=0.01, tick_value=1.0, spread_points=20.0, slippage_points=0.0,
                    commission_per_lot_round_turn=7.0, lots=0.1, min_lot=0.01, lot_step=0.01,
                    source="test")


class SchemaFiniteTests(unittest.TestCase):
    def _csv(self, rows):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        p = Path(tmp.name) / "x.csv"
        p.write_text("DATE,TIME,OPEN,HIGH,LOW,CLOSE\n" + rows, encoding="utf-8")
        return p

    def test_nan_close_rejected(self):
        p = self._csv("2026.01.01,00:00:00,100,101,99,NaN\n")
        with self.assertRaises(SchemaError):
            load_candles(p)

    def test_inf_high_rejected(self):
        p = self._csv("2026.01.01,00:00:00,100,inf,99,100\n")
        with self.assertRaises(SchemaError):
            load_candles(p)

    def test_validator_flags_nonfinite_with_distinct_times(self):
        report = validate([candle(0), candle(1, close=float("nan"))])
        self.assertTrue(report.fatal)
        self.assertIn("NON_POSITIVE_PRICE", report.codes())


class BacktestBoundaryTests(unittest.TestCase):
    def test_empty_backtest_rejected(self):
        with self.assertRaises(ValueError):
            run_backtest([], StrategySpec("ma_5_20", 5, 20))

    def test_empty_stream_rejected(self):
        with self.assertRaises(ValueError):
            run_stream([], StrategySpec("ma_5_20", 5, 20))

    def test_fast_not_below_slow_rejected(self):
        candles = [candle(i, 100.0 + i) for i in range(30)]
        with self.assertRaises(ValueError):
            signals(candles, StrategySpec("bad", 20, 5))

    def test_zero_slow_rejected(self):
        candles = [candle(i, 100.0 + i) for i in range(30)]
        with self.assertRaises(ValueError):
            signals(candles, StrategySpec("bad", 5, 0))

    def test_nan_close_rejected_by_signals(self):
        candles = [candle(i, 100.0 + i) for i in range(30)]
        candles[10] = candle(10, float("nan"))
        with self.assertRaises(ValueError):
            signals(candles, StrategySpec("ma_5_20", 5, 20))


class BrokerProfileStrictTests(unittest.TestCase):
    def test_nan_spread_rejected(self):
        with self.assertRaises(UnknownSpecError):
            BrokerProfile.from_dict({**BASE_PROFILE, "spread_points": float("nan")})

    def test_negative_lot_step_rejected(self):
        with self.assertRaises(UnknownSpecError):
            BrokerProfile.from_dict({**BASE_PROFILE, "lot_step": -0.01})

    def test_zero_tick_size_rejected(self):
        with self.assertRaises(UnknownSpecError):
            BrokerProfile.from_dict({**BASE_PROFILE, "tick_size": 0.0})

    def test_infinite_lots_rejected_as_spec_error(self):
        with self.assertRaises(UnknownSpecError):
            BrokerProfile.from_dict({**BASE_PROFILE, "lots": float("inf")})

    def test_string_number_rejected(self):
        with self.assertRaises(UnknownSpecError):
            BrokerProfile.from_dict({**BASE_PROFILE, "lots": "0.1"})

    def test_bool_rejected(self):
        with self.assertRaises(UnknownSpecError):
            BrokerProfile.from_dict({**BASE_PROFILE, "lots": True})

    def test_nan_swap_rejected(self):
        with self.assertRaises(UnknownSpecError):
            BrokerProfile.from_dict({**BASE_PROFILE, "swap_daily_pct": float("nan")})

    def test_lots_above_max_lot_rejected(self):
        with self.assertRaises(UnknownSpecError):
            BrokerProfile.from_dict({**BASE_PROFILE, "lots": 11.0, "max_lot": 10.0})

    def test_lots_within_max_lot_accepted(self):
        profile = BrokerProfile.from_dict({**BASE_PROFILE, "lots": 10.0, "max_lot": 10.0})
        self.assertEqual(profile.max_lot, 10.0)


class FracDiffStrictTests(unittest.TestCase):
    def test_nan_series_rejected(self):
        with self.assertRaises(ValueError):
            frac_diff_ffd([1.0, float("nan"), 3.0], 0.4)

    def test_nan_d_rejected_not_identity(self):
        with self.assertRaises(ValueError):
            frac_diff_ffd([1.0, 2.0, 3.0], float("nan"))

    def test_string_d_rejected(self):
        with self.assertRaises(ValueError):
            frac_diff_ffd([1.0, 2.0, 3.0], "0.4")

    def test_d_out_of_range_rejected(self):
        with self.assertRaises(ValueError):
            frac_diff_ffd([1.0, 2.0, 3.0], 0.0)
        with self.assertRaises(ValueError):
            frac_diff_ffd([1.0, 2.0, 3.0], 1.5)

    def test_negative_size_rejected(self):
        with self.assertRaises(ValueError):
            get_weights(0.4, -1)


class MetaLabelingStrictTests(unittest.TestCase):
    def setUp(self):
        self.candles = [candle(i, 100.0 + i) for i in range(10)]

    def test_negative_index_rejected(self):
        with self.assertRaises(ValueError):
            get_triple_barriers(self.candles, [-1])

    def test_nan_profit_take_rejected(self):
        with self.assertRaises(ValueError):
            get_triple_barriers(self.candles, [1], pt_points=float("nan"))

    def test_zero_point_size_rejected(self):
        with self.assertRaises(ValueError):
            get_triple_barriers(self.candles, [1], point_size=0.0)


class MLBoundaryTests(unittest.TestCase):
    def test_feedback_rejects_nan_pnl(self):
        from xauusd_research.ml_engine.feedback_loop import AdaptiveFeedbackLoop, TradeRecord
        from xauusd_research.ml_engine.regime_tree import MarketRegime

        trade = TradeRecord("t1", "2026-01-01T00:00:00Z", "2026-01-01T01:00:00Z", 1,
                            100.0, 100.0, float("nan"), float("nan"), 0.0,
                            MarketRegime.BULL_TREND, MarketRegime.BULL_TREND, 10)
        with self.assertRaises(ValueError):
            AdaptiveFeedbackLoop().diagnose_trade(trade)

    def test_feedback_rejects_negative_costs(self):
        from xauusd_research.ml_engine.feedback_loop import AdaptiveFeedbackLoop, TradeRecord
        from xauusd_research.ml_engine.regime_tree import MarketRegime

        trade = TradeRecord("t2", "2026-01-01T00:00:00Z", "2026-01-01T01:00:00Z", 1,
                            100.0, 99.0, -1.0, -1.0, -0.5,
                            MarketRegime.BULL_TREND, MarketRegime.BULL_TREND, 10)
        with self.assertRaises(ValueError):
            AdaptiveFeedbackLoop().diagnose_trade(trade)

    def test_regime_classify_nan_features_lockout(self):
        from xauusd_research.ml_engine.regime_tree import RegimeDecisionEngine, RegimeFeatures

        result = RegimeDecisionEngine().classify(RegimeFeatures(float("nan"), 0.0, 1.0, 0.0))
        self.assertEqual(result.action_gate, "CASH_LOCKOUT")
        self.assertEqual(result.risk_multiplier, 0.0)

    def test_regime_extract_rejects_nan_candle(self):
        from xauusd_research.ml_engine.regime_tree import RegimeDecisionEngine

        candles = [candle(i, 100.0 + i) for i in range(25)]
        candles[24] = candle(24, float("nan"))
        with self.assertRaises(ValueError):
            RegimeDecisionEngine().extract_features(candles, 24)

    def test_regime_engine_rejects_nan_threshold(self):
        from xauusd_research.ml_engine.regime_tree import RegimeDecisionEngine

        with self.assertRaises(ValueError):
            RegimeDecisionEngine(shock_vol_threshold=float("nan"))


class SessionBoundaryTests(unittest.TestCase):
    def test_session_window_is_half_open(self):
        self.assertTrue(is_major_session(7))
        self.assertTrue(is_major_session(19))
        self.assertFalse(is_major_session(20))
        self.assertFalse(is_major_session(6))

    def test_invalid_hour_rejected(self):
        with self.assertRaises(ValueError):
            is_major_session(24)
        with self.assertRaises(ValueError):
            is_major_session(-1)

    def test_atr_period_zero_rejected(self):
        with self.assertRaises(ValueError):
            calculate_atr([candle(i) for i in range(20)], period=0)




class AuditRegressionTests(unittest.TestCase):
    """Adversarial-audit findings (Phase 10 probes against the fixes)."""

    def test_negative_tickvol_is_fatal(self):
        bad = Candle(time=BASE_TIME + timedelta(minutes=1), open=100.0, high=101.0,
                     low=99.0, close=100.0, tickvol=-5.0)
        report = validate([candle(0), bad])
        self.assertTrue(report.fatal)
        self.assertIn("NEGATIVE_VOLUME", report.codes())

    def test_zero_tickvol_stays_legal(self):
        report = validate([candle(0), candle(1)])
        self.assertFalse(report.fatal)

    def test_profile_string_fields_must_be_strings(self):
        with self.assertRaises(UnknownSpecError):
            BrokerProfile.from_dict({**BASE_PROFILE, "profile_id": 123})
        with self.assertRaises(UnknownSpecError):
            BrokerProfile.from_dict({**BASE_PROFILE, "symbol": ["XAUUSD"]})

    def test_stream_feed_after_finish_rejected(self):
        from xauusd_research.stream import StreamingBacktester

        engine = StreamingBacktester(StrategySpec("t", 2, 4))
        for i in range(10):
            engine.feed(candle(i, 100.0 + i))
        engine.finish()
        with self.assertRaises(ValueError):
            engine.feed(candle(10, 200.0))
        with self.assertRaises(ValueError):
            engine.finish()

    def test_invalid_utf8_rejected_as_schema_error(self):
        # Audit round 2: binary garbage must surface as SchemaError from
        # the schema layer, not a raw UnicodeDecodeError.
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "bad.csv"
            p.write_bytes(b"DATE,TIME,OPEN,HIGH,LOW,CLOSE\n2026.01.01,00:00:00,100,101,99,\xff\xfe\n")
            with self.assertRaises(SchemaError):
                load_candles(p)

    def test_cli_invalid_utf8_exit_2(self):
        from xauusd_research.cli import main

        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "bad.csv"
            p.write_bytes(b"DATE,TIME,OPEN,HIGH,LOW,CLOSE\n2026.01.01,00:00:00,100,101,99,\xff\xfe\n")
            self.assertEqual(main(["run", "--csv", str(p), "--out", tmp]), 2)


if __name__ == "__main__":
    unittest.main()
