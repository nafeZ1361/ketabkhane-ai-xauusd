"""Rule-based Market Regime Classifier for XAUUSD.

Classifies market state into:
- BULL_TREND
- BEAR_TREND
- CHOPPY_RANGE
- VOLATILITY_SHOCK

Provides probabilistic confidence, risk multipliers, and strategy gating.
"""
from __future__ import annotations
import math
from dataclasses import dataclass
from enum import Enum
from typing import Sequence
from xauusd_research.schema import Candle


class MarketRegime(str, Enum):
    BULL_TREND = "BULL_TREND"
    BEAR_TREND = "BEAR_TREND"
    CHOPPY_RANGE = "CHOPPY_RANGE"
    VOLATILITY_SHOCK = "VOLATILITY_SHOCK"


@dataclass(frozen=True)
class RegimeFeatures:
    volatility_ratio: float  # Current 14-period ATR / 50-period ATR
    slope_norm: float        # Normalized price slope over 20 bars
    range_compression: float # (Highest - Lowest) / ATR
    autocorr_lag1: float     # 1-lag return autocorrelation (-1 to +1)


@dataclass(frozen=True)
class RegimeClassification:
    regime: MarketRegime
    confidence: float        # 0.0 to 1.0
    risk_multiplier: float   # Recommended position sizing factor (e.g. 0.0 in shock, 1.0 in clean trend)
    action_gate: str         # "ALLOW_TREND" | "ALLOW_RANGE" | "RESTRICT_SIZE" | "CASH_LOCKOUT"
    features: RegimeFeatures


class RegimeDecisionEngine:
    """Deterministic rule-based regime classifier; thresholds are not empirically calibrated."""

    def __init__(
        self,
        shock_vol_threshold: float = 1.85,
        trend_slope_threshold: float = 0.0015,
        chop_autocorr_threshold: float = -0.15,
    ) -> None:
        for _name, _value in (("shock_vol_threshold", shock_vol_threshold),
                              ("trend_slope_threshold", trend_slope_threshold),
                              ("chop_autocorr_threshold", chop_autocorr_threshold)):
            if isinstance(_value, bool) or not isinstance(_value, (int, float)) or not math.isfinite(float(_value)):
                raise ValueError(f"{_name} must be finite, got {_value!r}")
        if shock_vol_threshold <= 0:
            raise ValueError("shock_vol_threshold must be positive")
        self.shock_vol_threshold = shock_vol_threshold
        self.trend_slope_threshold = trend_slope_threshold
        self.chop_autocorr_threshold = chop_autocorr_threshold

    def extract_features(self, candles: Sequence[Candle], index: int) -> RegimeFeatures:
        if isinstance(index, bool) or not isinstance(index, int) or index < 0 or index >= len(candles):
            raise ValueError(f"index must identify an existing candle, got {index!r}")
        for _c in candles[max(0, index - 50): index + 1]:
            if not all(math.isfinite(v) for v in (_c.open, _c.high, _c.low, _c.close)):
                raise ValueError("non-finite candle values in regime feature window")
            if _c.high < _c.low or _c.open <= 0 or _c.close <= 0:
                raise ValueError("invalid OHLC geometry in regime feature window")
        if index < 50:
            # A 51-bar long-volatility window is required. Unknown warmup state
            # is represented as non-finite so classify() enforces CASH_LOCKOUT.
            return RegimeFeatures(math.nan, math.nan, math.nan, math.nan)

        # 1. True-range ratio (15-bar ATR / 51-bar ATR), including gaps.
        def mean_true_range(start: int, end: int) -> float:
            values = []
            for i in range(start, end + 1):
                candle = candles[i]
                previous_close = candles[i - 1].close if i > 0 else candle.open
                values.append(max(
                    candle.high - candle.low,
                    abs(candle.high - previous_close),
                    abs(candle.low - previous_close),
                ))
            return sum(values) / len(values)

        tr_short = mean_true_range(index - 14, index)
        tr_long = mean_true_range(index - 50, index)
        vol_ratio = tr_short / tr_long if tr_long > 0 else 1.0

        # 2. Normalized slope over 20 bars
        window = candles[max(0, index - 20): index + 1]
        n = len(window)
        closes = [c.close for c in window]
        mean_p = sum(closes) / n
        if n >= 2 and mean_p > 0:
            sum_x = n * (n - 1) / 2.0
            sum_xx = n * (n - 1) * (2 * n - 1) / 6.0
            sum_y = sum(closes)
            sum_xy = sum(i * closes[i] for i in range(n))
            denom = (n * sum_xx - sum_x * sum_x)
            slope = (n * sum_xy - sum_x * sum_y) / denom if abs(denom) > 1e-12 else 0.0
            slope_norm = slope / mean_p
        else:
            slope_norm = 0.0

        # 3. Range compression
        highest = max(c.high for c in window)
        lowest = min(c.low for c in window)
        range_span = highest - lowest
        range_comp = range_span / tr_short if tr_short > 0 else 1.0

        # 4. Return autocorrelation (lag-1)
        returns = [
            (window[k].close - window[k - 1].close) / window[k - 1].close
            for k in range(1, n)
            if window[k - 1].close > 0
        ]
        if len(returns) >= 5:
            mean_r = sum(returns) / len(returns)
            devs = [r - mean_r for r in returns]
            var = sum(d * d for d in devs)
            if var > 1e-12:
                cov = sum(devs[k] * devs[k - 1] for k in range(1, len(devs)))
                autocorr = cov / var
            else:
                autocorr = 0.0
        else:
            autocorr = 0.0

        return RegimeFeatures(
            volatility_ratio=round(vol_ratio, 4),
            slope_norm=round(slope_norm, 6),
            range_compression=round(range_comp, 4),
            autocorr_lag1=round(autocorr, 4),
        )

    def classify(self, features: RegimeFeatures) -> RegimeClassification:
        if not all(math.isfinite(v) for v in (features.volatility_ratio, features.slope_norm,
                                              features.range_compression, features.autocorr_lag1)):
            # Unknown/corrupt features must never yield a tradable gate.
            return RegimeClassification(
                regime=MarketRegime.VOLATILITY_SHOCK,
                confidence=0.99,
                risk_multiplier=0.0,
                action_gate="CASH_LOCKOUT",
                features=features,
            )
        # Node 1: Volatility Shock check (High risk flash event / NFP / CPI)
        if features.volatility_ratio >= self.shock_vol_threshold:
            conf = min(0.99, 0.70 + (features.volatility_ratio - self.shock_vol_threshold) * 0.2)
            return RegimeClassification(
                regime=MarketRegime.VOLATILITY_SHOCK,
                confidence=round(conf, 3),
                risk_multiplier=0.0,
                action_gate="CASH_LOCKOUT",
                features=features,
            )

        # Node 2: Directional Trend branches
        if features.slope_norm > self.trend_slope_threshold:
            conf = min(0.95, 0.65 + abs(features.slope_norm) * 50.0)
            return RegimeClassification(
                regime=MarketRegime.BULL_TREND,
                confidence=round(conf, 3),
                risk_multiplier=1.0,
                action_gate="ALLOW_TREND",
                features=features,
            )
        elif features.slope_norm < -self.trend_slope_threshold:
            conf = min(0.95, 0.65 + abs(features.slope_norm) * 50.0)
            return RegimeClassification(
                regime=MarketRegime.BEAR_TREND,
                confidence=round(conf, 3),
                risk_multiplier=1.0,
                action_gate="ALLOW_TREND",
                features=features,
            )

        # Node 3: Choppy / Mean-Reverting Range
        conf = 0.75 if features.autocorr_lag1 < self.chop_autocorr_threshold else 0.60
        return RegimeClassification(
            regime=MarketRegime.CHOPPY_RANGE,
            confidence=round(conf, 3),
            risk_multiplier=0.4,
            action_gate="ALLOW_RANGE",
            features=features,
        )

    def evaluate_series(self, candles: Sequence[Candle]) -> list[RegimeClassification]:
        """Classifies each candle sequentially with non-repainting historical memory."""
        results: list[RegimeClassification] = []
        for i in range(len(candles)):
            feat = self.extract_features(candles, i)
            clf = self.classify(feat)
            results.append(clf)
        return results
