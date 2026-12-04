-- Temporal diagnostics
-- These queries report exceptions without rejecting data.

-- TEMP-VID-01
SELECT
    video_id,
    extraction_date,
    region,
    observed_published_at_utc,
    extraction_ts_utc,
    EXTRACT(
        EPOCH FROM (
            observed_published_at_utc - extraction_ts_utc
        )
    ) AS publication_after_extraction_seconds
FROM youtube.trending_snapshots
WHERE observed_published_at_utc > extraction_ts_utc
ORDER BY extraction_date, video_id, region;

-- TEMP-COM-01
SELECT
    comment_id,
    video_id,
    source,
    extraction_date,
    published_at_utc,
    published_at_utc AT TIME ZONE
        'America/New_York' AS published_at_et
FROM youtube.comments
WHERE (
    published_at_utc AT TIME ZONE 'America/New_York'
)::date > extraction_date
ORDER BY extraction_date, comment_id, source;

-- Expected diagnostic counts after the final historical load
SELECT
    'TEMP-VID-01' AS exception_id,
    1 AS expected_exceptions,
    COUNT(*) AS actual_exceptions,
    CASE
        WHEN COUNT(*) = 1 THEN 'MATCH'
        ELSE 'REVIEW REQUIRED'
    END AS reconciliation_status
FROM youtube.trending_snapshots
WHERE observed_published_at_utc > extraction_ts_utc

UNION ALL

SELECT
    'TEMP-COM-01',
    159,
    COUNT(*),
    CASE
        WHEN COUNT(*) = 159 THEN 'MATCH'
        ELSE 'REVIEW REQUIRED'
    END
FROM youtube.comments
WHERE (
    published_at_utc AT TIME ZONE 'America/New_York'
)::date > extraction_date;
