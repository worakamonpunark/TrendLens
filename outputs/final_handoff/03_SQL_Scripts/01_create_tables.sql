-- Final validated relational database schema
-- 9 tables, 101 columns, 77 required columns

BEGIN;

CREATE SCHEMA "youtube";

CREATE TABLE "youtube"."categories" (
    "category_id" integer NOT NULL,
    "category_name" text NOT NULL
);

CREATE TABLE "youtube"."channels" (
    "channel_id" text NOT NULL,
    "channel_url" text NOT NULL,
    "channel_title" text NOT NULL,
    "custom_url" text,
    "channel_created_at_utc" timestamp with time zone NOT NULL,
    "country" text
);

CREATE TABLE "youtube"."videos" (
    "video_id" text NOT NULL,
    "title" text NOT NULL,
    "description" text,
    "tags" text,
    "video_url" text NOT NULL,
    "channel_id" text NOT NULL,
    "category_id" integer NOT NULL,
    "published_at_utc" timestamp with time zone NOT NULL,
    "language" text NOT NULL,
    "duration_sec" integer NOT NULL,
    "definition" text NOT NULL,
    "has_caption" boolean NOT NULL,
    "live_broadcast" text NOT NULL,
    "made_for_kids" boolean NOT NULL,
    "paid_placement" boolean NOT NULL
);

CREATE TABLE "youtube"."channel_snapshots" (
    "channel_id" text NOT NULL,
    "extraction_date" date NOT NULL,
    "source" text NOT NULL,
    "subscriber_count" bigint,
    "channel_view_count" bigint NOT NULL,
    "channel_video_count" bigint NOT NULL,
    "subscribers_hidden" boolean NOT NULL
);

CREATE TABLE "youtube"."trending_snapshots" (
    "video_id" text NOT NULL,
    "extraction_date" date NOT NULL,
    "region" text NOT NULL,
    "extraction_ts_utc" timestamp with time zone NOT NULL,
    "observed_channel_id" text NOT NULL,
    "observed_published_at_utc" timestamp with time zone NOT NULL,
    "rank" integer NOT NULL,
    "view_count" bigint NOT NULL,
    "like_count" bigint,
    "comment_count" bigint,
    "age_days" double precision NOT NULL,
    "views_per_day" double precision NOT NULL,
    "engagement_rate" double precision,
    "like_ratio" double precision,
    "daily_view_gain" bigint,
    "rank_change" integer,
    "is_new_entrant" boolean,
    "observed_category_id" integer NOT NULL
);

CREATE TABLE "youtube"."control_snapshots" (
    "video_id" text NOT NULL,
    "extraction_date" date NOT NULL,
    "extraction_ts_utc" timestamp with time zone NOT NULL,
    "observed_channel_id" text NOT NULL,
    "observed_published_at_utc" timestamp with time zone NOT NULL,
    "view_count" bigint NOT NULL,
    "like_count" bigint,
    "comment_count" bigint,
    "age_days" double precision NOT NULL,
    "views_per_day" double precision NOT NULL,
    "engagement_rate" double precision,
    "like_ratio" double precision,
    "daily_view_gain" bigint,
    "observed_category_id" integer NOT NULL
);

CREATE TABLE "youtube"."comments" (
    "comment_id" text NOT NULL,
    "video_id" text NOT NULL,
    "extraction_date" date NOT NULL,
    "region" text,
    "source" text NOT NULL,
    "comment_rank" integer NOT NULL,
    "text" text NOT NULL,
    "like_count" bigint NOT NULL,
    "reply_count" bigint NOT NULL,
    "published_at_utc" timestamp with time zone NOT NULL,
    "comment_language" text,
    "is_english" boolean,
    "sentiment_compound" double precision,
    "sentiment_label" text
);

CREATE TABLE "youtube"."comment_states" (
    "video_id" text NOT NULL,
    "extraction_date" date NOT NULL,
    "last_pull_utc" timestamp with time zone NOT NULL,
    "last_comment_count" bigint,
    "status" text NOT NULL
);

CREATE TABLE "youtube"."control_matches" (
    "listed_video_id" text NOT NULL,
    "control_video_id" text NOT NULL,
    "matched_date" date NOT NULL,
    "matched_at_utc" timestamp with time zone NOT NULL,
    "source_data_date" date NOT NULL,
    "source_channel_data_date" date NOT NULL,
    "listed_category_id" integer NOT NULL,
    "listed_published_at_utc" timestamp with time zone NOT NULL,
    "listed_channel_id" text NOT NULL,
    "listed_subscriber_count" bigint NOT NULL,
    "control_published_at_utc" timestamp with time zone NOT NULL,
    "control_channel_id" text NOT NULL,
    "control_subscriber_count" bigint NOT NULL,
    "control_channel_data_ts" timestamp without time zone NOT NULL,
    "publication_gap_days" double precision NOT NULL,
    "subscriber_ratio" double precision NOT NULL,
    "window_days" integer NOT NULL,
    "search_region" text,
    "search_order" text NOT NULL,
    "candidate_pool_size" integer NOT NULL
);

COMMIT;
