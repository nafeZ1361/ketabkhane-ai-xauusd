"""Broker display-clock mapping for UTC timestamps returned by MetaTrader5.

MT5 Python copy_rates_* and tick timestamps are UTC Unix epochs. Never subtract
the broker offset from these epochs. The seasonal offset is used only to derive
the broker's displayed wall-clock time for session/day grouping.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone

WINTER_OFFSET_S = 2 * 3600
SUMMER_OFFSET_S = 3 * 3600


def _last_weekday(year: int, month: int, weekday: int) -> date:
    nxt = date(year + 1, 1, 1) if month == 12 else date(year, month + 1, 1)
    day = nxt - timedelta(days=1)
    while day.weekday() != weekday:
        day -= timedelta(days=1)
    return day


def eu_dst_bounds(year: int) -> tuple[datetime, datetime]:
    """EU summer time: last Sunday March 01:00 UTC → last Sunday October 01:00 UTC."""
    start = datetime.combine(_last_weekday(year, 3, 6), datetime.min.time()).replace(
        hour=1, tzinfo=timezone.utc
    )
    end = datetime.combine(_last_weekday(year, 10, 6), datetime.min.time()).replace(
        hour=1, tzinfo=timezone.utc
    )
    return start, end


@dataclass(frozen=True, slots=True)
class BrokerClock:
    winter_offset_s: int = WINTER_OFFSET_S
    summer_offset_s: int = SUMMER_OFFSET_S

    def offset_for(self, dt_utc: datetime) -> int:
        moment = dt_utc.astimezone(timezone.utc)
        start, end = eu_dst_bounds(moment.year)
        return self.summer_offset_s if start <= moment < end else self.winter_offset_s

    def to_utc(self, mt5_epoch_s: float) -> datetime:
        """Decode an MT5 Python timestamp as UTC; do not apply broker offset."""
        return datetime.fromtimestamp(mt5_epoch_s, tz=timezone.utc)

    def to_server(self, mt5_epoch_s: float) -> datetime:
        """Derive broker wall time from an MT5 UTC epoch using the configured rule."""
        utc_value = self.to_utc(mt5_epoch_s)
        offset = self.offset_for(utc_value)
        return utc_value.astimezone(timezone(timedelta(seconds=offset), name="BROKER"))

    def matches(self, measured_offset_s: int, now_utc: datetime, tolerance_s: int = 90) -> bool:
        return abs(self.offset_for(now_utc) - measured_offset_s) <= tolerance_s
