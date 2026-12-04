-- Final supporting indexes
-- 18 supporting indexes and 9 automatic PK indexes

BEGIN;

CREATE INDEX idx_channel_snapshots_date ON youtube.channel_snapshots USING btree (extraction_date);

CREATE INDEX idx_comment_states_date ON youtube.comment_states USING btree (extraction_date);

CREATE INDEX idx_comments_date_source ON youtube.comments USING btree (extraction_date, source);

CREATE INDEX idx_comments_video_date ON youtube.comments USING btree (video_id, extraction_date);

CREATE INDEX idx_matches_control_channel ON youtube.control_matches USING btree (control_channel_id);

CREATE INDEX idx_matches_control_video ON youtube.control_matches USING btree (control_video_id);

CREATE INDEX idx_matches_date ON youtube.control_matches USING btree (matched_date);

CREATE INDEX idx_matches_listed_category ON youtube.control_matches USING btree (listed_category_id);

CREATE INDEX idx_matches_listed_channel ON youtube.control_matches USING btree (listed_channel_id);

CREATE INDEX idx_control_date ON youtube.control_snapshots USING btree (extraction_date);

CREATE INDEX idx_control_observed_channel ON youtube.control_snapshots USING btree (observed_channel_id);

CREATE INDEX idx_control_snapshots_observed_category_id ON youtube.control_snapshots USING btree (observed_category_id);

CREATE INDEX idx_trending_date_region ON youtube.trending_snapshots USING btree (extraction_date, region);

CREATE INDEX idx_trending_observed_channel ON youtube.trending_snapshots USING btree (observed_channel_id);

CREATE INDEX idx_trending_region_date ON youtube.trending_snapshots USING btree (region, extraction_date);

CREATE INDEX idx_trending_snapshots_observed_category_id ON youtube.trending_snapshots USING btree (observed_category_id);

CREATE INDEX idx_videos_category_id ON youtube.videos USING btree (category_id);

CREATE INDEX idx_videos_channel_id ON youtube.videos USING btree (channel_id);

COMMIT;
