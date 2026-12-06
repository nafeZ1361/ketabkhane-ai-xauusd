"""Read-only MetaTrader 5 historical export.

This module is the only place in the export path that imports ``MetaTrader5``.
It never touches account, order, position or trade APIs.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any

from guardian.domain.market.broker_clock import BrokerClock

DEFAULT_TERMINAL = r"C:\Program Files\Aron Markets MT5\terminal64.exe"


class ExportError(RuntimeError):
    """Raised when the terminal or the requested history is unavailable."""


def _import_mt5() -> Any:
    import importlib

    return importlib.import_module("MetaTrader5")


def fetch_m1(
    symbol: str,
    start_utc: datetime,
    end_utc: datetime,
    terminal_path: str = DEFAULT_TERMINAL,
) -> tuple[Any, dict[str, Any]]:
    """Return an M1 rates array in **server time** plus terminal metadata."""
    mt5 = _import_mt5()
    if start_utc.tzinfo is None or end_utc.tzinfo is None:
        raise ExportError("start/end must be timezone-aware UTC")
    start_utc = start_utc.astimezone(timezone.utc)
    end_utc = end_utc.astimezone(timezone.utc)
    if end_utc <= start_utc:
        raise ExportError("end must be after start")

    if not mt5.initialize(path=terminal_path, timeout=60000):
        raise ExportError(f"initialize failed: {mt5.last_error()}")

    try:
        if not mt5.symbol_select(symbol, True):
            raise ExportError(f"symbol_select({symbol!r}) failed: {mt5.last_error()}")
        info = mt5.symbol_info(symbol)
        if info is None:
            raise ExportError(f"symbol_info({symbol!r}) returned None")

        clock = BrokerClock()
        # MT5 expects server wall-clock datetimes, not UTC.
        request_start = (start_utc + timedelta(seconds=clock.offset_for(start_utc))).replace(tzinfo=None)
        request_end = (end_utc + timedelta(seconds=clock.offset_for(end_utc))).replace(tzinfo=None)
        rates = mt5.copy_rates_range(symbol, mt5.TIMEFRAME_M1, request_start, request_end)
        if rates is None or len(rates) == 0:
            raise ExportError(f"copy_rates_range returned no data: {mt5.last_error()}")

        meta = {
            "terminal_path": terminal_path,
            "terminal_build": getattr(mt5.terminal_info(), "build", None),
            "symbol": symbol,
            "digits": info.digits,
            "point": info.point,
            "spread_points": getattr(info, "spread", None),
            "request_start_server": request_start.isoformat(sep=" "),
            "request_end_server": request_end.isoformat(sep=" "),
        }
        return rates, meta
    finally:
        mt5.shutdown()


def fetch_m1_latest(
    symbol: str,
    count: int,
    terminal_path: str = DEFAULT_TERMINAL,
) -> tuple[Any, dict[str, Any]]:
    """Return the latest ``count`` M1 bars available from the terminal."""
    mt5 = _import_mt5()
    if count <= 0:
        raise ExportError("count must be positive")
    if not mt5.initialize(path=terminal_path, timeout=60000):
        raise ExportError(f"initialize failed: {mt5.last_error()}")
    try:
        if not mt5.symbol_select(symbol, True):
            raise ExportError(f"symbol_select({symbol!r}) failed: {mt5.last_error()}")
        info = mt5.symbol_info(symbol)
        if info is None:
            raise ExportError(f"symbol_info({symbol!r}) returned None")
        rates = mt5.copy_rates_from_pos(symbol, mt5.TIMEFRAME_M1, 0, count)
        if rates is None or len(rates) == 0:
            raise ExportError(f"copy_rates_from_pos returned no data: {mt5.last_error()}")
        meta = {
            "terminal_path": terminal_path,
            "terminal_build": getattr(mt5.terminal_info(), "build", None),
            "symbol": symbol,
            "digits": info.digits,
            "point": info.point,
            "request_start_server": f"latest {count} bars",
            "request_end_server": "now",
        }
        return rates, meta
    finally:
        mt5.shutdown()
