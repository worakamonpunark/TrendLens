-- YouTube Trending and Control Research Project
-- Step 7.4: Relational Database Table Creation
-- Database: youtube_research
-- Schema: youtube
-- Total tables: 9
-- Total columns: 99
-- Primary keys, foreign keys, and additional
-- constraints will be implemented separately.

BEGIN;

CREATE TABLE IF NOT EXISTS "youtube"."categories" (
    "category_id" INTEGER NOT NULL,
    "category_name" TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS "youtube"."channels" (
    "channel_id" TEXT NOT NULL,
    "channel_url" TEXT NOT NULL,
    "channel_title" TEXT NOT NULL,
    "custom_url" TEXT,
    "channel_created_at_utc" TIMESTAMPTZ NOT NULL,
    "country" TEXT
);

CREATE TABLE IF NOT EXISTS "youtube"."videos" (
    "video_id" TEXT NOT NULL,
    "title" TEXT NOT NULL,
    "description" TEXT,
    "tags" TEXT,
    "video_url" TEXT NOT NULL,
    "channel_id" TEXT NOT NULL,
    "category_id" INTEGER NOT NULL,
    "published_at_utc" TIMESTAMPTZ NOT NULL,
    "language" TEXT NOT NULL,
    "duration_sec" INTEGER NOT NULL,
    "definition" TEXT NOT NULL,
    "has_caption" BOOLEAN NOT NULL,
    "live_broadcast" TEXT NOT NULL,
    "made_for_kids" BOOLEAN NOT NULL,
    "paid_placement" BOOLEAN NOT NULL
);

CREATE TABLE IF NOT EXISTS "youtube"."channel_snapshots" (
    "channel_id" TEXT NOT NULL,
    "extraction_date" DATE NOT NULL,
    "source" TEXT NOT NULL,
    "subscriber_count" BIGINT,
    "channel_view_count" BIGINT NOT NULL,
    "channel_video_count" BIGINT NOT NULL,
    "subscribers_hidden" BOOLEAN NOT NULL
);

CREATE TABLE IF NOT EXISTS "youtube"."trending_snapshots" (
    "video_id" TEXT NOT NULL,
    "extraction_date" DATE NOT NULL,
    "region" TEXT NOT NULL,
    "extraction_ts_utc" TIMESTAMPTZ NOT NULL,
    "observed_channel_id" TEXT NOT NULL,
    "observed_published_at_utc" TIMESTAMPTZ NOT NULL,
    "rank" INTEGER NOT NULL,
    "view_count" BIGINT NOT NULL,
    "like_count" BIGINT,
    "comment_count" BIGINT,
    "age_days" DOUBLE PRECISION NOT NULL,
    "views_per_day" DOUBLE PRECISION NOT NULL,
    "engagement_rate" DOUBLE PRECISION,
    "like_ratio" DOUBLE PRECISION,
    "daily_view_gain" BIGINT,
    "rank_change" INTEGER,
    "is_new_entrant" BOOLEAN
);

CREATE TABLE IF NOT EXISTS "youtube"."control_snapshots" (
    "video_id" TEXT NOT NULL,
    "extraction_date" DATE NOT NULL,
    "extraction_ts_utc" TIMESTAMPTZ NOT NULL,
    "observed_channel_id" TEXT NOT NULL,
    "observed_published_at_utc" TIMESTAMPTZ NOT NULL,
    "view_count" BIGINT NOT NULL,
    "like_count" BIGINT,
    "comment_count" BIGINT,
    "age_days" DOUBLE PRECISION NOT NULL,
    "views_per_day" DOUBLE PRECISION NOT NULL,
    "engagement_rate" DOUBLE PRECISION,
    "like_ratio" DOUBLE PRECISION,
    "daily_view_gain" BIGINT
);

CREATE TABLE IF NOT EXISTS "youtube"."comments" (
    "comment_id" TEXT NOT NULL,
    "video_id" TEXT NOT NULL,
    "extraction_date" DATE NOT NULL,
    "region" TEXT,
    "source" TEXT NOT NULL,
    "comment_rank" INTEGER NOT NULL,
    "text" TEXT NOT NULL,
    "like_count" BIGINT NOT NULL,
    "reply_count" BIGINT NOT NULL,
    "published_at_utc" TIMESTAMPTZ NOT NULL,
    "comment_language" TEXT,
    "is_english" BOOLEAN,
    "sentiment_compound" DOUBLE PRECISION,
    "sentiment_label" TEXT
);

CREATE TABLE IF NOT EXISTS "youtube"."comment_states" (
    "video_id" TEXT NOT NULL,
    "extraction_date" DATE NOT NULL,
    "last_pull_utc" TIMESTAMPTZ NOT NULL,
    "last_comment_count" BIGINT,
    "status" TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS "youtube"."control_matches" (
    "listed_video_id" TEXT NOT NULL,
    "control_video_id" TEXT NOT NULL,
    "matched_date" DATE NOT NULL,
    "matched_at_utc" TIMESTAMPTZ NOT NULL,
    "source_data_date" DATE NOT NULL,
    "source_channel_data_date" DATE NOT NULL,
    "listed_category_id" INTEGER NOT NULL,
    "listed_published_at_utc" TIMESTAMPTZ NOT NULL,
    "listed_channel_id" TEXT NOT NULL,
    "listed_subscriber_count" BIGINT NOT NULL,
    "control_published_at_utc" TIMESTAMPTZ NOT NULL,
    "control_channel_id" TEXT NOT NULL,
    "control_subscriber_count" BIGINT NOT NULL,
    "control_channel_data_ts" TIMESTAMP NOT NULL,
    "publication_gap_days" DOUBLE PRECISION NOT NULL,
    "subscriber_ratio" DOUBLE PRECISION NOT NULL,
    "window_days" INTEGER NOT NULL,
    "search_region" TEXT,
    "search_order" TEXT NOT NULL,
    "candidate_pool_size" INTEGER NOT NULL
);

COMMIT;
