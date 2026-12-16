"""F06: the EMA strategy actually executes the supplied StrategySpec periods."""

from __future__ import annotations

import math
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path

import pytest

from guardian.application.signal_service import SignalService
from guardian.contracts.market import FeedRun, MarketBar, Timeframe
from guardian.contracts.signals import SignalError, StrategySpec
from guardian.domain.strategy import ema_cross
from guardian.storage.db import apply_migrations, connect
from guardian.storage.market_store import MarketStore

MIGRATIONS = Path(__file__).resolve().parents[2] / "migrations"
T0 = datetime(2026, 11, 5, 8, 0, tzinfo=timezone.utc)
NOW = T0 + timedelta(minutes=5 * 260 + 5)


def spec(fast: int, slow: int) -> StrategySpec:
    return StrategySpec(
        id="ema_cross_v1",
        version="1",
        params={"fast": Decimal(fast), "slow": Decimal(slow)},
        warmup_bars=slow,
    )


def bars(n: int = 260) -> list[MarketBar]:
    out = []
    for i in range(n):
        price = 100.0 + 20.0 * math.sin(i / 9.0)
        out.append(
            MarketBar(
                symbol="XAUUSD.",
                timeframe=Timeframe.M5,
                time_utc=T0 + timedelta(minutes=5 * i),
                open=price,
                high=price + 1,
                low=price - 1,
                close=price,
                tick_volume=1,
            )
        )
    return out


def digest(signals):
    return [(s.bar_time_utc, s.direction, s.strength, s.reason_code) for s in signals]


def test_materially_different_periods_produce_different_execution():
    data = bars()
    default = digest(ema_cross.evaluate(data, now=NOW))
    fast10 = digest(ema_cross.evaluate(data, now=NOW, spec=spec(10, 30)))
    fast5 = digest(ema_cross.evaluate(data, now=NOW, spec=spec(5, 100)))
    assert default and fast10 and fast5
    assert fast10 != default
    assert fast5 != default
    assert fast10 != fast5


def test_default_spec_matches_explicit_20_50():
    data = bars()
    assert digest(ema_cross.evaluate(data, now=NOW)) == digest(
        ema_cross.evaluate(data, now=NOW, spec=spec(20, 50))
    )


def test_warmup_follows_the_supplied_slow_period():
    data = bars()
    with pytest.raises(SignalError, match="insufficient bars: need 100"):
        ema_cross.evaluate(data[:60], now=NOW, spec=spec(5, 100))
    assert ema_cross.evaluate(data[:60], now=NOW, spec=spec(10, 30))


@pytest.mark.parametrize(
    "params",
    [
        {},
        {"fast": Decimal(20)},
        {"slow": Decimal(50)},
        {"fast": Decimal(50), "slow": Decimal(50)},
        {"fast": Decimal(60), "slow": Decimal(50)},
        {"fast": Decimal("2.5"), "slow": Decimal(50)},
        {"fast": Decimal(0), "slow": Decimal(50)},
    ],
)
def test_invalid_spec_params_fail_closed(params):
    bad = StrategySpec(id="ema_cross_v1", version="1", params=params, warmup_bars=50)
    with pytest.raises(SignalError):
        ema_cross.evaluate(bars(), now=NOW, spec=bad)


def test_unsupported_spec_fields_are_rejected():
    with pytest.raises(SignalError, match="unknown params"):
        StrategySpec(
            id="ema_cross_v1",
            version="1",
            params={"fast": Decimal(20), "slow": Decimal(50), "signal_expiry": Decimal(3)},
            warmup_bars=50,
        )


def _conn(tmp_path: Path, name: str):
    conn = connect(tmp_path / name)
    apply_migrations(conn, MIGRATIONS)
    return conn


def _seed(conn, data: list[MarketBar]) -> None:
    store = MarketStore(conn, quota_bytes=50_000_000)
    store.record_run_start(
        FeedRun(
            run_id="run-1",
            symbol="XAUUSD.",
            kind="bars",
            timeframe=Timeframe.M5,
            started_utc=T0,
            status="OK",
        )
    )
    store.upsert_bars("run-1", data)


def test_signal_service_executes_the_supplied_spec(tmp_path):
    data = bars()
    conn_default = _conn(tmp_path, "default.sqlite3")
    _seed(conn_default, data)
    conn_custom = _conn(tmp_path, "custom.sqlite3")
    _seed(conn_custom, data)

    default = SignalService(conn_default).run(now=NOW)
    custom = SignalService(conn_custom, spec=spec(10, 30)).run(now=NOW)

    assert default.signals and custom.signals
    assert [(s.bar_time_utc, s.direction) for s in custom.signals] != [
        (s.bar_time_utc, s.direction) for s in default.signals
    ]
    assert custom.run.run_id != default.run.run_id


def test_signal_service_rejects_invalid_spec_params(tmp_path):
    conn = _conn(tmp_path, "invalid.sqlite3")
    with pytest.raises(SignalError):
        SignalService(conn, spec=spec(60, 50))
