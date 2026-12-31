"""Broker server clock model.

MetaTrader stores bar and tick timestamps in **server** time, and the server
follows European DST (UTC+2 winter, UTC+3 summer). A single measured offset is
therefore wrong for half the year: history collected before the last switch
would be shifted by one hour, which reads as a fake hourly gap every day.

The rule is modelled rather than measured per timestamp, and the measured offset
at attach time must agree with the model or the run is blocked.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone

WINTER_OFFSET_S = 2 * 3600
SUMMER_OFFSET_S = 3 * 3600

class BrokerClockError(ValueError):
    """Base error for server wall-clock timestamps that cannot be resolved safely."""


class AmbiguousServerTimeError(BrokerClockError):
    """Raised when a repeated server wall-clock time maps to two valid UTC instants."""


class NonexistentServerTimeError(BrokerClockError):
    """Raised when a server wall-clock time falls inside a DST spring-forward gap."""


def _last_weekday(year: int, month: int, weekday: int) -> date:
    if month == 12:
        nxt = date(year + 1, 1, 1)
    else:
        nxt = date(year, month + 1, 1)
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
        start, end = eu_dst_bounds(dt_utc.astimezone(timezone.utc).year)
        moment = dt_utc.astimezone(timezone.utc)
        return self.summer_offset_s if start <= moment < end else self.winter_offset_s

    def to_utc(self, server_epoch_s: float) -> datetime:
        """Convert an unambiguous server wall-clock epoch to UTC.

        A repeated fall-back hour has two valid UTC interpretations and a
        spring-forward gap has none. A single timestamp cannot disambiguate
        either case, so both are rejected rather than silently guessed. A
        sequence-aware resolver may use neighbouring bars/ticks in a separate
        layer when that context is available.
        """
        candidates: list[datetime] = []
        for offset in dict.fromkeys((self.winter_offset_s, self.summer_offset_s)):
            candidate = datetime.fromtimestamp(server_epoch_s - offset, tz=timezone.utc)
            if self.offset_for(candidate) == offset:
                candidates.append(candidate)
        if len(candidates) == 1:
            return candidates[0]
        wall_time = datetime.fromtimestamp(server_epoch_s, tz=timezone.utc).isoformat()
        if not candidates:
            raise NonexistentServerTimeError(
                f"server wall time {wall_time} falls in a DST transition gap"
            )
        raise AmbiguousServerTimeError(
            f"server wall time {wall_time} occurs twice at the DST fall-back transition"
        )

    def matches(self, measured_offset_s: int, now_utc: datetime, tolerance_s: int = 90) -> bool:
        return abs(self.offset_for(now_utc) - measured_offset_s) <= tolerance_s
