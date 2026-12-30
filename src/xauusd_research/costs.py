"""Broker cost model: spread, fixed slippage and a daily swap assumption.

A cost profile is data, not a guess: every field must come from a documented
source. Missing values are rejected instead of defaulted.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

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


_VERIFICATION_REF_RE = re.compile(r"(?P<path>.+)@sha256:(?P<digest>[0-9a-fA-F]{64})")


def _repo_root() -> Path:
    # src/xauusd_research/costs.py -> repo root (two levels above src/).
    return Path(__file__).resolve().parents[2]


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _validate_verification_ref(ref, roots: list[Path]) -> str:
    """Bind a verification reference to actual evidence file content (audit F8/Q2).

    Format: ``<repo-relative-path>@sha256:<64-hex>``. The file must exist
    under one of ``roots`` (absolute paths and ``..`` traversal rejected)
    and its bytes must hash to the stated digest. Returns the normalised
    reference; raises ``UnknownSpecError`` on any mismatch.
    """
    if not isinstance(ref, str):
        raise UnknownSpecError("verification_ref must be a string path@sha256:<64-hex>")
    match = _VERIFICATION_REF_RE.fullmatch(ref.strip())
    if not match:
        raise UnknownSpecError(
            "verification_ref must have the form "
            "'<relative-evidence-path>@sha256:<64-hex>'"
        )
    rel_text = match.group("path").strip()
    expected = match.group("digest").lower()
    rel = PurePosixPath(rel_text.replace("\\", "/"))
    if rel.is_absolute() or re.match(r"^[A-Za-z]:", rel_text) or ".." in rel.parts:
        raise UnknownSpecError("verification_ref path must be relative and stay inside the evidence root")
    for root in roots:
        root_resolved = Path(root).resolve()
        candidate = (root_resolved / Path(*rel.parts)).resolve()
        try:
            candidate.relative_to(root_resolved)
        except ValueError:
            continue
        if not candidate.is_file():
            continue
        if _sha256_file(candidate) != expected:
            raise UnknownSpecError(
                f"verification_ref digest mismatch for {rel_text!r}: evidence file content does not match"
            )
        return f"{rel_text}@sha256:{expected}"
    raise UnknownSpecError(
        f"verification evidence file not found under allowed roots: {rel_text!r}"
    )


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
    # Provenance binding for verified=True:
    # "<relative-evidence-path>@sha256:<64 hex>" — the digest is recomputed
    # from the evidence file's bytes at load time (audit F8/Q2). A bare
    # self-declared flag, or a fabricated reference string, is rejected.
    verification_ref: str | None = None

    @classmethod
    def from_dict(cls, data: dict, *, evidence_root: Path | None = None) -> "BrokerProfile":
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
        verification_ref = None
        if verified or data.get("verification_ref"):
            roots = [Path(evidence_root)] if evidence_root is not None else []
            roots.append(_repo_root())
            # Recompute the evidence file digest — presence of a matching
            # string alone is not provenance (audit F8/Q2).
            verification_ref = _validate_verification_ref(data.get("verification_ref"), roots)
        return cls(profile_id=str(data["profile_id"]), symbol=str(data["symbol"]),
                   verified=verified, source=str(data["source"]),
                   swap_daily_pct=swap,
                   verification_ref=verification_ref,
                   **values)

    @classmethod
    def load(cls, path, *, evidence_root: Path | None = None) -> "BrokerProfile":
        path = Path(path)
        if not path.is_file():
            raise UnknownSpecError(f"broker profile not found: {path}")
        # Evidence may sit next to the profile or anywhere under the repo
        # root; an explicit evidence_root (next to the profile by default)
        # is tried first, then the repo root.
        root = Path(evidence_root) if evidence_root is not None else path.resolve().parent
        return cls.from_dict(
            json.loads(path.read_text(encoding="utf-8")), evidence_root=root
        )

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