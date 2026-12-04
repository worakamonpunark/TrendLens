-- YouTube Research Database

-- Starter analytical queries

-- All examples are read-only.

-- Sentiment averages are observation-weighted.

BEGIN TRANSACTION READ ONLY;

SET LOCAL search_path TO youtube, public;

SET LOCAL TIME ZONE 'America/New_York';

-- Q01 — Database Table Inventory

SELECT table_name
FROM information_schema.tables
WHERE table_schema = 'youtube'
  AND table_type = 'BASE TABLE'
ORDER BY table_name;

-- Q02 — Trending Observation Coverage

SELECT
    extraction_date,
    COUNT(DISTINCT region) AS observed_regions,
    COUNT(*) AS trending_observations,
    COUNT(DISTINCT video_id) AS unique_videos
FROM youtube.trending_snapshots
GROUP BY extraction_date
ORDER BY extraction_date;

-- Q03 — Regional Trending Observations

SELECT
    region,
    COUNT(*) AS trending_observations,
    COUNT(DISTINCT video_id) AS unique_videos
FROM youtube.trending_snapshots
GROUP BY region
ORDER BY trending_observations DESC;

-- Q04 — Historical Category Distribution

SELECT
    c.category_name,
    COUNT(*) AS trending_observations,
    COUNT(DISTINCT t.video_id) AS unique_videos
FROM youtube.trending_snapshots AS t
JOIN youtube.categories AS c
    ON t.observed_category_id = c.category_id
GROUP BY c.category_name
ORDER BY trending_observations DESC;

-- Q05 — Control Observation Coverage

SELECT
    extraction_date,
    COUNT(*) AS control_observations,
    COUNT(DISTINCT video_id) AS unique_videos
FROM youtube.control_snapshots
GROUP BY extraction_date
ORDER BY extraction_date;

-- Q06 — Comment Observations and Unique Comments

SELECT
    source,
    COUNT(*) AS comment_observations,
    COUNT(DISTINCT comment_id) AS unique_comments
FROM youtube.comments
GROUP BY source
ORDER BY source;

-- Q07 — Sentiment Coverage by Source

SELECT
    source,
    COUNT(*) AS comment_observations,
    COUNT(sentiment_compound) AS scored_observations,
    ROUND(
        100.0 * COUNT(sentiment_compound)
        / NULLIF(COUNT(*), 0),
        2
    ) AS sentiment_coverage_pct,
    AVG(sentiment_compound) AS mean_observed_sentiment
FROM youtube.comments
GROUP BY source
ORDER BY source;

-- Q08 — Control Matching Distribution

WITH match_counts AS (
    SELECT
        listed_video_id,
        COUNT(*) AS controls_per_video
    FROM youtube.control_matches
    GROUP BY listed_video_id
)
SELECT
    controls_per_video,
    COUNT(*) AS listed_videos
FROM match_counts
GROUP BY controls_per_video
ORDER BY controls_per_video;

-- Q09 — Videos Observed in Both Populations

SELECT DISTINCT video_id
FROM youtube.trending_snapshots

INTERSECT

SELECT DISTINCT video_id
FROM youtube.control_snapshots;

-- Q10 — Trending Observations with Video Metadata

SELECT
    t.video_id,
    v.title,
    t.extraction_date,
    t.region,
    t.rank,
    t.view_count,
    t.like_count,
    t.comment_count
FROM youtube.trending_snapshots AS t
JOIN youtube.videos AS v
    ON t.video_id = v.video_id
ORDER BY
    t.extraction_date DESC,
    t.region,
    t.rank
LIMIT 100;

ROLLBACK;
