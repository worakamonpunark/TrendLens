# Data folder: what to put in `data/` and what the files look like

The raw data (about 1 GB) is **not on GitHub**: it is too large and it contains comment text. Download the whole folder from the shared Drive (open with your Columbia LionMail account):
https://drive.google.com/drive/folders/15pk1wCkiDO79PWBLgFcfEd4RxtmNziCL?usp=drive_link

Put the downloaded files into `TrendLens/data/` so that the project looks like this. Keep the names as they are; the notebooks read the files through `config.py`.

```
TrendLens/
└── data/
    ├── youtube_videos.csv          one row per video per country per day (the trending lists, 40 columns)
    ├── youtube_channels.csv        channel data (11 columns)
    ├── youtube_categories.csv      category_id and category_name (2 columns)
    ├── youtube_comment_state.csv   which videos had comments pulled, when, and the status (5 columns)
    ├── comments/                   youtube_comments_<date>.csv, one file per day (section 3)
    ├── raw/                        <date>_<country>_videos.json, one file per day and country (section 4)
    └── control/                    control_videos.csv, control_channels.csv, control_comments.csv, control_matches.csv (section 5)
```

**Do not add other files to `data/`** (no notes, no README, no exports). Notebook 05 lists every file in this folder and expects only the files above.

## 1. General format

The files are UTF-8 CSV with a byte-order mark (read them with `encoding="utf-8-sig"`). Dates are `YYYY-MM-DD`; times are saved in UTC and in US Eastern time (columns ending `_utc` and `_et`). Collection window: 2026-11-12 to 2026-11-27 (8 countries from 2026-11-12, all 24 from 2026-11-16). Column definitions of the database tables: `docs/handoff/final_data_dictionary.csv`.

## 2. The four files in `data/`

| File | Columns |
|---|---|
| `youtube_categories.csv` (2) | `category_id`, `category_name` |
| `youtube_comment_state.csv` (5) | `extraction_date`, `video_id`, `last_pull_utc`, `last_comment_count`, `status` |
| `youtube_channels.csv` (11) | `channel_id`, `channel_url`, `extraction_date`, `channel_title`, `custom_url`, `channel_created_at_utc`, `country`, `subscribers_hidden`, `subscriber_count`, `channel_view_count`, `channel_video_count` |
| `youtube_videos.csv` (40) | `extraction_date`, `extraction_ts_et`, `extraction_ts_utc`, `region`, `rank`, `video_id`, `title`, `description`, `tags`, `video_url`, `channel_id`, `channel_title`, `channel_url`, `category_id`, `category_name`, `published_at_utc`, `published_at_et`, `et_publish_day`, `et_publish_hour`, `local_publish_day`, `local_publish_hour`, `language`, `duration_sec`, `definition`, `has_caption`, `live_broadcast`, `made_for_kids`, `paid_placement`, `view_count`, `like_count`, `comment_count`, `age_days`, `views_per_day`, `engagement_rate`, `like_ratio`, `duration_min`, `duration_bucket`, `daily_view_gain`, `rank_change`, `is_new_entrant` |

## 3. `data/comments/`

**What goes here:** one CSV per collection day, named `youtube_comments_<YYYY-MM-DD>.csv` (the file for 2026-11-23 is `youtube_comments_2026-11-23_backfill.csv`). Up to 2,000 comments per video. No commenter names or author IDs are collected.

**Columns (14), in this order**

| Column | Meaning |
|---|---|
| `extraction_date` | day of the collection run |
| `comment_id` | YouTube comment ID |
| `video_id` | the video the comment belongs to (links to `youtube_videos.csv`) |
| `region` | country code of the trending list |
| `comment_rank` | position of the comment among the pulled comments of that video |
| `text` | comment text |
| `like_count`, `reply_count` | likes and replies on the comment |
| `published_at_utc`, `published_at_et` | time the comment was written (UTC and US Eastern) |
| `comment_language` | detected language |
| `is_english` | True or False |
| `sentiment_compound` | VADER score from -1 to +1 (empty when the comment was not scored) |
| `sentiment_label` | `positive`, `neutral` or `negative`, from the VADER score |

An invented example row (not real data):

```
extraction_date,comment_id,video_id,region,comment_rank,text,like_count,reply_count,published_at_utc,published_at_et,comment_language,is_english,sentiment_compound,sentiment_label
2026-11-13,Ugx...,AbCdEfGhIjK,US,1,"Great video!",120,3,2026-11-13 23:58:56,2026-11-13 18:58:56,en,True,0.6588,positive
```

The column descriptions of the final `comments` table are on GitHub: `outputs/final_handoff/02_Database_Design/table_schemas/comments_schema.csv` and `outputs/final_handoff/02_Database_Design/data_dictionaries/comments_dictionary.csv`. The Flask dashboard does not need this folder: it reads only the saved tables in `outputs/analysis/`.

## 4. `data/raw/`

Raw answers of the YouTube Data API v3, saved before any cleaning so the cleaning can be re-run at any time. **Notebook 05 needs it.**

**What goes here:** one JSON file per day and country, named `<YYYY-MM-DD>_<country code>_videos.json`, for example `2026-11-13_US_videos.json` (8 countries from 2026-11-12, all 24 from 2026-11-16).

**Structure of a file:** a list with one object per trending video (up to 200). Each object is the API's `videos` resource plus one field we add:

| Field | Content |
|---|---|
| `id`, `kind`, `etag` | video ID and API metadata |
| `snippet` | `publishedAt`, `channelId`, `title`, `description`, `tags`, `categoryId`, `channelTitle`, `defaultLanguage`, `thumbnails` and more |
| `contentDetails` | `duration` (ISO 8601), `definition`, `caption`, `licensedContent` and more |
| `status` | `privacyStatus`, `madeForKids`, `embeddable` and more |
| `statistics` | `viewCount`, `likeCount`, `commentCount` (as text) |
| `paidProductPlacementDetails` | `hasPaidProductPlacement` |
| `list_position` | rank of the video in that country's list on that day (added by our extraction script) |

## 5. `data/control/`

Control videos: videos that never trended, matched to trending videos by category, publication date and channel size (US, CA, GB and AU). Written by `extraction/collect_controls.py`.

| File | Rows are | Columns |
|---|---|---|
| `control_videos.csv` | control videos | 37, the same video columns as `youtube_videos.csv` but without `rank`, `rank_change` and `is_new_entrant` |
| `control_channels.csv` | channels of the control videos | 11, same as `youtube_channels.csv` |
| `control_comments.csv` | comments on control videos (contains comment text) | 14, same as `comments/` (see `../comments/README.md`) |
| `control_matches.csv` | which control video was matched to which trending video | 20 (see below) |

**`control_matches.csv` columns:** `listed_video_id` (the trending video), `control_video_id`, `matched_date`, `matched_at_utc`, `source_data_date`, `source_channel_data_date`, `listed_category_id`, `listed_published_at_utc`, `listed_channel_id`, `listed_subscriber_count`, `control_published_at_utc`, `control_channel_id`, `control_subscriber_count`, `control_channel_data_date`, `publication_gap_days`, `subscriber_ratio`, `window_days`, `search_region`, `search_order`, `candidate_pool_size`.

One control video can be matched to several trending videos. Matching uses only category, publication date and channel size, so differences between the two groups are associations, not causes.
