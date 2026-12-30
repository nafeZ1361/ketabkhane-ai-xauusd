"""Broker cost model: spread, fixed slippage and a daily swap assumption.

A cost profile is data, not a guess: every field must come from a documented
source. Missing values are rejected instead of defaulted.
"""

from __future__ import annotations

import json
import math
import re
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
    # Provenance binding for verified=True: "<evidence-id>@sha256:<64 hex>".
    # A bare self-declared verified flag is never sufficient (audit F8).
    verification_ref: str | None = None

    @classmethod
    def from_dict(cls, data: dict) -> "BrokerProfile":
        missing = [key for key in REQUIRED_NUMERIC if data.get(key) is None]
        for key in ("profile_id", "symbol", "source"):
            if not str(data.get(key) or "").strip():
                missing.append(key)
        if missing:
            raise UnknownSpecError(
                "broker specification is incomplete, refusing to guess: " + ", ".join(sorted(set(missing)))
            )
        values = {key: float(data[key]) for key in REQUIRED_NUMERIC}
        if values["contract_size"] <= 0 or values["point_size"] <= 0 or values["lots"] <= 0:
            raise UnknownSpecError("contract_size, point_size and lots must be positive")
        if values["lots"] < values["min_lot"]:
            raise UnknownSpecError("lots is below min_lot")
        if values["lot_step"] > 0 and abs(round(values["lots"] / values["lot_step"]) * values["lot_step"] - values["lots"]) > 1e-9:
            raise UnknownSpecError("lots is not a multiple of lot_step")
        for key in ("spread_points", "slippage_points", "commission_per_lot_round_turn", "tick_size", "tick_value"):
            if values[key] < 0:
                raise UnknownSpecError(f"{key} must not be negative")
        if values["tick_size"] <= 0 or values["tick_value"] <= 0:
            raise UnknownSpecError("tick_size and tick_value must be positive")
        expected_tick_value = values["tick_size"] * values["contract_size"]
        if not math.isclose(values["tick_value"], expected_tick_value, rel_tol=1e-9, abs_tol=1e-12):
            raise UnknownSpecError(
                "tick_value is inconsistent with tick_size * contract_size "
                f"({values['tick_value']} != {expected_tick_value})"
            )
        swap = float(data.get("swap_daily_pct") or 0.0)
        if swap < 0:
            raise UnknownSpecError("swap_daily_pct must not be negative")
        verified = bool(data.get("verified", False))
        verification_ref = data.get("verification_ref")
        if verified and not (
            isinstance(verification_ref, str)
            and re.fullmatch(r".+@sha256:[0-9a-fA-F]{64}", verification_ref.strip())
        ):
            raise UnknownSpecError(
                "verified=true requires verification_ref='<evidence-id>@sha256:<64-hex>'; "
                "a self-declared flag alone is not provenance"
            )
        return cls(profile_id=str(data["profile_id"]), symbol=str(data["symbol"]),
                   verified=verified, source=str(data["source"]),
                   swap_daily_pct=swap,
                   verification_ref=str(verification_ref).strip() if verification_ref else None,
                   **values)

    @classmethod
    def load(cls, path) -> "BrokerProfile":
        path = Path(path)
        if not path.is_file():
            raise UnknownSpecError(f"broker profile not found: {path}")
        return cls.from_dict(json.loads(path.read_text(encoding="utf-8")))

    @property
    def label(self) -> str:
        # Defensive: direct dataclass construction bypassing from_dict must
        # also fail closed without a provenance reference.
        return LABEL_VERIFIED if (self.verified and self.verification_ref) else LABEL_PROVISIONAL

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
        # Value the move in ticks so tick_size/tick_value are actually used
        # (audit F7); from_dict enforces tick_value == tick_size*contract_size,
        # so this equals the previous contract-size formula for valid profiles.
        gross = ((exit_price - entry_price) / self.tick_size) * self.tick_value * self.lots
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
            "verification_ref": self.verification_ref,
            "tick_size": self.tick_size,
            "tick_value": self.tick_value,
            "contract_size": self.contract_size,
            "point_size": self.point_size,
            "spread_points": self.spread_points,
            "slippage_points": self.slippage_points,
            "commission_per_lot_round_turn": self.commission_per_lot_round_turn,
            "swap_daily_pct": self.swap_daily_pct,
            "lots": self.lots,
            "cost_per_trade": round(self.cost_per_trade(), 6),
        }