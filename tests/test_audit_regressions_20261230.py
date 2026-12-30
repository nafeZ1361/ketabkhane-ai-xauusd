"""Regression tests for the 2026-12-30 audit remediation batch.

Each test class names the audit finding (docs/GUARDIAN_AUDIT_2026-12-30.md)
it pins, so a future regression points straight back to the evidence.
"""
from __future__ import annotations

import json
import math
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

from xauusd_research.schema import Candle, SchemaError, load_candles, parse_date
from xauusd_research.validation import validate
from xauusd_research.strategies import StrategySpec, signals
from xauusd_research.meta_labeling import get_triple_barriers
from xauusd_research.fracdiff import frac_diff_ffd, get_weights
from xauusd_research.ml_engine.regime_tree import MarketRegime, RegimeDecisionEngine
from xauusd_research.ml_engine.feedback_loop import (
    AdaptiveFeedbackLoop,
    FeedbackLedger,
    TradeOutcomeDiagnosis,
)
from xauusd_research.indicators.tv_indicators import (
    _rma,
    calculate_donchian_channel,
    calculate_halftrend,
)
from xauusd_research.indicators.catalog import get_catalog
from xauusd_research.strategy_generator import generate
from xauusd_research.costs import LABEL_VERIFIED, BrokerProfile, UnknownSpecError
from validation.ledger import append as ledger_append, count as ledger_count, verify_chain
from validation.verdict import evaluate


def _candle(i, *, open_=100.0, high=None, low=None, close=None, us=0):
    high = open_ + 1.0 if high is None else high
    low = open_ - 1.0 if low is None else low
    close = open_ if close is None else close
    start = datetime(2024, 1, 1, tzinfo=timezone.utc)
    return Candle(start + timedelta(minutes=i, microseconds=us), open_, high, low, close)


def _series(closes):
    return [_candle(i, open_=float(c), close=float(c)) for i, c in enumerate(closes)]


class SchemaRegressions(unittest.TestCase):
    """F1 (short rows silently skipped), F2 (date separators)."""

    def _write(self, tmp, body):
        path = Path(tmp) / "data.csv"
        path.write_text("DATE,TIME,OPEN,HIGH,LOW,CLOSE\n" + body, encoding="utf-8")
        return path

    def test_short_row_is_fatal_not_skipped(self):
        with TemporaryDirectory() as tmp:
            path = self._write(tmp, "2024.01.01,00:00:00,10,11,9\n")
            with self.assertRaises(SchemaError):
                load_candles(path)

    def test_extra_field_row_is_fatal(self):
        with TemporaryDirectory() as tmp:
            path = self._write(tmp, "2024.01.01,00:00:00,10,11,9,10.5,999\n")
            with self.assertRaises(SchemaError):
                load_candles(path)

    def test_mixed_date_separators_rejected(self):
        with self.assertRaises(SchemaError):
            parse_date("2024.01-01")
        self.assertEqual(parse_date("2024.01.01").isoformat(), "2024-01-01")


class ValidationRegressions(unittest.TestCase):
    """F4 (sub-second gap detection collapsed by int(delta))."""

    def test_subsecond_gaps_counted(self):
        base = datetime(2024, 1, 1, tzinfo=timezone.utc)
        times = [0, 400_000, 800_000, 2_000_000]  # 0.4s spacing, then a 1.2s gap
        candles = []
        for us in times:
            t = base + timedelta(microseconds=us)
            candles.append(Candle(t, 100.0, 101.0, 99.0, 100.0))
        self.assertEqual(validate(candles).gaps, 1)


class StrategyRegressions(unittest.TestCase):
    """F5 (trend warmup fail-open), F19 (invalid specs)."""

    def test_no_bullish_entry_during_trend_warmup(self):
        closes = [10, 9, 8, 7, 20, 21, 22]
        out = signals(_series(closes), StrategySpec("t", 2, 4), trend_window=6)
        self.assertNotIn(1, out[:6])

    def test_invalid_spec_rejected_at_construction(self):
        with self.assertRaises(ValueError):
            StrategySpec("bad", 5, 0)
        with self.assertRaises(ValueError):
            StrategySpec("bad", 20, 5)


class GeneratorRegressions(unittest.TestCase):
    """F19 (non-MA specs were StrategySpec(slow=0))."""

    def test_non_executable_items_have_no_spec(self):
        for item in generate(20, seed=1):
            if item.family == "ma":
                self.assertTrue(item.executable)
                self.assertIsNotNone(item.spec)
                self.assertGreater(item.spec.slow, item.spec.fast)
            else:
                self.assertFalse(item.executable)
                self.assertIsNone(item.spec)
                self.assertTrue(item.params)


class MetaLabelingRegressions(unittest.TestCase):
    """F10 (optimistic same-bar tie-break, hardcoded point size)."""

    def _candles(self, second_high, second_low):
        start = datetime(2024, 1, 1, tzinfo=timezone.utc)
        rows = [(100.0, 101.0, 99.0, 100.0), (100.0, second_high, second_low, 100.0)]
        return [
            Candle(start + timedelta(minutes=i), o, h, l, c)
            for i, (o, h, l, c) in enumerate(rows)
        ]

    def test_same_bar_both_barriers_counts_as_stop_first(self):
        # entry 100, PT=101 (100pts*0.01), SL=99.5; bar touches both.
        events = get_triple_barriers(self._candles(102.0, 99.0), [0], pt_points=100, sl_points=50)
        self.assertEqual(events[0].barrier_hit, "stop_loss")
        self.assertEqual(events[0].label, 0)
        self.assertAlmostEqual(events[0].exit_price, 99.5)

    def test_point_size_is_a_parameter(self):
        events = get_triple_barriers(
            self._candles(102.0, 100.0), [0], pt_points=10, sl_points=50, point_size=0.1
        )
        self.assertEqual(events[0].barrier_hit, "profit_take")
        self.assertAlmostEqual(events[0].exit_price, 101.0)
        with self.assertRaises(ValueError):
            get_triple_barriers(self._candles(102.0, 100.0), [0], point_size=0)


class FracDiffRegressions(unittest.TestCase):
    """F11 (unvalidated d/thres)."""

    def test_invalid_inputs_raise(self):
        for bad_d in (-0.1, 1.5, math.nan, math.inf):
            with self.assertRaises(ValueError):
                frac_diff_ffd([1.0, 2.0, 3.0], d=bad_d)
            with self.assertRaises(ValueError):
                get_weights(bad_d, 3)
        for bad_thres in (0, -1e-4, 1.5, math.nan):
            with self.assertRaises(ValueError):
                frac_diff_ffd([1.0, 2.0, 3.0], d=0.4, thres=bad_thres)

    def test_empty_series_returns_empty(self):
        self.assertEqual(frac_diff_ffd([], d=0.4), [])


class RegimeRegressions(unittest.TestCase):
    """F12 (warmup defaults classified as CHOPPY_RANGE)."""

    def test_insufficient_history_is_explicit_unknown(self):
        candles = _series([100.0 + i * 0.5 for i in range(40)])
        engine = RegimeDecisionEngine()
        self.assertIsNone(engine.extract_features(candles, 19))
        self.assertIsNotNone(engine.extract_features(candles, 20))
        series = engine.evaluate_series(candles)
        for warmup in series[:20]:
            self.assertEqual(warmup.regime, MarketRegime.UNKNOWN)
            self.assertEqual(warmup.risk_multiplier, 0.0)
            self.assertEqual(warmup.action_gate, "INSUFFICIENT_HISTORY")


class FeedbackRegressions(unittest.TestCase):
    """F13 (adapt_parameters ratcheted on every call)."""

    def test_adapt_parameters_is_idempotent(self):
        ledger = FeedbackLedger()
        for i in range(3):
            ledger.record(TradeOutcomeDiagnosis(
                trade_id=f"C{i}", pnl=-1.0, error_category="CHOP_WHIPSAW",
                root_cause="x", adaptive_recommendation="y"))
        ledger.record(TradeOutcomeDiagnosis(
            trade_id="N0", pnl=1.0, error_category="NONE",
            root_cause="x", adaptive_recommendation="y"))
        loop = AdaptiveFeedbackLoop(ledger=ledger)
        first = loop.adapt_parameters()
        snapshot = (first.min_trend_confidence, first.atr_stop_multiplier, first.chop_size_reduction)
        second = loop.adapt_parameters()
        self.assertEqual(
            snapshot,
            (second.min_trend_confidence, second.atr_stop_multiplier, second.chop_size_reduction),
        )
        # One step from base (0.65 + 0.05), never 0.75 by re-calling.
        self.assertAlmostEqual(second.min_trend_confidence, 0.70)


class IndicatorRegressions(unittest.TestCase):
    """F14 (_rma lookahead), F16 (HalfTrend), F17 (Donchian), F18 (catalog)."""

    def test_rma_short_series_is_causal(self):
        self.assertEqual(_rma([10.0, 20.0, 30.0], 10), [10.0, 15.0, 20.0])

    def test_rma_prefix_never_repaints(self):
        values = [float((i * 37) % 11) + i * 0.1 for i in range(40)]
        full = _rma(values, 5)
        self.assertEqual(_rma(values[:25], 5), full[:25])

    def test_halftrend_starts_indeterminate_and_can_flip_bull(self):
        down = [_candle(i, open_=100.0 - i) for i in range(10)]
        ht = calculate_halftrend(down)
        self.assertEqual(ht[0].trend, 0)
        gap_up = [
            _candle(0, open_=100.0, high=101.0, low=99.0, close=100.0),
            _candle(1, open_=100.0, high=101.0, low=99.0, close=100.0),
            _candle(2, open_=102.0, high=103.0, low=101.0, close=102.0),
            _candle(3, open_=103.0, high=104.0, low=102.0, close=103.5),
        ]
        ht_up = calculate_halftrend(gap_up)
        self.assertTrue(any(r.trend == 1 for r in ht_up))

    def test_donchian_uses_preceding_bars_only(self):
        candles = [
            _candle(0, open_=7.0, high=10.0, low=5.0, close=7.0),
            _candle(1, open_=15.0, high=20.0, low=4.0, close=15.0),
        ]
        don = calculate_donchian_channel(candles, length=10)
        self.assertEqual((don[1].upper, don[1].lower), (10.0, 5.0))
        self.assertTrue(don[1].breakout_bull)

    def test_alphatrend_is_not_claimed_verified(self):
        entry = [c for c in get_catalog() if c.id == "tv_kivanc_alphatrend"][0]
        self.assertEqual(entry.status, "UNVERIFIED_PENDING_AUDIT")
        self.assertIsNone(entry.implementation_fn)


class CostRegressions(unittest.TestCase):
    """F7 (tick_value unused), F8 (self-declared verified)."""

    BASE = dict(
        profile_id="t", symbol="XAUUSD", contract_size=100.0, point_size=0.01,
        tick_size=0.01, tick_value=1.0, spread_points=20.0, slippage_points=0.0,
        commission_per_lot_round_turn=7.0, lots=0.1, min_lot=0.01, lot_step=0.01,
        verified=False, source="unit-test",
    )

    def profile(self, **overrides):
        data = dict(self.BASE)
        data.update(overrides)
        return BrokerProfile.from_dict(data)

    def test_inconsistent_tick_value_rejected(self):
        with self.assertRaises(UnknownSpecError):
            self.profile(tick_value=2.0)

    def test_verified_requires_provenance_ref(self):
        with self.assertRaises(UnknownSpecError):
            self.profile(verified=True)
        ok = self.profile(verified=True, verification_ref="ev-1@sha256:" + "a" * 64)
        self.assertEqual(ok.label, LABEL_VERIFIED)


class LedgerRegressions(unittest.TestCase):
    """F23 (whole-file reload per append), F29 (no tamper test)."""

    def test_chain_verifies_and_tampering_is_detected(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "ledger.jsonl"
            for n in range(3):
                ledger_append({"n": n}, path=path)
            self.assertEqual(ledger_count(path), 3)
            self.assertTrue(verify_chain(path))
            lines = path.read_text(encoding="utf-8").splitlines()
            row = json.loads(lines[1])
            row["n"] = 999
            lines[1] = json.dumps(row, ensure_ascii=False)
            path.write_text("\n".join(lines) + "\n", encoding="utf-8")
            self.assertFalse(verify_chain(path))

    def test_malformed_tail_fails_closed(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "ledger.jsonl"
            path.write_text('{"not": "a ledger row"}\n', encoding="utf-8")
            with self.assertRaises(ValueError):
                ledger_append({"n": 1}, path=path)


class VerdictRegressions(unittest.TestCase):
    """F29 (no boundary tests for verdict.evaluate)."""

    def test_boundaries(self):
        kw = {"min_trades": 30, "pf_min": 1.0, "dd_max": 1000.0}
        self.assertEqual(
            evaluate({"trades": 29, "profit_factor": 2.0, "max_drawdown": 1.0}, **kw),
            "INSUFFICIENT_EVIDENCE",
        )
        self.assertEqual(
            evaluate({"trades": 30, "profit_factor": 1.0, "max_drawdown": 1.0}, **kw),
            "FAIL",
        )
        self.assertEqual(
            evaluate({"trades": 30, "profit_factor": None, "max_drawdown": 1.0}, **kw),
            "FAIL",
        )
        self.assertEqual(
            evaluate({"trades": 30, "profit_factor": 1.5, "max_drawdown": 1000.1}, **kw),
            "FAIL",
        )
        self.assertEqual(
            evaluate({"trades": 30, "profit_factor": 1.5, "max_drawdown": 1000.0}, **kw),
            "PASS",
        )


if __name__ == "__main__":
    unittest.main()
