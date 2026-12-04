"""Broker wall-clock mapping; MT5 source timestamps remain UTC."""
from __future__ import annotations

from datetime import datetime, timezone

from guardian.domain.market.broker_clock import BrokerClock, eu_dst_bounds


def utc(*args) -> datetime:
    return datetime(*args, tzinfo=timezone.utc)


CLOCK = BrokerClock()


def test_eu_dst_bounds_2026():
    start, end = eu_dst_bounds(2026)
    assert start == utc(2026, 3, 29, 1, 0)
    assert end == utc(2026, 10, 25, 1, 0)


def test_summer_and_winter_offsets():
    assert CLOCK.offset_for(utc(2026, 7, 1, 12, 0)) == 10800
    assert CLOCK.offset_for(utc(2026, 1, 15, 12, 0)) == 7200


def test_mt5_epoch_decodes_to_utc_without_offset():
    epoch = utc(2026, 7, 1, 12, 0).timestamp()
    assert CLOCK.to_utc(epoch) == utc(2026, 7, 1, 12, 0)


def test_summer_server_wall_time_is_utc_plus_three():
    epoch = utc(2026, 7, 1, 12, 0).timestamp()
    assert CLOCK.to_server(epoch).isoformat() == "2026-07-01T15:00:00+03:00"


def test_winter_server_wall_time_is_utc_plus_two():
    epoch = utc(2026, 12, 1, 12, 0).timestamp()
    assert CLOCK.to_server(epoch).isoformat() == "2026-12-01T14:00:00+02:00"


def test_switch_instant_uses_winter_offset_at_eu_autumn_transition():
    epoch = utc(2026, 10, 25, 1, 0).timestamp()
    assert CLOCK.to_server(epoch).isoformat() == "2026-10-25T03:00:00+02:00"
