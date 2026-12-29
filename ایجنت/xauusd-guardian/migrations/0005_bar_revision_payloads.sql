-- 0005_bar_revision_payloads.sql — complete the audit payload for every bar revision.
-- Historical revisions cannot recover spread/real-volume because older schemas
-- omitted those fields. Preserve that uncertainty explicitly; never fabricate 0.
CREATE TABLE bar_revision_payloads (
    symbol         TEXT NOT NULL,
    timeframe      TEXT NOT NULL,
    time_utc       TEXT NOT NULL,
    content_sha256 TEXT NOT NULL,
    spread_points  INTEGER,
    real_volume    REAL,
    payload_status TEXT NOT NULL CHECK (
        (payload_status = 'CAPTURED' AND spread_points IS NOT NULL AND real_volume IS NOT NULL)
        OR
        (payload_status = 'LEGACY_UNKNOWN' AND spread_points IS NULL AND real_volume IS NULL)
    ),
    PRIMARY KEY (symbol, timeframe, time_utc, content_sha256),
    FOREIGN KEY (symbol, timeframe, time_utc, content_sha256)
        REFERENCES bar_revisions (symbol, timeframe, time_utc, content_sha256)
        ON DELETE CASCADE
);

INSERT INTO bar_revision_payloads (
    symbol, timeframe, time_utc, content_sha256,
    spread_points, real_volume, payload_status
)
SELECT
    r.symbol,
    r.timeframe,
    r.time_utc,
    r.content_sha256,
    b.spread_points,
    b.real_volume,
    CASE
        WHEN b.content_sha256 IS NOT NULL THEN 'CAPTURED'
        ELSE 'LEGACY_UNKNOWN'
    END
FROM bar_revisions AS r
LEFT JOIN bars AS b
    ON b.symbol = r.symbol
    AND b.timeframe = r.timeframe
    AND b.time_utc = r.time_utc
    AND b.content_sha256 = r.content_sha256;
