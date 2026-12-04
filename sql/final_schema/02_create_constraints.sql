-- Final primary, foreign key and CHECK constraints
-- 9 PKs, 16 FKs, 45 CHECK constraints

BEGIN;

ALTER TABLE "youtube"."categories"
ADD CONSTRAINT "pk_categories"
PRIMARY KEY (category_id);

ALTER TABLE "youtube"."channel_snapshots"
ADD CONSTRAINT "pk_channel_snapshots"
PRIMARY KEY (channel_id, extraction_date, source);

ALTER TABLE "youtube"."channels"
ADD CONSTRAINT "pk_channels"
PRIMARY KEY (channel_id);

ALTER TABLE "youtube"."comment_states"
ADD CONSTRAINT "pk_comment_states"
PRIMARY KEY (video_id, extraction_date);

ALTER TABLE "youtube"."comments"
ADD CONSTRAINT "pk_comments"
PRIMARY KEY (comment_id, source, extraction_date);

ALTER TABLE "youtube"."control_matches"
ADD CONSTRAINT "pk_control_matches"
PRIMARY KEY (listed_video_id, control_video_id);

ALTER TABLE "youtube"."control_snapshots"
ADD CONSTRAINT "pk_control_snapshots"
PRIMARY KEY (video_id, extraction_date);

ALTER TABLE "youtube"."trending_snapshots"
ADD CONSTRAINT "pk_trending_snapshots"
PRIMARY KEY (video_id, extraction_date, region);

ALTER TABLE "youtube"."videos"
ADD CONSTRAINT "pk_videos"
PRIMARY KEY (video_id);

ALTER TABLE "youtube"."channel_snapshots"
ADD CONSTRAINT "fk_channel_snapshots_channel_id"
FOREIGN KEY (channel_id) REFERENCES youtube.channels(channel_id);

ALTER TABLE "youtube"."comment_states"
ADD CONSTRAINT "fk_comment_states_video_id"
FOREIGN KEY (video_id) REFERENCES youtube.videos(video_id);

ALTER TABLE "youtube"."comments"
ADD CONSTRAINT "fk_comments_video_id"
FOREIGN KEY (video_id) REFERENCES youtube.videos(video_id);

ALTER TABLE "youtube"."control_matches"
ADD CONSTRAINT "fk_control_matches_control_channel_id"
FOREIGN KEY (control_channel_id) REFERENCES youtube.channels(channel_id);

ALTER TABLE "youtube"."control_matches"
ADD CONSTRAINT "fk_control_matches_control_video_id"
FOREIGN KEY (control_video_id) REFERENCES youtube.videos(video_id);

ALTER TABLE "youtube"."control_matches"
ADD CONSTRAINT "fk_control_matches_listed_category_id"
FOREIGN KEY (listed_category_id) REFERENCES youtube.categories(category_id);

ALTER TABLE "youtube"."control_matches"
ADD CONSTRAINT "fk_control_matches_listed_channel_id"
FOREIGN KEY (listed_channel_id) REFERENCES youtube.channels(channel_id);

ALTER TABLE "youtube"."control_matches"
ADD CONSTRAINT "fk_control_matches_listed_video_id"
FOREIGN KEY (listed_video_id) REFERENCES youtube.videos(video_id);

ALTER TABLE "youtube"."control_snapshots"
ADD CONSTRAINT "fk_control_snapshots_observed_category_id"
FOREIGN KEY (observed_category_id) REFERENCES youtube.categories(category_id);

ALTER TABLE "youtube"."control_snapshots"
ADD CONSTRAINT "fk_control_snapshots_observed_channel_id"
FOREIGN KEY (observed_channel_id) REFERENCES youtube.channels(channel_id);

ALTER TABLE "youtube"."control_snapshots"
ADD CONSTRAINT "fk_control_snapshots_video_id"
FOREIGN KEY (video_id) REFERENCES youtube.videos(video_id);

ALTER TABLE "youtube"."trending_snapshots"
ADD CONSTRAINT "fk_trending_snapshots_observed_category_id"
FOREIGN KEY (observed_category_id) REFERENCES youtube.categories(category_id);

ALTER TABLE "youtube"."trending_snapshots"
ADD CONSTRAINT "fk_trending_snapshots_observed_channel_id"
FOREIGN KEY (observed_channel_id) REFERENCES youtube.channels(channel_id);

ALTER TABLE "youtube"."trending_snapshots"
ADD CONSTRAINT "fk_trending_snapshots_video_id"
FOREIGN KEY (video_id) REFERENCES youtube.videos(video_id);

ALTER TABLE "youtube"."videos"
ADD CONSTRAINT "fk_videos_category_id"
FOREIGN KEY (category_id) REFERENCES youtube.categories(category_id);

ALTER TABLE "youtube"."videos"
ADD CONSTRAINT "fk_videos_channel_id"
FOREIGN KEY (channel_id) REFERENCES youtube.channels(channel_id);

ALTER TABLE "youtube"."categories"
ADD CONSTRAINT "ck_categories_category_id_positive"
CHECK ((category_id > 0));

ALTER TABLE "youtube"."categories"
ADD CONSTRAINT "ck_categories_category_name_nonblank"
CHECK ((category_name ~ '[^[:space:]]'::text));

ALTER TABLE "youtube"."channel_snapshots"
ADD CONSTRAINT "ck_channel_snapshots_channel_video_count_nonnegative"
CHECK ((channel_video_count >= 0));

ALTER TABLE "youtube"."channel_snapshots"
ADD CONSTRAINT "ck_channel_snapshots_channel_view_count_nonnegative"
CHECK ((channel_view_count >= 0));

ALTER TABLE "youtube"."channel_snapshots"
ADD CONSTRAINT "ck_channel_snapshots_source_valid"
CHECK ((source = ANY (ARRAY['trending'::text, 'control'::text])));

ALTER TABLE "youtube"."channel_snapshots"
ADD CONSTRAINT "ck_channel_snapshots_subscriber_count_nonnegative"
CHECK ((subscriber_count >= 0));

ALTER TABLE "youtube"."comment_states"
ADD CONSTRAINT "ck_comment_states_last_comment_count_nonnegative"
CHECK ((last_comment_count >= 0));

ALTER TABLE "youtube"."comment_states"
ADD CONSTRAINT "ck_comment_states_status_nonblank"
CHECK ((status ~ '[^[:space:]]'::text));

ALTER TABLE "youtube"."comments"
ADD CONSTRAINT "ck_comments_comment_rank_positive"
CHECK ((comment_rank >= 1));

ALTER TABLE "youtube"."comments"
ADD CONSTRAINT "ck_comments_control_region_null"
CHECK (((source <> 'control'::text) OR (region IS NULL)));

ALTER TABLE "youtube"."comments"
ADD CONSTRAINT "ck_comments_like_count_nonnegative"
CHECK ((like_count >= 0));

ALTER TABLE "youtube"."comments"
ADD CONSTRAINT "ck_comments_reply_count_nonnegative"
CHECK ((reply_count >= 0));

ALTER TABLE "youtube"."comments"
ADD CONSTRAINT "ck_comments_sentiment_compound_range"
CHECK (((sentiment_compound >= ('-1'::integer)::double precision) AND (sentiment_compound <= (1)::double precision)));

ALTER TABLE "youtube"."comments"
ADD CONSTRAINT "ck_comments_sentiment_missingness_consistent"
CHECK (((sentiment_compound IS NULL) = (sentiment_label IS NULL)));

ALTER TABLE "youtube"."comments"
ADD CONSTRAINT "ck_comments_source_valid"
CHECK ((source = ANY (ARRAY['trending'::text, 'control'::text])));

ALTER TABLE "youtube"."comments"
ADD CONSTRAINT "ck_comments_trending_region_required"
CHECK (((source <> 'trending'::text) OR ((region IS NOT NULL) AND (region ~ '[^[:space:]]'::text))));

ALTER TABLE "youtube"."control_matches"
ADD CONSTRAINT "ck_control_matches_candidate_pool_size_positive"
CHECK ((candidate_pool_size >= 1));

ALTER TABLE "youtube"."control_matches"
ADD CONSTRAINT "ck_control_matches_control_publication_before_match"
CHECK ((control_published_at_utc <= matched_at_utc));

ALTER TABLE "youtube"."control_matches"
ADD CONSTRAINT "ck_control_matches_control_subscriber_count_positive"
CHECK ((control_subscriber_count > 0));

ALTER TABLE "youtube"."control_matches"
ADD CONSTRAINT "ck_control_matches_different_channels"
CHECK ((listed_channel_id <> control_channel_id));

ALTER TABLE "youtube"."control_matches"
ADD CONSTRAINT "ck_control_matches_different_videos"
CHECK ((listed_video_id <> control_video_id));

ALTER TABLE "youtube"."control_matches"
ADD CONSTRAINT "ck_control_matches_listed_publication_before_match"
CHECK ((listed_published_at_utc <= matched_at_utc));

ALTER TABLE "youtube"."control_matches"
ADD CONSTRAINT "ck_control_matches_listed_subscriber_count_positive"
CHECK ((listed_subscriber_count > 0));

ALTER TABLE "youtube"."control_matches"
ADD CONSTRAINT "ck_control_matches_publication_gap_days_nonnegative"
CHECK (((publication_gap_days >= (0)::double precision) AND (publication_gap_days < 'Infinity'::double precision)));

ALTER TABLE "youtube"."control_matches"
ADD CONSTRAINT "ck_control_matches_publication_gap_within_window"
CHECK ((publication_gap_days <= (window_days)::double precision));

ALTER TABLE "youtube"."control_matches"
ADD CONSTRAINT "ck_control_matches_subscriber_ratio_range"
CHECK (((subscriber_ratio >= (0.5)::double precision) AND (subscriber_ratio <= (2)::double precision)));

ALTER TABLE "youtube"."control_matches"
ADD CONSTRAINT "ck_control_matches_window_days_valid"
CHECK ((window_days = ANY (ARRAY[3, 7])));

ALTER TABLE "youtube"."control_snapshots"
ADD CONSTRAINT "ck_control_snapshots_age_days_nonnegative"
CHECK (((age_days >= (0)::double precision) AND (age_days < 'Infinity'::double precision)));

ALTER TABLE "youtube"."control_snapshots"
ADD CONSTRAINT "ck_control_snapshots_comment_count_nonnegative"
CHECK ((comment_count >= 0));

ALTER TABLE "youtube"."control_snapshots"
ADD CONSTRAINT "ck_control_snapshots_engagement_rate_nonnegative"
CHECK (((engagement_rate >= (0)::double precision) AND (engagement_rate < 'Infinity'::double precision)));

ALTER TABLE "youtube"."control_snapshots"
ADD CONSTRAINT "ck_control_snapshots_like_count_nonnegative"
CHECK ((like_count >= 0));

ALTER TABLE "youtube"."control_snapshots"
ADD CONSTRAINT "ck_control_snapshots_like_ratio_nonnegative"
CHECK (((like_ratio >= (0)::double precision) AND (like_ratio < 'Infinity'::double precision)));

ALTER TABLE "youtube"."control_snapshots"
ADD CONSTRAINT "ck_control_snapshots_publication_before_extraction"
CHECK ((observed_published_at_utc <= extraction_ts_utc));

ALTER TABLE "youtube"."control_snapshots"
ADD CONSTRAINT "ck_control_snapshots_view_count_nonnegative"
CHECK ((view_count >= 0));

ALTER TABLE "youtube"."control_snapshots"
ADD CONSTRAINT "ck_control_snapshots_views_per_day_nonnegative"
CHECK (((views_per_day >= (0)::double precision) AND (views_per_day < 'Infinity'::double precision)));

ALTER TABLE "youtube"."trending_snapshots"
ADD CONSTRAINT "ck_trending_snapshots_age_days_nonnegative"
CHECK (((age_days >= (0)::double precision) AND (age_days < 'Infinity'::double precision)));

ALTER TABLE "youtube"."trending_snapshots"
ADD CONSTRAINT "ck_trending_snapshots_comment_count_nonnegative"
CHECK ((comment_count >= 0));

ALTER TABLE "youtube"."trending_snapshots"
ADD CONSTRAINT "ck_trending_snapshots_engagement_rate_nonnegative"
CHECK (((engagement_rate >= (0)::double precision) AND (engagement_rate < 'Infinity'::double precision)));

ALTER TABLE "youtube"."trending_snapshots"
ADD CONSTRAINT "ck_trending_snapshots_like_count_nonnegative"
CHECK ((like_count >= 0));

ALTER TABLE "youtube"."trending_snapshots"
ADD CONSTRAINT "ck_trending_snapshots_like_ratio_nonnegative"
CHECK (((like_ratio >= (0)::double precision) AND (like_ratio < 'Infinity'::double precision)));

ALTER TABLE "youtube"."trending_snapshots"
ADD CONSTRAINT "ck_trending_snapshots_rank_positive"
CHECK ((rank >= 1));

ALTER TABLE "youtube"."trending_snapshots"
ADD CONSTRAINT "ck_trending_snapshots_region_nonblank"
CHECK ((region ~ '[^[:space:]]'::text));

ALTER TABLE "youtube"."trending_snapshots"
ADD CONSTRAINT "ck_trending_snapshots_view_count_nonnegative"
CHECK ((view_count >= 0));

ALTER TABLE "youtube"."trending_snapshots"
ADD CONSTRAINT "ck_trending_snapshots_views_per_day_nonnegative"
CHECK (((views_per_day >= (0)::double precision) AND (views_per_day < 'Infinity'::double precision)));

ALTER TABLE "youtube"."videos"
ADD CONSTRAINT "ck_videos_duration_sec_nonnegative"
CHECK ((duration_sec >= 0));

COMMIT;
