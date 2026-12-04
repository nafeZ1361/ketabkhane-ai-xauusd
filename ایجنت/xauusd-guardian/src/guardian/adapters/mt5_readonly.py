"""Read-only MetaTrader 5 adapter.

This is the ONLY module allowed to import ``MetaTrader5`` (see
``tests/security/test_boundaries.py``). It exposes read-only operations:
attach, symbol table, and a minimal account identity. It never reads balance,
equity, margin or profit, and it never constructs or sends an order.
"""

from __future__ import annotations

import importlib
import os
from types import ModuleType
from typing import Any

from guardian.config.settings import APPROVED_TERMINAL_PATH
from guardian.contracts.schemas import TradeMode, SymbolSpec


class TerminalGuardError(RuntimeError):
    """Raised when the terminal is unusable or does not match the approval."""


def _norm(path: str) -> str:
    return os.path.normcase(os.path.normpath(path))


def package_version() -> str:
    """Return the MetaTrader5 package version.

    The import stays inside this module so no caller needs to import
    ``MetaTrader5`` itself (enforced by tests/security/test_boundaries.py).
    """
    return str(importlib.import_module("MetaTrader5").__version__)


class Mt5ReadOnlyAdapter:
    def __init__(
        self,
        terminal_path: str = APPROVED_TERMINAL_PATH,
        *,
        require_path_match: bool = True,
    ) -> None:
        self._terminal_path = terminal_path
        self._require_path_match = require_path_match
        self._mt5: ModuleType | None = None

    # -- lifecycle ---------------------------------------------------------
    def __enter__(self) -> "Mt5ReadOnlyAdapter":
        self.attach()
        return self

    def __exit__(self, *exc_info: Any) -> None:
        self.detach()

    def attach(self) -> dict[str, Any]:
        if self._mt5 is not None:
            raise TerminalGuardError("adapter already attached")
        mt5 = importlib.import_module("MetaTrader5")
        if not mt5.initialize(path=self._terminal_path):
            raise TerminalGuardError(f"initialize failed: {mt5.last_error()}")
        self._mt5 = mt5

        info = mt5.terminal_info()
        if info is None:
            self.detach()
            raise TerminalGuardError("terminal_info() returned None after attach")
        reported = str(info.path or "")
        # MT5 reports the install directory; tolerate a build that reports the exe.
        approved_dir = _norm(os.path.dirname(self._terminal_path))
        reported_variants = {_norm(reported), _norm(os.path.dirname(reported))} if reported else set()
        if self._require_path_match and approved_dir not in reported_variants:
            self.detach()
            raise TerminalGuardError(
                f"terminal path mismatch: connected to {reported!r}, approved {self._terminal_path!r}"
            )
        return {
            "terminal_path": str(info.path),
            "build": int(info.build),
            "connected": bool(info.connected),
            "trade_allowed": bool(info.trade_allowed),
        }

    def detach(self) -> None:
        if self._mt5 is not None:
            try:
                self._mt5.shutdown()
            finally:
                self._mt5 = None

    def _require(self) -> ModuleType:
        if self._mt5 is None:
            raise TerminalGuardError("adapter is not attached")
        return self._mt5

    def package_version(self) -> str:
        return str(self._require().__version__)

    # -- read-only reads ---------------------------------------------------
    def symbol_specs(self) -> list[SymbolSpec]:
        mt5 = self._require()
        specs: list[SymbolSpec] = []
        for info in mt5.symbols_get() or ():
            specs.append(
                SymbolSpec(
                    name=info.name,
                    path=getattr(info, "path", "") or "",
                    description=getattr(info, "description", "") or "",
                    trade_mode=int(getattr(info, "trade_mode", 0)),
                    digits=int(getattr(info, "digits", 0)),
                    point=float(getattr(info, "point", 0.0)),
                    tick_size=float(getattr(info, "trade_tick_size", 0.0)),
                    tick_value=float(getattr(info, "trade_tick_value", 0.0)),
                    contract_size=float(getattr(info, "trade_contract_size", 0.0)),
                    volume_min=float(getattr(info, "volume_min", 0.0)),
                    volume_max=float(getattr(info, "volume_max", 0.0)),
                    volume_step=float(getattr(info, "volume_step", 0.0)),
                    stops_level=int(getattr(info, "trade_stops_level", 0)),
                    freeze_level=int(getattr(info, "trade_freeze_level", 0)),
                    filling_mode=int(getattr(info, "filling_mode", 0)),
                    currency_base=getattr(info, "currency_base", "") or "",
                    currency_profit=getattr(info, "currency_profit", "") or "",
                    visible=bool(getattr(info, "visible", False)),
                )
            )
        return specs

    def symbol_spec(self, name: str) -> SymbolSpec | None:
        mt5 = self._require()
        info = mt5.symbol_info(name)
        if info is None:
            return None
        return next((s for s in self.symbol_specs() if s.name == name), None)

    def account_identity(self) -> dict[str, str]:
        """Minimum identity fields only. Never read leverage or financial fields."""
        mt5 = self._require()
        info = mt5.account_info()
        if info is None:
            raise TerminalGuardError("account_info() returned None; account identity unavailable")
        return {
            "trade_mode": TradeMode.from_mt5(info.trade_mode).value,
            "server": str(info.server),
            "company": str(info.company),
            "currency": str(info.currency),
        }

    def symbol_spread_points(self, name: str) -> int | None:
        mt5 = self._require()
        info = mt5.symbol_info(name)
        return None if info is None else int(info.spread)

    # -- specification collection (read-only) --------------------------------
    SPEC_FIELDS = (
        "name",
        "path",
        "description",
        "digits",
        "point",
        "trade_tick_size",
        "trade_tick_value",
        "trade_tick_value_profit",
        "trade_tick_value_loss",
        "trade_contract_size",
        "volume_min",
        "volume_max",
        "volume_step",
        "volume_limit",
        "trade_stops_level",
        "trade_freeze_level",
        "filling_mode",
        "order_mode",
        "expiration_mode",
        "trade_mode",
        "trade_exemode",
        "trade_calc_mode",
        "spread",
        "spread_float",
        "swap_mode",
        "swap_long",
        "swap_short",
        "swap_rollover3days",
        "margin_initial",
        "margin_maintenance",
        "currency_base",
        "currency_profit",
        "currency_margin",
        "bid",
        "ask",
        "time",
    )

    def symbol_details(self, name: str) -> dict[str, Any] | None:
        """Raw read-only specification fields for one symbol.

        Collects only what the specification task needs and nothing financial:
        no balance, equity or account margin. ``margin_initial`` and
        ``margin_maintenance`` are *symbol* constants published in the
        specification dialog, not account values, and they are recorded as
        context rather than used to size anything.
        """

        mt5 = self._require()
        info = mt5.symbol_info(name)
        if info is None:
            return None
        details: dict[str, Any] = {}
        for field in self.SPEC_FIELDS:
            value = getattr(info, field, None)
            if isinstance(value, float) and value != value:  # NaN guard
                value = None
            details[field] = value
        return details

    def terminal_details(self) -> dict[str, Any]:
        """Terminal identity and connection state. Financial fields are excluded."""

        mt5 = self._require()
        info = mt5.terminal_info()
        if info is None:
            raise TerminalGuardError("terminal_info() returned None")
        return {
            "path": str(info.path or ""),
            "data_path": str(getattr(info, "data_path", "") or ""),
            "company": str(getattr(info, "company", "") or ""),
            "name": str(getattr(info, "name", "") or ""),
            "language": str(getattr(info, "language", "") or ""),
            "build": int(getattr(info, "build", 0)),
            "connected": bool(getattr(info, "connected", False)),
            "trade_allowed": bool(getattr(info, "trade_allowed", False)),
            "dlls_allowed": bool(getattr(info, "dlls_allowed", False)),
            "community_connection": bool(getattr(info, "community_connection", False)),
            "maxbars": int(getattr(info, "maxbars", 0)),
            "ping_last": int(getattr(info, "ping_last", 0)),
        }

    # -- historical bars (read-only) -----------------------------------------
    TIMEFRAME_M1 = 1  # MetaTrader5.TIMEFRAME_M1

    def select_symbol(self, name: str) -> bool:
        """Ensure the symbol is present in Market Watch so history can be read.

        Selection only subscribes the terminal to the symbol's data feed; it
        creates no order, no position and no account change.
        """

        return bool(self._require().symbol_select(name, True))

    def copy_rates_range(
        self, name: str, timeframe_code: int, start_epoch: int, end_epoch: int
    ) -> list[dict[str, Any]]:
        """Historical bars between two epoch seconds, in server time.

        The returned ``time`` values are the broker's own clock expressed as an
        epoch; they are *not* UTC. Nothing is resampled, filled or repaired here -
        the caller receives exactly the bars the terminal holds.
        """

        mt5 = self._require()
        rates = mt5.copy_rates_range(name, timeframe_code, int(start_epoch), int(end_epoch))
        if rates is None:
            return []
        rows: list[dict[str, Any]] = []
        for rate in rates:
            rows.append(
                {
                    "time": int(rate["time"]),
                    "open": float(rate["open"]),
                    "high": float(rate["high"]),
                    "low": float(rate["low"]),
                    "close": float(rate["close"]),
                    "tick_volume": int(rate["tick_volume"]),
                    "spread": int(rate["spread"]),
                    "real_volume": int(rate["real_volume"]),
                }
            )
        return rows

    def server_time_probe(self, name: str) -> dict[str, Any] | None:
        """Compare the broker's own clock with UTC at one instant.

        ``symbol_info_tick().time`` is *server* time expressed as a Unix epoch,
        so the difference against ``time.time()`` is the server's current offset
        from UTC, rounded to the nearest quarter hour. This measures the offset
        now; it says nothing by itself about the historical rule.
        """

        import time as _time

        mt5 = self._require()
        tick = mt5.symbol_info_tick(name)
        if tick is None:
            return None
        server_epoch = int(tick.time)
        utc_epoch = int(_time.time())
        difference = server_epoch - utc_epoch
        quarter = int(round(difference / 900.0) * 900)
        return {
            "symbol": name,
            "server_epoch": server_epoch,
            "utc_epoch": utc_epoch,
            "raw_difference_seconds": difference,
            "offset_seconds": quarter,
            "offset_hours": quarter / 3600.0,
            "probe_utc": _time.strftime("%Y-%m-%dT%H:%M:%SZ", _time.gmtime(utc_epoch)),
            "tick_bid": float(getattr(tick, "bid", 0.0)),
            "tick_ask": float(getattr(tick, "ask", 0.0)),
        }
