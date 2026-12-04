"""Read-only MT5 market-data adapter.

Composes :class:`Mt5ReadOnlyAdapter` for the session/identity duties and adds
``copy_rates_*`` / ``copy_ticks_*``. numpy structured arrays are converted to
frozen dataclasses here, so nothing downstream depends on numpy (D-004).

Never imports or calls ``order_send``/``order_check``.
"""

from __future__ import annotations

import importlib
from datetime import datetime, timedelta, timezone
from typing import Any

from guardian.adapters.mt5_readonly import Mt5ReadOnlyAdapter
from guardian.contracts.market import MarketBar, MarketTick, Timeframe
from guardian.contracts.schemas import SymbolSpec
from guardian.domain.market.broker_clock import BrokerClock

_TF_ATTR = {
    Timeframe.M1: "TIMEFRAME_M1",
    Timeframe.M5: "TIMEFRAME_M5",
    Timeframe.M15: "TIMEFRAME_M15",
    Timeframe.H1: "TIMEFRAME_H1",
    Timeframe.H4: "TIMEFRAME_H4",
}


def tick_age_seconds(tick_time_s: int, now_s: int, model_offset_s: int = 0) -> int:
    """Signed age of an MT5 UTC tick relative to the local UTC clock.

    The legacy model_offset_s parameter is accepted for call compatibility but
    deliberately ignored: MT5 tick.time is UTC, not broker wall time.
    """
    del model_offset_s
    return int(now_s) - int(tick_time_s)


MAX_TICK_AGE_S = 5


def is_fresh_tick(tick_time_s: int, now_s: int, model_offset_s: int = 0, max_age_s: int = MAX_TICK_AGE_S) -> bool:
    """True when an MT5 UTC tick is within max_age_s of local UTC time."""
    if int(tick_time_s) <= 0:
        return False
    return abs(tick_age_seconds(tick_time_s, now_s, model_offset_s)) <= max_age_s



class Mt5MarketAdapter:
    def __init__(
        self,
        base: Mt5ReadOnlyAdapter | None = None,
        *,
        clock: BrokerClock | None = None,
    ) -> None:
        self._base = base or Mt5ReadOnlyAdapter()
        self._mt5: Any | None = None
        self._clock = clock or BrokerClock()

    # -- lifecycle (delegated to the approved read-only adapter) -----------
    def attach(self) -> dict[str, Any]:
        fingerprint = self._base.attach()
        self._mt5 = importlib.import_module("MetaTrader5")
        return fingerprint

    def detach(self) -> None:
        self._mt5 = None
        self._base.detach()

    def __enter__(self) -> "Mt5MarketAdapter":
        self.attach()
        return self

    def __exit__(self, *exc: Any) -> None:
        self.detach()

    # -- identity ----------------------------------------------------------
    def account_identity(self) -> dict[str, str]:
        return self._base.account_identity()

    def symbol_specs(self) -> list[SymbolSpec]:
        return self._base.symbol_specs()

    def symbol_spec(self, name: str) -> SymbolSpec | None:
        return self._base.symbol_spec(name)

    def symbol_spread_points(self, name: str) -> int | None:
        return self._base.symbol_spread_points(name)

    # -- data --------------------------------------------------------------
    # -- single shared clock conversion -----------------------------------
    def to_utc(self, server_epoch_s: float) -> datetime:
        """Decode an MT5 UTC Unix epoch unchanged; broker offset is not applied."""
        return self._clock.to_utc(server_epoch_s)

    def _require(self) -> Any:
        if self._mt5 is None:
            raise MarketDataError("adapter is not attached")
        return self._mt5

    # -- broker clock ------------------------------------------------------
    @property
    def server_offset_s(self) -> int:
        """Model offset in force right now, in seconds.

        This is the only conversion authority; the measured offset is not an
        input here (A6).
        """
        from datetime import datetime as _dt

        return self._clock.offset_for(_dt.now(timezone.utc))

    @property
    def broker_clock(self) -> BrokerClock:
        return self._clock

    def set_broker_clock(self, clock: BrokerClock) -> None:
        self._clock = clock

    def estimate_tick_clock_skew(
        self, symbol: str, samples: int = 10, pause_s: float = 0.2
    ) -> tuple[int, int, int] | None:
        """Measure UTC tick timestamp skew against the computer's UTC clock.

        Returns (median_tick_minus_utc_ms, MAD_ms, unique_sample_count).
        This is a feed/host-clock diagnostic, never a broker timezone offset.
        """
        import statistics
        import time as _time

        mt5 = self._require()
        deltas: list[int] = []
        seen: set[int] = set()
        for _ in range(max(3, samples)):
            tick = mt5.symbol_info_tick(symbol)
            now_ms = int(_time.time() * 1000)
            if tick is not None:
                tick_ms = int(getattr(tick, "time_msc", int(tick.time) * 1000))
                delta = tick_ms - now_ms
                if tick_ms > 0 and tick_ms not in seen and abs(delta) <= MAX_TICK_AGE_S * 1000:
                    seen.add(tick_ms)
                    deltas.append(delta)
            _time.sleep(pause_s)
        if len(deltas) < 3:
            return None
        median = statistics.median(deltas)
        mad = statistics.median([abs(value - median) for value in deltas])
        return int(round(median)), int(round(mad)), len(deltas)

    def rates(self, symbol: str, timeframe: Timeframe, count: int) -> list[MarketBar] | None:
        """Return the most recent ``count`` bars, or ``None`` on API failure."""
        mt5 = self._require()
        raw = mt5.copy_rates_from_pos(symbol, getattr(mt5, _TF_ATTR[timeframe]), 0, int(count))
        if raw is None:
            return None
        return [
            MarketBar(
                symbol=symbol,
                timeframe=timeframe,
                time_utc=self.to_utc(float(row["time"])),
                open=float(row["open"]),
                high=float(row["high"]),
                low=float(row["low"]),
                close=float(row["close"]),
                tick_volume=int(row["tick_volume"]),
                spread_points=int(row["spread"]),
                real_volume=float(row["real_volume"]),
            )
            for row in raw
        ]

    def ticks(
        self,
        symbol: str,
        start_utc: datetime,
        limit: int,
        end_utc: datetime | None = None,
    ) -> list[MarketTick] | None:
        """Ticks in ``[start_utc, end_utc]``.

        The MT5 Python API expects UTC datetimes/epochs and returns UTC tick
        timestamps. Pass the UTC epoch directly; never add the broker wall-clock
        offset. Returned ticks are filtered against ``start_utc`` in UTC.
        """
        mt5 = self._require()
        start_utc = start_utc.astimezone(timezone.utc)
        request_s = int(start_utc.timestamp())
        raw = mt5.copy_ticks_from(symbol, request_s, int(limit), mt5.COPY_TICKS_ALL)
        if raw is None:
            return None
        out: list[MarketTick] = []
        for row in raw:
            msc = int(row["time_msc"])
            tick_utc = self.to_utc(msc / 1000.0)
            if tick_utc < start_utc:
                continue
            if end_utc is not None and tick_utc > end_utc.astimezone(timezone.utc):
                continue
            out.append(
                MarketTick(
                    symbol=symbol,
                    time_utc=tick_utc,
                    time_msc=msc,
                    bid=float(row["bid"]),
                    ask=float(row["ask"]),
                    last=float(row["last"]),
                    volume=int(row["volume"]),
                    flags=int(row["flags"]),
                )
            )
        return out

    def quote(self, symbol: str) -> tuple[int, float, float] | None:
        mt5 = self._require()
        tick = mt5.symbol_info_tick(symbol)
        if tick is None:
            return None
        return int(tick.time_msc), float(tick.bid), float(tick.ask)
