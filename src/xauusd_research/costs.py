"""Broker cost model: spread, fixed slippage and a daily swap assumption.

A cost profile is data, not a guess: every field must come from a documented
source. Missing values are rejected instead of defaulted.
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass
from pathlib import Path

REQUIRED_NUMERIC = (
    "contract_size", "point_size", "tick_size", "tick_value",
    "spread_points", "slippage_points", "commission_per_lot_round_turn",
    "lots", "min_lot", "lot_step",
)

LABEL_NO_COSTS = "NO_TRADING_COSTS"
LABEL_PROVISIONAL = "PROVISIONAL_COST_SCENARIO"
LABEL_VERIFIED = "VERIFIED_COSTS"


class UnknownSpecError(ValueError):
    """Raised when a broker specification is absent or incomplete."""


@dataclass(frozen=True)
class BrokerProfile:
    profile_id: str
    symbol: str
    contract_size: float
    point_size: float
    tick_size: float
    tick_value: float
    spread_points: float
    slippage_points: float
    commission_per_lot_round_turn: float
    lots: float
    min_lot: float
    lot_step: float
    verified: bool
    source: str
    swap_daily_pct: float = 0.0
    max_lot: float | None = None

    @classmethod
    def from_dict(cls, data: dict) -> "BrokerProfile":
        missing = [key for key in REQUIRED_NUMERIC if data.get(key) is None]
        for key in ("profile_id", "symbol", "source"):
            value = data.get(key)
            if not isinstance(value, str) or not value.strip():
                # str(...) coercion would silently turn 123 into "123" and a
                # list into its repr; identity fields must be real strings.
                missing.append(key)
        if missing:
            raise UnknownSpecError(
                "broker specification is incomplete, refusing to guess: " + ", ".join(sorted(set(missing)))
            )
        values = {}
        for key in REQUIRED_NUMERIC:
            raw = data[key]
            if isinstance(raw, bool) or not isinstance(raw, (int, float)):
                raise UnknownSpecError(f"{key} must be a JSON number, got {type(raw).__name__}")
            number = float(raw)
            if not math.isfinite(number):
                raise UnknownSpecError(f"{key} must be finite, got {number!r}")
            values[key] = number
        if (values["contract_size"] <= 0 or values["point_size"] <= 0 or values["tick_size"] <= 0
                or values["tick_value"] <= 0 or values["lots"] <= 0 or values["min_lot"] <= 0
                or values["lot_step"] <= 0):
            raise UnknownSpecError(
                "contract_size, point_size, tick_size, tick_value, lots, min_lot and lot_step must be positive")
        if values["lots"] < values["min_lot"]:
            raise UnknownSpecError("lots is below min_lot")
        if values["lot_step"] > 0 and abs(round(values["lots"] / values["lot_step"]) * values["lot_step"] - values["lots"]) > 1e-9:
            raise UnknownSpecError("lots is not a multiple of lot_step")
        for key in ("spread_points", "slippage_points", "commission_per_lot_round_turn", "tick_size", "tick_value"):
            if values[key] < 0:
                raise UnknownSpecError(f"{key} must not be negative")
        swap_raw = data.get("swap_daily_pct")
        if swap_raw is None:
            swap = 0.0
        elif isinstance(swap_raw, bool) or not isinstance(swap_raw, (int, float)) or not math.isfinite(float(swap_raw)):
            raise UnknownSpecError("swap_daily_pct must be a finite JSON number")
        else:
            swap = float(swap_raw)
        if swap < 0:
            raise UnknownSpecError("swap_daily_pct must not be negative")
        max_lot = None
        if data.get("max_lot") is not None:
            raw_max = data["max_lot"]
            if isinstance(raw_max, bool) or not isinstance(raw_max, (int, float)) or not math.isfinite(float(raw_max)):
                raise UnknownSpecError("max_lot must be a finite JSON number")
            max_lot = float(raw_max)
            if max_lot <= 0:
                raise UnknownSpecError("max_lot must be positive")
            if values["lots"] > max_lot + 1e-9:
                raise UnknownSpecError("lots exceeds max_lot")
        return cls(profile_id=str(data["profile_id"]), symbol=str(data["symbol"]),
                   verified=bool(data.get("verified", False)), source=str(data["source"]),
                   swap_daily_pct=swap, max_lot=max_lot, **values)

    @classmethod
    def load(cls, path) -> "BrokerProfile":
        path = Path(path)
        if not path.is_file():
            raise UnknownSpecError(f"broker profile not found: {path}")
        return cls.from_dict(json.loads(path.read_text(encoding="utf-8")))

    @property
    def label(self) -> str:
        return LABEL_VERIFIED if self.verified else LABEL_PROVISIONAL

    def cost_per_trade(self) -> float:
        """Round-turn trading cost in account currency (spread + slippage + commission)."""
        price_cost = (self.spread_points + self.slippage_points) * self.point_size
        return price_cost * self.contract_size * self.lots + self.commission_per_lot_round_turn * self.lots

    def swap_cost(self, entry_price, nights) -> float:
        if not self.swap_daily_pct or nights <= 0:
            return 0.0
        notional = entry_price * self.contract_size * self.lots
        return nights * (self.swap_daily_pct / 100.0) * notional

    def net_pnl(self, entry_price: float, exit_price: float, entry_time=None, exit_time=None) -> float:
        gross = (exit_price - entry_price) * self.contract_size * self.lots
        nights = 0
        if entry_time is not None and exit_time is not None:
            nights = max((exit_time.date() - entry_time.date()).days, 0)
        return round(gross - self.cost_per_trade() - self.swap_cost(entry_price, nights), 6)

    def describe(self) -> dict:
        return {
            "profile_id": self.profile_id,
            "symbol": self.symbol,
            "source": self.source,
            "verified": self.verified,
            "contract_size": self.contract_size,
            "point_size": self.point_size,
            "spread_points": self.spread_points,
            "slippage_points": self.slippage_points,
            "commission_per_lot_round_turn": self.commission_per_lot_round_turn,
            "swap_daily_pct": self.swap_daily_pct,
            "min_lot": self.min_lot,
            "lot_step": self.lot_step,
            "max_lot": self.max_lot,
            "lots": self.lots,
            "cost_per_trade": round(self.cost_per_trade(), 6),
        }