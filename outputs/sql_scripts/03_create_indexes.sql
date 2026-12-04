-- ==================================================
-- YouTube Trending Research Database
-- Script: 03_create_indexes.sql
-- Purpose: Create additional PostgreSQL indexes
-- Schema: youtube
-- Additional indexes: 16
-- Existing primary key indexes: 9
-- Expected total indexes: 25
-- Prerequisites:
-- 01_create_tables.sql
-- 02_create_constraints.sql
-- ==================================================

BEGIN;

-- Index: idx_videos_category_id
-- Category: Foreign Key Support
-- Purpose: Category joins and category-based analysis
CREATE INDEX "idx_videos_category_id"
        ON "youtube"."videos"
        USING btree ("category_id");

-- Index: idx_videos_channel_id
-- Category: Foreign Key Support
-- Purpose: Channel joins and video retrieval
CREATE INDEX "idx_videos_channel_id"
        ON "youtube"."videos"
        USING btree ("channel_id");

-- Index: idx_trending_observed_channel
-- Category: Foreign Key Support
-- Purpose: Historical trending channel joins
CREATE INDEX "idx_trending_observed_channel"
        ON "youtube"."trending_snapshots"
        USING btree ("observed_channel_id");

-- Index: idx_control_observed_channel
-- Category: Foreign Key Support
-- Purpose: Historical control channel joins
CREATE INDEX "idx_control_observed_channel"
        ON "youtube"."control_snapshots"
        USING btree ("observed_channel_id");

-- Index: idx_comments_video_date
-- Category: Foreign Key Support
-- Purpose: Video comment retrieval and temporal analysis
CREATE INDEX "idx_comments_video_date"
        ON "youtube"."comments"
        USING btree ("video_id", "extraction_date");

-- Index: idx_matches_control_video
-- Category: Foreign Key Support
-- Purpose: Reverse control video matching lookup
CREATE INDEX "idx_matches_control_video"
        ON "youtube"."control_matches"
        USING btree ("control_video_id");

-- Index: idx_matches_listed_channel
-- Category: Foreign Key Support
-- Purpose: Trending channel joins
CREATE INDEX "idx_matches_listed_channel"
        ON "youtube"."control_matches"
        USING btree ("listed_channel_id");

-- Index: idx_matches_control_channel
-- Category: Foreign Key Support
-- Purpose: Control channel joins
CREATE INDEX "idx_matches_control_channel"
        ON "youtube"."control_matches"
        USING btree ("control_channel_id");

-- Index: idx_matches_listed_category
-- Category: Foreign Key Support
-- Purpose: Matched video category joins
CREATE INDEX "idx_matches_listed_category"
        ON "youtube"."control_matches"
        USING btree ("listed_category_id");

-- Index: idx_trending_date_region
-- Category: Analytical and Loading
-- Purpose: Daily regional batch retrieval and replacement
CREATE INDEX "idx_trending_date_region"
        ON "youtube"."trending_snapshots"
        USING btree ("extraction_date", "region");

-- Index: idx_trending_region_date
-- Category: Analytical and Loading
-- Purpose: Regional time-series analysis
CREATE INDEX "idx_trending_region_date"
        ON "youtube"."trending_snapshots"
        USING btree ("region", "extraction_date");

-- Index: idx_control_date
-- Category: Analytical and Loading
-- Purpose: Daily control snapshot retrieval
CREATE INDEX "idx_control_date"
        ON "youtube"."control_snapshots"
        USING btree ("extraction_date");

-- Index: idx_channel_snapshots_date
-- Category: Analytical and Loading
-- Purpose: Daily channel snapshot retrieval
CREATE INDEX "idx_channel_snapshots_date"
        ON "youtube"."channel_snapshots"
        USING btree ("extraction_date");

-- Index: idx_comments_date_source
-- Category: Analytical and Loading
-- Purpose: Daily comments by collection source
CREATE INDEX "idx_comments_date_source"
        ON "youtube"."comments"
        USING btree ("extraction_date", "source");

-- Index: idx_comment_states_date
-- Category: Analytical and Loading
-- Purpose: Daily comment collection monitoring
CREATE INDEX "idx_comment_states_date"
        ON "youtube"."comment_states"
        USING btree ("extraction_date");

-- Index: idx_matches_date
-- Category: Analytical and Loading
-- Purpose: Date-based matching retrieval
CREATE INDEX "idx_matches_date"
        ON "youtube"."control_matches"
        USING btree ("matched_date");

COMMIT;
