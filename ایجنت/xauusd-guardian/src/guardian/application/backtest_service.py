"""Read-only SQLite adapter for the Phase 6 backtest."""
from __future__ import annotations

import sqlite3
from datetime import datetime, timezone

from guardian.contracts.market import MarketBar, Timeframe
from guardian.domain.backtest import BacktestError, BacktestResult, BacktestSpec, run_backtest


class BacktestService:
    """Load non-quarantined historical bars and delegate to the pure engine.

    This service performs SELECTs only. It never writes signals, reports, or database
    state, and it has no broker or account-data dependency.
    """

    def __init__(self, conn: sqlite3.Connection) -> None:
        self._conn = conn

    def load_bars(self, *, symbol: str, timeframe: Timeframe) -> list[MarketBar]:
        if not isinstance(symbol, str) or not symbol.strip():
            raise BacktestError("symbol is required")
        if timeframe is not Timeframe.M5:
            raise BacktestError("Phase 6 v1 supports M5 only")
        try:
            rows = self._conn.execute(
                "SELECT symbol, timeframe, time_utc, open, high, low, close, "
                "tick_volume, spread_points, real_volume "
                "FROM bars NOT INDEXED WHERE symbol = ? AND timeframe = ? "
                "AND run_id NOT IN (SELECT run_id FROM feed_runs WHERE status = 'QUARANTINED') "
                "ORDER BY rowid",
                (symbol, timeframe.value),
            ).fetchall()
        except sqlite3.Error as exc:
            raise BacktestError(f"unable to read historical bars: {exc}") from exc
        if not rows:
            raise BacktestError("no non-quarantined historical bars found")

        result: list[MarketBar] = []
        for index, row in enumerate(rows):
            try:
                stamp = datetime.fromisoformat(str(row["time_utc"]))
                if stamp.tzinfo is None or stamp.utcoffset() is None:
                    raise BacktestError(f"stored bar timestamp is naive at row {index}")
                result.append(
                    MarketBar(
                        symbol=str(row["symbol"]),
                        timeframe=Timeframe(str(row["timeframe"])),
                        time_utc=stamp.astimezone(timezone.utc),
                        open=row["open"],
                        high=row["high"],
                        low=row["low"],
                        close=row["close"],
                        tick_volume=row["tick_volume"],
                        spread_points=row["spread_points"],
                        real_volume=row["real_volume"],
                    )
                )
            except BacktestError:
                raise
            except (TypeError, ValueError, OverflowError) as exc:
                raise BacktestError(f"invalid stored bar at row {index}: {exc}") from exc
        return result

    def run(self, spec: BacktestSpec) -> BacktestResult:
        bars = self.load_bars(symbol=spec.symbol, timeframe=spec.timeframe)
        return run_backtest(bars, spec)
