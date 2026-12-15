-- 0004_signal_lifecycle.sql — additive signal lifecycle ledger.
-- Keep the immutable signals table and its primary key unchanged. This sidecar
-- records whether each published signal remains active after recomputation.
CREATE TABLE signal_states (
    symbol        TEXT NOT NULL,
    timeframe     TEXT NOT NULL,
    bar_time_utc  TEXT NOT NULL,
    strategy_id   TEXT NOT NULL,
    status        TEXT NOT NULL CHECK (status IN ('ACTIVE', 'RETRACTED')),
    retracted_utc TEXT,
    PRIMARY KEY (symbol, timeframe, bar_time_utc, strategy_id)
);

CREATE INDEX idx_signal_states_status_window
    ON signal_states (symbol, timeframe, strategy_id, status, bar_time_utc);

INSERT INTO signal_states (symbol, timeframe, bar_time_utc, strategy_id, status, retracted_utc)
SELECT symbol, timeframe, bar_time_utc, strategy_id, 'ACTIVE', NULL
FROM signals;
