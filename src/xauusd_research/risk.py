"""Risk limits loaded from config/risk.yaml (stdlib-only, fail-closed).

The file is the pre-existing ``config/risk.yaml``::

    daily_loss_limit_pct: 2.0
    max_trades_per_day: 10
    max_spread_points: 50

Until DEC-2026-040 nothing in the code base read these values. They are now
enforced optionally by ``backtest.run_backtest(..., risk=..., initial_equity=...)``
and through the CLI flags ``--risk-config`` / ``--initial-equity``.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

DEFAULT_PATH = Path(__file__).resolve().parents[2] / "config" / "risk.yaml"


@dataclass(frozen=True)
class RiskConfig:
    daily_loss_limit_pct: float
    max_trades_per_day: int
    max_spread_points: float

    def daily_loss_limit(self, initial_equity: float) -> float:
        """Absolute loss (account currency) allowed per UTC day."""
        return abs(initial_equity) * self.daily_loss_limit_pct / 100.0


def parse_risk_text(text: str) -> dict:
    values: dict = {}
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        if ":" not in line:
            raise ValueError(f"risk config: cannot parse line {raw!r}")
        key, _, value = line.partition(":")
        key = key.strip()
        value = value.strip()
        if not value:
            raise ValueError(f"risk config: missing value for {key!r}")
        try:
            values[key] = int(value)
        except ValueError:
            try:
                values[key] = float(value)
            except ValueError:
                raise ValueError(f"risk config: non-numeric value for {key!r}: {value!r}")
    return values


def load_risk_config(path: Path | str | None = None) -> RiskConfig:
    path = Path(path) if path is not None else DEFAULT_PATH
    if not path.is_file():
        raise ValueError(f"risk config not found: {path}")
    raw = parse_risk_text(path.read_text(encoding="utf-8"))
    missing = [k for k in ("daily_loss_limit_pct", "max_trades_per_day", "max_spread_points") if k not in raw]
    if missing:
        raise ValueError("risk config missing keys: " + ", ".join(missing))
    pct = float(raw["daily_loss_limit_pct"])
    trades = int(raw["max_trades_per_day"])
    spread = float(raw["max_spread_points"])
    if pct < 0 or trades < 0 or spread < 0:
        raise ValueError("risk config values must not be negative")
    return RiskConfig(daily_loss_limit_pct=pct, max_trades_per_day=trades, max_spread_points=spread)


class RiskState:
    """Per-day trade counter + realised PnL used by both engines (identical logic)."""

    def __init__(self, config: RiskConfig, initial_equity: float = 10000.0):
        self.config = config
        self.initial_equity = float(initial_equity)
        self.day = None
        self.trades_today = 0
        self.pnl_today = 0.0

    def _roll(self, day):
        if self.day != day:
            self.day = day
            self.trades_today = 0
            self.pnl_today = 0.0

    def entry_allowed(self, entry_time, spread_points: float = 0.0) -> bool:
        self._roll(entry_time.date() if hasattr(entry_time, "date") else entry_time)
        if self.trades_today >= self.config.max_trades_per_day:
            return False
        if spread_points > self.config.max_spread_points:
            return False
        if -self.pnl_today >= self.config.daily_loss_limit(self.initial_equity):
            return False
        return True

    def record_trade(self, entry_time, pnl: float) -> None:
        self._roll(entry_time.date() if hasattr(entry_time, "date") else entry_time)
        self.trades_today += 1
        self.pnl_today += pnl
