"""Broker cost model: spread, fixed slippage and a daily swap assumption.

A cost profile is data, not a guess: every field must come from a documented
source. Missing, non-finite, or incorrectly typed values are rejected instead
of being coerced into a plausible-looking cost scenario.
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


def _finite_float(value, key: str) -> float:
    if isinstance(value, bool):
        raise UnknownSpecError(f"{key} must be a finite number, not a boolean")
    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError):
        raise UnknownSpecError(f"{key} must be a finite number")
    if not math.isfinite(number):
        raise UnknownSpecError(f"{key} must be finite")
    return number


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

    @classmethod
    def from_dict(cls, data: dict) -> "BrokerProfile":
        if not isinstance(data, dict):
            raise UnknownSpecError("broker specification must be a JSON object")
        missing = [key for key in REQUIRED_NUMERIC if data.get(key) is None]
        for key in ("profile_id", "symbol", "source"):
            if not str(data.get(key) or "").strip():
                missing.append(key)
        if missing:
            raise UnknownSpecError(
                "broker specification is incomplete, refusing to guess: " + ", ".join(sorted(set(missing)))
            )

        values = {key: _finite_float(data[key], key) for key in REQUIRED_NUMERIC}
        for key in ("contract_size", "point_size", "tick_size", "tick_value", "lots", "min_lot", "lot_step"):
            if values[key] <= 0:
                raise UnknownSpecError(f"{key} must be positive")
        if values["lots"] < values["min_lot"]:
            raise UnknownSpecError("lots is below min_lot")
        steps = values["lots"] / values["lot_step"]
        if not math.isfinite(steps) or not math.isclose(
            steps, round(steps), rel_tol=0.0, abs_tol=1e-9
        ):
            raise UnknownSpecError("lots is not a multiple of lot_step")
        for key in ("spread_points", "slippage_points", "commission_per_lot_round_turn"):
            if values[key] < 0:
                raise UnknownSpecError(f"{key} must not be negative")

        verified = data.get("verified", False)
        if not isinstance(verified, bool):
            raise UnknownSpecError("verified must be a boolean")
        swap_value = data.get("swap_daily_pct", 0.0)
        if swap_value is None:
            swap_value = 0.0
        swap = _finite_float(swap_value, "swap_daily_pct")
        if swap < 0:
            raise UnknownSpecError("swap_daily_pct must not be negative")
        return cls(profile_id=str(data["profile_id"]), symbol=str(data["symbol"]),
                   verified=verified, source=str(data["source"]),
                   swap_daily_pct=swap, **values)

    @classmethod
    def load(cls, path) -> "BrokerProfile":
        path = Path(path)
        if not path.is_file():
            raise UnknownSpecError(f"broker profile not found: {path}")
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError) as exc:
            raise UnknownSpecError(f"broker profile is not valid UTF-8 JSON: {path}") from exc
        return cls.from_dict(data)

    @property
    def label(self) -> str:
        return LABEL_VERIFIED if self.verified else LABEL_PROVISIONAL

    def cost_per_trade(self) -> float:
        """Round-turn trading cost in account currency (spread + slippage + commission)."""
        price_cost = (self.spread_points + self.slippage_points) * self.point_size
        cost = price_cost * self.contract_size * self.lots + self.commission_per_lot_round_turn * self.lots
        if not math.isfinite(cost):
            raise UnknownSpecError("derived trading cost is not finite")
        return cost

    def swap_cost(self, entry_price, nights) -> float:
        entry_price = _finite_float(entry_price, "entry_price")
        if isinstance(nights, bool) or not isinstance(nights, int):
            raise UnknownSpecError("nights must be a non-negative integer")
        if nights < 0:
            raise UnknownSpecError("nights must not be negative")
        if not self.swap_daily_pct or nights == 0:
            return 0.0
        notional = entry_price * self.contract_size * self.lots
        cost = nights * (self.swap_daily_pct / 100.0) * notional
        if not math.isfinite(cost):
            raise UnknownSpecError("derived swap cost is not finite")
        return cost

    def net_pnl(self, entry_price: float, exit_price: float, entry_time=None, exit_time=None) -> float:
        entry_price = _finite_float(entry_price, "entry_price")
        exit_price = _finite_float(exit_price, "exit_price")
        gross = (exit_price - entry_price) * self.contract_size * self.lots
        nights = 0
        if entry_time is not None and exit_time is not None:
            nights = max((exit_time.date() - entry_time.date()).days, 0)
        net = round(gross - self.cost_per_trade() - self.swap_cost(entry_price, nights), 6)
        if not math.isfinite(net):
            raise UnknownSpecError("derived net PnL is not finite")
        return net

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
            "lots": self.lots,
            "cost_per_trade": round(self.cost_per_trade(), 6),
        }
