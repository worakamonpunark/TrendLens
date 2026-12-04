-- Proposed diagnostic validation only.
-- Pending SR-02 resolution.
-- Does not modify the database schema.

SELECT
    comment_id,
    video_id,
    source,
    extraction_date,
    published_at_utc,
    published_at_utc AT TIME ZONE 'America/New_York'
        AS published_at_et
FROM youtube.comments
WHERE
    (published_at_utc AT TIME ZONE 'America/New_York')::date
    > extraction_date;
