"""MT5 market adapter: UTC timestamps, UTC tick windows and read-only identity."""
from __future__ import annotations

import time
from datetime import datetime, timezone
from types import SimpleNamespace

from guardian.adapters.mt5_market import (
    MAX_TICK_AGE_S, Mt5MarketAdapter, is_fresh_tick, tick_age_seconds,
)
from guardian.adapters.mt5_readonly import Mt5ReadOnlyAdapter
from guardian.contracts.market import Timeframe
from guardian.domain.market.broker_clock import BrokerClock


class FakeMt5:
    TIMEFRAME_M1 = 1
    TIMEFRAME_H1 = 16385
    COPY_TICKS_ALL = 0

    def __init__(self, rows=None, tick_rows=None, tick_factory=None):
        self._rows = rows
        self._tick_rows = tick_rows
        self._tick_factory = tick_factory
        self.last_tick_start = None

    def symbol_info_tick(self, symbol):
        return None if self._tick_factory is None else self._tick_factory()

    def copy_rates_from_pos(self, symbol, timeframe, start, count):
        return self._rows

    def copy_ticks_from(self, symbol, start, count, flags):
        self.last_tick_start = start
        return self._tick_rows


def test_rates_decode_mt5_utc_epoch_without_broker_offset():
    epoch = 1_800_007_200
    rows = [{"time": epoch, "open": 4000, "high": 4002, "low": 3999,
             "close": 4001, "tick_volume": 12, "spread": 20, "real_volume": 0}]
    adapter = Mt5MarketAdapter()
    adapter._mt5 = FakeMt5(rows=rows)
    bars = adapter.rates("XAUUSD.", Timeframe.M1, 10)
    assert bars is not None and len(bars) == 1
    assert bars[0].time_utc == datetime.fromtimestamp(epoch, timezone.utc)
    assert bars[0].close == 4001.0


def test_rates_none_and_empty_are_distinct():
    adapter = Mt5MarketAdapter()
    adapter._mt5 = FakeMt5(rows=None)
    assert adapter.rates("XAUUSD.", Timeframe.M1, 10) is None
    adapter._mt5 = FakeMt5(rows=[])
    assert adapter.rates("XAUUSD.", Timeframe.M1, 10) == []


def test_ticks_keep_millisecond_utc_timestamp():
    ms = 1_800_000_000_123
    rows = [{"time_msc": ms, "bid": 4000.0, "ask": 4000.2,
             "last": 0.0, "volume": 1, "flags": 6}]
    adapter = Mt5MarketAdapter()
    adapter._mt5 = FakeMt5(tick_rows=rows)
    start = datetime.fromtimestamp(ms / 1000, timezone.utc)
    ticks = adapter.ticks("XAUUSD.", start, 10)
    assert ticks is not None and len(ticks) == 1
    assert ticks[0].time_msc == ms


def test_tick_api_failure_is_none():
    adapter = Mt5MarketAdapter()
    adapter._mt5 = FakeMt5(tick_rows=None)
    assert adapter.ticks("XAUUSD.", datetime(2026, 11, 4, tzinfo=timezone.utc), 10) is None


def test_tick_request_uses_utc_epoch_without_adding_broker_offset():
    start = datetime(2026, 12, 1, 10, 0, tzinfo=timezone.utc)
    fake = FakeMt5(tick_rows=[])
    adapter = Mt5MarketAdapter()
    adapter._mt5 = fake
    adapter.ticks("XAUUSD.", start, 10)
    assert fake.last_tick_start == int(start.timestamp())


def test_tick_request_uses_utc_epoch_in_summer_and_winter():
    for start in (
        datetime(2026, 8, 1, 10, 0, tzinfo=timezone.utc),
        datetime(2026, 12, 1, 10, 0, tzinfo=timezone.utc),
    ):
        fake = FakeMt5(tick_rows=[])
        adapter = Mt5MarketAdapter()
        adapter._mt5 = fake
        adapter.ticks("XAUUSD.", start, 1)
        assert fake.last_tick_start == int(start.timestamp())


def test_utc_epoch_is_preserved_and_server_wall_view_is_separate():
    clock = BrokerClock()
    adapter = Mt5MarketAdapter(clock=clock)
    summer = int(datetime(2026, 8, 1, 12, 0, tzinfo=timezone.utc).timestamp())
    winter = int(datetime(2026, 12, 1, 12, 0, tzinfo=timezone.utc).timestamp())
    assert adapter.to_utc(summer) == datetime(2026, 8, 1, 12, 0, tzinfo=timezone.utc)
    assert adapter.to_utc(winter) == datetime(2026, 12, 1, 12, 0, tzinfo=timezone.utc)
    assert clock.to_server(summer).hour == 15
    assert clock.to_server(winter).hour == 14


def test_tick_age_is_utc_age_and_ignores_legacy_offset_argument():
    now = 1_700_000_000
    assert tick_age_seconds(now, now, 7200) == 0
    assert tick_age_seconds(now - 1, now, 7200) == 1
    assert tick_age_seconds(now + 1, now, 7200) == -1


def test_freshness_boundaries_are_symmetric_in_utc():
    now = 1_700_000_000
    for age in (0, 1, 2, MAX_TICK_AGE_S):
        assert is_fresh_tick(now - age, now, 7200)
        assert is_fresh_tick(now + age, now, 7200)
    for age in (MAX_TICK_AGE_S + 1, 30):
        assert not is_fresh_tick(now - age, now, 7200)
        assert not is_fresh_tick(now + age, now, 7200)
    assert not is_fresh_tick(0, now, 7200)
    assert not is_fresh_tick(-1, now, 7200)


def test_tick_skew_estimator_reports_utc_feed_skew_not_broker_offset():
    def fresh_tick():
        ms = int(time.time() * 1000)
        return SimpleNamespace(time=ms // 1000, time_msc=ms)

    adapter = Mt5MarketAdapter()
    adapter._mt5 = FakeMt5(tick_factory=fresh_tick)
    measured = adapter.estimate_tick_clock_skew("XAUUSD.", samples=5, pause_s=0.01)
    assert measured is not None
    skew_ms, mad_ms, count = measured
    assert abs(skew_ms) <= 1000
    assert mad_ms <= 1000
    assert count >= 3


def test_tick_skew_estimator_rejects_stale_and_future_ticks():
    def stale():
        ms = int(time.time() * 1000) - 30_000
        return SimpleNamespace(time=ms // 1000, time_msc=ms)

    def future():
        ms = int(time.time() * 1000) + 30_000
        return SimpleNamespace(time=ms // 1000, time_msc=ms)

    for factory in (stale, future):
        adapter = Mt5MarketAdapter()
        adapter._mt5 = FakeMt5(tick_factory=factory)
        assert adapter.estimate_tick_clock_skew("XAUUSD.", samples=5, pause_s=0.0) is None


def test_broker_clock_match_is_only_a_display_clock_check():
    clock = BrokerClock()
    winter = datetime(2026, 11, 4, 12, 0, tzinfo=timezone.utc)
    assert clock.matches(7200, winter)
    assert not clock.matches(10800, winter)


def test_account_identity_does_not_read_financial_fields():
    class AccountInfo:
        trade_mode = 0
        server = "AronMarkets-Demo"
        company = "Aron Markets"
        currency = "USD"

        @property
        def balance(self):
            raise AssertionError("balance requires A-04")

        @property
        def equity(self):
            raise AssertionError("equity requires A-04")

        @property
        def margin(self):
            raise AssertionError("margin is excluded")

        @property
        def profit(self):
            raise AssertionError("profit requires A-04")

    class IdentityOnlyMt5:
        @staticmethod
        def account_info():
            return AccountInfo()

    adapter = Mt5ReadOnlyAdapter()
    adapter._mt5 = IdentityOnlyMt5()
    assert adapter.account_identity() == {
        "trade_mode": "DEMO",
        "server": "AronMarkets-Demo",
        "company": "Aron Markets",
        "currency": "USD",
    }
