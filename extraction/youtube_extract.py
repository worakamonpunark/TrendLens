"""
TrendLens - daily YouTube "most popular" extraction
===================================================
Run once a day, at about the same time each day:   python youtube_extract.py
(The notebook youtube_extract_walkthrough.ipynb runs the same steps one at a time,
 with explanations. It imports this file, so the code lives in one place only.)

STEPS  (each step is one function below; main() runs them in this order)
  STEP 1  Connect to the YouTube API
  STEP 2  Get the top videos for each country and drop sensitive ones
  STEP 3  Clean the videos and calculate the derived fields
  STEP 4  Save videos     -> data/youtube_videos.csv      (+ category names)
  STEP 5  Get + save info for channels we have not seen before
  STEP 6  Get + score comments: a first sample for a new video, then only the NEW comments each day
  STEP 7  Save comments   -> data/comments/youtube_comments_<date>.csv  (one file per day)
  Then    Key checks: does every foreign key find its parent row?

LINKS
  * youtube_videos.csv has video_url (https://www.youtube.com/watch?v=<video_id>) and channel_url
    (https://www.youtube.com/channel/<channel_id>). youtube_channels.csv has channel_url and custom_url
    (the channel's @handle, when it has one). The links are built from the IDs, so they cost no quota;
    rows saved by an older version get their links filled in on the next run (custom_url stays empty for them).

FILES AND KEYS  (use these to build the database tables)
  youtube_channels.csv    PRIMARY KEY  channel_id
  youtube_categories.csv  PRIMARY KEY  category_id
  youtube_videos.csv      PRIMARY KEY  (extraction_date, region, video_id)
                          FOREIGN KEY  channel_id  -> youtube_channels.channel_id
                          FOREIGN KEY  category_id -> youtube_categories.category_id
                          In the database this file splits into two tables:
                            videos    (PK video_id: title, channel, category, publish time, duration ...)
                            snapshots (PK extraction_date + region + video_id: rank, views, likes ...)
  youtube_comments*.csv   PRIMARY KEY  comment_id   (data/youtube_comments.csv = the old single file, if any;
                                        data/comments/ = one file per day. Same columns: load them all.)
                          FOREIGN KEY  video_id    -> youtube_videos.video_id
  Load order in the database: categories, channels, videos, snapshots, comments.

DERIVED FIELDS CALCULATED IN THIS SCRIPT
  From the row itself (always filled when the inputs exist):
    age_days, views_per_day, engagement_rate, like_ratio, duration_min, duration_bucket,
    local and New York publish day/hour (see TIMES), comment sentiment (see STEP 6)
    engagement_rate and like_ratio are fractions (0.05 = 5%).
    engagement_rate is empty when views, likes or comments are hidden/missing or views = 0.
  From the PREVIOUS DAY: daily_view_gain, rank_change, is_new_entrant
    Filled only when the videos file already holds the previous New York calendar day.
    If that day is missing (first run, or a skipped day) these stay EMPTY, never guessed.
    is_new_entrant is empty (not True) when there is no previous list to compare with.
    rank_change = previous rank - today's rank (positive = rising); empty for new entrants.
    Run at about the same time every day, so daily_view_gain covers about 24 hours.
  LEFT FOR AFTER ALL DATA IS MERGED (needs the full dataset):
    days_on_list_total / days_on_list_streak, countries_present, keyword counts per day,
    avg_sentiment per video, high_view_negative_flag, brand_mentions.

TIMES
  * extraction_date, extraction_ts_et, published_at_et, et_publish_day/hour
    are all New York time (EST in winter, EDT in summer). The same clock for
    every country, so countries can be compared directly.
  * local_publish_day/hour use each country's own reference time zone
    (answers "what hour of the day do people in that country post?").
  * *_utc columns are kept for reference.

HOW MANY COMMENTS? (COMMENTS_PER_VIDEO, default 2000, per video per pull) - ALL LANGUAGES
  * We take the TOP-LEVEL comments in YouTube's "relevance" order (the same
    order a viewer sees first) - replies are not collected.
  * Every comment is KEPT, whatever its language (ENGLISH_ONLY = False). A video ends up with
    COMMENTS_PER_VIDEO comments, or fewer if it has fewer, or if MAX_COMMENT_PAGES pages
    (100 comments each) are read first.
  * Sentiment is scored with VADER, which reads English only, so only comments that may be English are scored:
      - no letters at all (emoji, numbers, punctuation) -> kept, NOT scored
        (VADER scores emoji unreliably); is_english stays empty
      - mostly non-Latin letters (Korean, Thai, Arabic, Cyrillic, Chinese, ...) -> kept, NOT scored,
        is_english = False
      - Latin letters, 20+ characters -> langdetect decides: English is scored; Spanish, French, ...
        are kept with is_english = False and NOT scored
      - Latin letters, under 20 characters -> the language cannot be told reliably, so the
        comment is scored (KEEP_UNKNOWN_LANGUAGE = True); is_english stays empty
    So sentiment_compound is empty for comments that are not scored. To analyse sentiment, use the rows
    where sentiment_compound is not empty; use all rows for counts and for language comparisons.
    Set ENGLISH_ONLY = True to skip non-English comments instead and read the next ones to replace them.
  * comment_rank is the comment's position in YouTube's order BEFORE skipping. With ENGLISH_ONLY = False
    only comments without any text are skipped, so gaps are rare; with ENGLISH_ONLY = True the gaps in
    the numbers show where non-English comments were skipped.
  * Cost: each page of 100 comments = 1 quota unit. A video can use up to MAX_COMMENT_PAGES units a day,
    and a video with no new comments uses 0 (see DAILY NEW COMMENTS). MAX_DAILY_QUOTA stops the comment
    step before the 10,000-unit daily limit; videos left over are caught up on the next run.
  * Size: about 190 bytes per comment row (measured 2026-11), so 1 GB is roughly 5 million comments. Check
    data/comments/ after each day to see how fast it grows.
  * Limits to state in the report: "relevance" favours highly liked and early comments, so the
    sample leans toward popular opinion and is not random; and sentiment is scored only for comments
    that may be English (the others have no score), so it describes English-speaking commenters.
    Set COMMENT_ORDER = "time" for the newest comments instead.

DAILY NEW COMMENTS (DAILY_NEW_COMMENTS = True)
  * Day a video first appears: a sample of COMMENTS_PER_VIDEO comments in COMMENT_ORDER ("relevance").
  * Every later day it is still on the list: only the comments posted SINCE THE LAST PULL are collected,
    newest first (order "time"), up to COMMENTS_PER_VIDEO. Nothing is read twice, so there are no duplicates.
  * When the video's comment_count has not grown since the last pull, the API is not called at all.
  * The time of each pull is kept in data/youtube_comment_state.csv. Videos with comments disabled are not retried.
  * Running twice on the same day is safe: that day's comments file is rebuilt from the same starting point.
  * Set DAILY_NEW_COMMENTS = False for the old behaviour (one sample per video, when it first appears).

CHANNELS
  * Channel info (subscribers, total views, ...) is collected once, the first
    time a channel appears. A channel the API returns nothing for still gets
    a row with only its channel_id, so every video finds its channel.
  * subscriber_count is empty when the channel hides it (subscribers_hidden = True).
    YouTube rounds subscriber counts.

Install:  pip install google-api-python-client isodate pandas vaderSentiment langdetect python-dotenv
Key:      put YOUTUBE_KEY=... in inf.env (same folder) or set it as an environment variable.
"""
import json
import os
import re
import time
import unicodedata
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import isodate
import pandas as pd
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # project folder (this script lives in extraction/),
                                                                      # so a scheduler started from anywhere still finds inf.env and data/
try:
    from dotenv import load_dotenv
    load_dotenv(os.path.join(BASE_DIR, "inf.env"))
except ImportError:
    pass

try:
    from langdetect import DetectorFactory, detect
    DetectorFactory.seed = 0          # makes language detection repeatable
except ImportError:
    detect = None


# =====================================================================
# SETTINGS  (the only part you normally need to edit)
# =====================================================================
# Countries: keep the line for YOUR assignment, comment out the others.
#COUNTRIES = ["US", "CA", "IE", "IN"]        # Person A
# COUNTRIES = ["GB", "AU", "NZ", "SG"]      # Person B
# All 24 countries. The first eight are the original list, so they stay first: when a video is on several
# countries' lists it is pulled once, under the first country that lists it, and the order also decides
# which countries are caught up last if the quota runs out.
COUNTRIES = ["US", "CA", "GB", "AU", "IE", "NZ", "IN", "SG",                 # original eight
             "PH", "ZA", "NG", "KE", "MY", "PK", "HK", "AE",                 # added 2026-11-16: English-leaning
             "BR", "MX", "DE", "FR", "JP", "KR", "ID", "TR"]                 # added 2026-11-16: high volume, mostly not English
# Names must be exact two-letter codes in LOCAL_TZ below (a typo such as "G;B" stops the run at the start).

TOP_N = 200                      # videos kept per country, after the sensitive filter

COMMENTS_PER_VIDEO = 2000         # comments per video per pull (see "HOW MANY COMMENTS?")
DAILY_NEW_COMMENTS = True        # True = every day, pull the comments posted since the last pull (see "DAILY NEW COMMENTS")
                                 # False = one sample per video, when it first appears
COMMENT_ORDER = "relevance"      # order for the FIRST pull of a video: "relevance" (top comments) or "time" (newest first)
                                 # later daily pulls always use "time"
MIN_CHARS_FOR_LANGDETECT = 20    # Latin-script comments shorter than this: language cannot be told reliably
ENGLISH_ONLY = False             # True = skip non-English comments and pull the next ones instead
                                 # False = keep every comment (non-English ones saved with is_english = False, no score)
KEEP_UNKNOWN_LANGUAGE = True     # short Latin-script comments ("nice", "ok"): keep and score them
MAX_COMMENT_PAGES = 30           # most pages (100 comments each) read per video per pull
MAX_DAILY_QUOTA = 9500           # stop pulling comments when the run has used this many units (limit is 10,000)

# Sensitive-content filter: matching videos are NOT added to the dataset.
EXCLUDE_AGE_RESTRICTED = True    # YouTube's own age-restriction rating
EXCLUDE_MADE_FOR_KIDS = False    # True = also drop videos marked made-for-kids
BLOCKED_WORDS = ["nsfw", "porn", "xxx", "gore", "18+"]   # checked in title + tags; edit as a team

# Files
import sys

try:                                          # same data folder as the notebooks (config.py), including TRENDLENS_DATA_DIR
    sys.path.insert(0, BASE_DIR)
    import config as cfg
    OUT_DIR = str(cfg.DATA_DIR)
except ImportError:                           # config.py not found: fall back to <project folder>/data
    OUT_DIR = os.path.join(BASE_DIR, "data")
VIDEOS_FILE = os.path.join(OUT_DIR, "youtube_videos.csv")
COMMENTS_FILE = os.path.join(OUT_DIR, "youtube_comments.csv")            # the old single file (still read if it exists)
COMMENTS_DIR = os.path.join(OUT_DIR, "comments")                          # new: one file per day
COMMENT_STATE_FILE = os.path.join(OUT_DIR, "youtube_comment_state.csv")   # when each video was last pulled
CHANNELS_FILE = os.path.join(OUT_DIR, "youtube_channels.csv")
CATEGORIES_FILE = os.path.join(OUT_DIR, "youtube_categories.csv")
RAW_DIR = os.path.join(OUT_DIR, "raw")
SAVE_RAW = True                  # dated raw JSON of kept videos, so cleaning can be re-run

# Time zones
REPORT_TZ = "America/New_York"   # the common clock for all countries
LOCAL_TZ = {"US": "America/New_York", "CA": "America/Toronto",
            "GB": "Europe/London", "AU": "Australia/Sydney", "IE": "Europe/Dublin",
            "NZ": "Pacific/Auckland", "IN": "Asia/Kolkata", "SG": "Asia/Singapore",
            "PH": "Asia/Manila", "ZA": "Africa/Johannesburg", "NG": "Africa/Lagos", "KE": "Africa/Nairobi",
            "MY": "Asia/Kuala_Lumpur", "PK": "Asia/Karachi", "HK": "Asia/Hong_Kong", "AE": "Asia/Dubai",
            "BR": "America/Sao_Paulo", "MX": "America/Mexico_City", "DE": "Europe/Berlin", "FR": "Europe/Paris",
            "JP": "Asia/Tokyo", "KR": "Asia/Seoul", "ID": "Asia/Jakarta", "TR": "Europe/Istanbul"}   # one reference zone per country
# =====================================================================


# Columns that must be saved as whole numbers
WHOLE_NUMBER_COLUMNS = ["rank", "et_publish_hour", "local_publish_hour", "duration_sec",
                        "view_count", "like_count", "comment_count", "daily_view_gain", "rank_change",
                        "reply_count", "comment_rank",
                        "subscriber_count", "channel_view_count", "channel_video_count", "last_comment_count"]

# Shared state (filled in by the steps)
youtube = None                   # set in STEP 1
quota_used = 0                   # every API call below costs 1 unit
use_paid_placement = True        # switched off automatically if the API rejects that field
analyzer = SentimentIntensityAnalyzer()
BLOCKED_RE = (re.compile("|".join(r"(?<!\w)" + re.escape(w) + r"(?!\w)" for w in BLOCKED_WORDS), re.I)
              if BLOCKED_WORDS else None)


# =====================================================================
# SMALL HELPERS
# =====================================================================
def utc_now():
    return datetime.now(timezone.utc)


def make_run_info():
    """When this run started, in UTC and in New York time. extraction_date is the New York date."""
    ts_utc = utc_now()
    ts_et = ts_utc.astimezone(ZoneInfo(REPORT_TZ))
    return {"date_et": ts_et.date().isoformat(),
            "ts_et": ts_et.strftime("%Y-%m-%d %H:%M:%S"),
            "ts_utc": ts_utc.strftime("%Y-%m-%d %H:%M:%S"),
            "now_utc": ts_utc}


def call_api(request):
    """Run one API request and count its quota cost (1 unit each)."""
    global quota_used
    quota_used += 1
    return request.execute()


def error_reason(err):
    """Pull the short reason (e.g. 'commentsDisabled') out of an API error."""
    try:
        return json.loads(err.content)["error"]["errors"][0]["reason"]
    except Exception:
        return ""


def clean_text(value):
    """Collapse whitespace and newlines. Empty text becomes missing (None)."""
    if value is None:
        return None
    text = " ".join(str(value).split())
    return text or None


def to_int(value):
    """Convert to int. Hidden or missing counts stay None (never 0)."""
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def fmt(timestamp):
    """Timestamp -> 'YYYY-MM-DD HH:MM:SS' (empty if missing)."""
    return timestamp.strftime("%Y-%m-%d %H:%M:%S") if pd.notna(timestamp) else None


def video_times(published_utc, region):
    """All time columns for one video: UTC, New York (ET) and the country's local time."""
    if pd.isna(published_utc):
        return dict.fromkeys(["published_at_utc", "published_at_et", "et_publish_day",
                              "et_publish_hour", "local_publish_day", "local_publish_hour"])
    et = published_utc.tz_convert(REPORT_TZ)
    local = published_utc.tz_convert(LOCAL_TZ[region])
    return {
        "published_at_utc": fmt(published_utc),
        "published_at_et": fmt(et),
        "et_publish_day": et.day_name(),
        "et_publish_hour": et.hour,
        "local_publish_day": local.day_name(),
        "local_publish_hour": local.hour,
    }


def read_ids(path, column, exclude_date=None):
    """The set of values in one column of a saved file (empty set if the file does not exist yet).
    exclude_date: ignore rows collected on that extraction_date."""
    if not os.path.exists(path):
        return set()
    cols = [column] + (["extraction_date"] if exclude_date else [])
    data = pd.read_csv(path, dtype="string", usecols=cols, encoding="utf-8-sig")
    if exclude_date:
        data = data[data["extraction_date"] != exclude_date]
    return set(data[column].dropna())


def append_csv(new_rows, path, key_cols):
    """Add new_rows to the file. If rows with the same key already exist
    (e.g. you run twice in one day) they are replaced, so there are no duplicates."""
    for column in WHOLE_NUMBER_COLUMNS:                  # keep 1007, not 1007.0, when some values are missing
        if column in new_rows.columns:
            new_rows[column] = pd.to_numeric(new_rows[column]).astype("Int64")
    new_rows = new_rows.astype("string")
    if os.path.exists(path):
        old = pd.read_csv(path, dtype="string", keep_default_na=False, na_values=[""],
                          encoding="utf-8-sig")
        new_keys = set(map(tuple, new_rows[key_cols].to_numpy()))
        keep_old = [tuple(key) not in new_keys for key in old[key_cols].to_numpy()]
        new_rows = pd.concat([old[keep_old], new_rows], ignore_index=True)
    new_rows.to_csv(path, index=False, encoding="utf-8-sig")
    return len(new_rows)


def video_url(video_id):
    """Link to the video page."""
    return f"https://www.youtube.com/watch?v={video_id}" if video_id else None


def channel_url(channel_id):
    """Link to the channel page."""
    return f"https://www.youtube.com/channel/{channel_id}" if channel_id else None


def fill_missing_urls():
    """Rows saved before the link columns existed: build the links from the IDs (no API call)."""
    jobs = [(VIDEOS_FILE, "video_url", "video_id", video_url),
            (VIDEOS_FILE, "channel_url", "channel_id", channel_url),
            (CHANNELS_FILE, "channel_url", "channel_id", channel_url)]
    for path in {job[0] for job in jobs}:
        if not os.path.exists(path):
            continue
        table = pd.read_csv(path, dtype="string", keep_default_na=False, na_values=[""], encoding="utf-8-sig")
        changed = False
        for file_path, column, id_column, make_link in jobs:
            if file_path != path:
                continue
            if column not in table.columns:
                table.insert(list(table.columns).index(id_column) + (1 if column == "video_url" else 2
                             if id_column == "channel_id" and "channel_title" in table.columns else 1),
                             column, pd.NA)
            empty = table[column].isna() & table[id_column].notna()
            if empty.any():
                table.loc[empty, column] = table.loc[empty, id_column].map(make_link)
                changed = True
        if changed:
            table.to_csv(path, index=False, encoding="utf-8-sig")


def write_new_csv(new_rows, path):
    """Write a table to a new file (replacing it if it exists)."""
    for column in WHOLE_NUMBER_COLUMNS:
        if column in new_rows.columns:
            new_rows[column] = pd.to_numeric(new_rows[column]).astype("Int64")
    new_rows.astype("string").to_csv(path, index=False, encoding="utf-8-sig")
    return len(new_rows)


def comment_files():
    """Every saved comments file: the old single file (if it exists) plus one file per day."""
    files = [COMMENTS_FILE] if os.path.exists(COMMENTS_FILE) else []
    if os.path.isdir(COMMENTS_DIR):
        files += sorted(os.path.join(COMMENTS_DIR, name) for name in os.listdir(COMMENTS_DIR)
                        if name.startswith("youtube_comments_") and name.endswith(".csv"))
    return files


def read_comment_column(column):
    """One column from every comments file, joined (used by the key checks)."""
    parts = [pd.read_csv(path, dtype="string", usecols=[column], encoding="utf-8-sig")[column]
             for path in comment_files()]
    return pd.concat(parts, ignore_index=True) if parts else pd.Series([], dtype="string")


def check_countries():
    """Stop at the start (before any API call) if a country code is not one we have a time zone for."""
    bad = [c for c in COUNTRIES if c not in LOCAL_TZ]
    if bad:
        raise SystemExit(f"Unknown country code(s) {bad}. Use two-letter codes from: {sorted(LOCAL_TZ)}")


# =====================================================================
# STEP 1 - CONNECT
# =====================================================================
def step1_connect():
    global youtube
    api_key = os.getenv("YOUTUBE_KEY")
    if not api_key:
        raise SystemExit("YOUTUBE_KEY not found. Put it in inf.env (YOUTUBE_KEY=...) "
                         "or set it as an environment variable.")
    youtube = build("youtube", "v3", developerKey=api_key)


# =====================================================================
# STEP 2 - GET TOP VIDEOS (and drop sensitive ones)
# =====================================================================
def get_category_names(region):
    """category_id -> category name for one country."""
    try:
        resp = call_api(youtube.videoCategories().list(part="snippet", regionCode=region))
        return {item["id"]: item["snippet"]["title"] for item in resp["items"]}
    except HttpError as err:
        print(f"  [{region}] could not load category names ({error_reason(err)}); using 'Unknown'")
        return {}


def sensitive_reason(item):
    """Why this video must be excluded, or None if it can stay."""
    rating = item.get("contentDetails", {}).get("contentRating", {}).get("ytRating")
    if EXCLUDE_AGE_RESTRICTED and rating == "ytAgeRestricted":
        return "age_restricted"
    if EXCLUDE_MADE_FOR_KIDS and item.get("status", {}).get("madeForKids"):
        return "made_for_kids"
    if BLOCKED_RE:
        snippet = item.get("snippet", {})
        text = (snippet.get("title") or "") + " " + " ".join(snippet.get("tags", []))
        if BLOCKED_RE.search(text):
            return "blocked_word"
    return None


def fetch_top_videos(region):
    """Read YouTube's most-popular list page by page until TOP_N videos survive the filter.
    Returns (kept_videos, count_of_excluded_by_reason)."""
    global use_paid_placement
    kept, excluded = [], {}
    position, page_token = 0, None

    while len(kept) < TOP_N:
        parts = "snippet,contentDetails,statistics,status"
        if use_paid_placement:
            parts += ",paidProductPlacementDetails"
        request = dict(chart="mostPopular", regionCode=region, maxResults=50, pageToken=page_token)
        try:
            page = call_api(youtube.videos().list(part=parts, **request))
        except HttpError as err:
            if use_paid_placement and err.resp.status == 400:
                print("  paidProductPlacementDetails not accepted; continuing without it")
                use_paid_placement = False
                page = call_api(youtube.videos().list(
                    part="snippet,contentDetails,statistics,status", **request))
            else:
                raise

        for item in page.get("items", []):
            position += 1
            reason = sensitive_reason(item)
            if reason:                                   # sensitive: never enters the dataset
                excluded[reason] = excluded.get(reason, 0) + 1
                continue
            item["list_position"] = position             # original place in YouTube's list
            kept.append(item)
            if len(kept) >= TOP_N:
                break

        page_token = page.get("nextPageToken")
        if not page_token:                               # list ended
            break
    return kept, excluded


# =====================================================================
# STEP 3 - CLEAN VIDEOS + DERIVED FIELDS
# =====================================================================
def duration_bucket(seconds):
    """Under 1 min, 1-5 min, 5-20 min, 20+ min. Empty for live streams (they report 0)."""
    if seconds is None or seconds <= 0:
        return None
    if seconds < 60:
        return "Under 1 min"
    if seconds < 300:
        return "1-5 min"
    if seconds < 1200:
        return "5-20 min"
    return "20+ min"


def row_derived_fields(published, duration_sec, views, likes, comments, run):
    """Derived fields that need only this one row."""
    age_days = None
    if pd.notna(published):
        age_days = max((pd.Timestamp(run["now_utc"]) - published).total_seconds() / 86400, 0)

    views_per_day = None
    if views is not None and age_days is not None:
        views_per_day = round(views / max(age_days, 1 / 24), 2)    # age is at least 1 hour

    like_ratio = engagement_rate = None
    if views:                                            # empty when views are missing or 0
        if likes is not None:
            like_ratio = round(likes / views, 6)
            if comments is not None:
                engagement_rate = round((likes + comments) / views, 6)

    return {
        "age_days": None if age_days is None else round(age_days, 4),
        "views_per_day": views_per_day,
        "engagement_rate": engagement_rate,
        "like_ratio": like_ratio,
        "duration_min": None if duration_sec is None else round(duration_sec / 60, 4),
        "duration_bucket": duration_bucket(duration_sec),
    }


def clean_video(item, region, categories, run):
    """One raw API item -> one clean row (basic cleaning + derived fields)."""
    snippet = item["snippet"]
    stats = item.get("statistics", {})
    details = item.get("contentDetails", {})
    status = item.get("status", {})

    # duration: ISO text like 'PT8M30S' -> seconds
    try:
        duration_sec = int(isodate.parse_duration(details["duration"]).total_seconds())
    except Exception:
        duration_sec = None

    published = pd.to_datetime(snippet.get("publishedAt"), utc=True, errors="coerce")
    category_id = snippet.get("categoryId")
    views = to_int(stats.get("viewCount"))
    likes = to_int(stats.get("likeCount"))
    comments = to_int(stats.get("commentCount"))

    row = {
        # when we collected it (New York time)
        "extraction_date": run["date_et"],
        "extraction_ts_et": run["ts_et"],
        "extraction_ts_utc": run["ts_utc"],
        # where it sits in the list
        "region": region,
        "rank": item["list_position"],
        # what it is
        "video_id": item["id"],
        "title": clean_text(snippet.get("title")),
        "description": clean_text(snippet.get("description")),
        "tags": "|".join(snippet.get("tags", [])) or None,
        "video_url": video_url(item["id"]),
        "channel_id": snippet.get("channelId"),
        "channel_title": clean_text(snippet.get("channelTitle")),
        "channel_url": channel_url(snippet.get("channelId")),
        "category_id": category_id,
        "category_name": categories.get(category_id, "Unknown"),
    }
    row.update(video_times(published, region))          # published_at_* and *_publish_day/hour
    row.update({
        "language": snippet.get("defaultLanguage") or snippet.get("defaultAudioLanguage"),
        "duration_sec": duration_sec,
        "definition": details.get("definition"),
        "has_caption": (details["caption"] == "true") if "caption" in details else None,
        "live_broadcast": snippet.get("liveBroadcastContent"),
        "made_for_kids": status.get("madeForKids"),
        "paid_placement": item.get("paidProductPlacementDetails", {}).get("hasPaidProductPlacement"),
        # engagement (changes every day; None when hidden)
        "view_count": views,
        "like_count": likes,
        "comment_count": comments,
    })
    row.update(row_derived_fields(published, duration_sec, views, likes, comments, run))
    # filled by add_previous_day_fields() only when yesterday's data exists
    row.update({"daily_view_gain": None, "rank_change": None, "is_new_entrant": None})
    return row


def load_previous_day(run):
    """Look in the videos file for the previous New York calendar day.
    Returns (previous_date, {region: {video_id: rank}}, {video_id: views}).
    The dictionaries are empty when that day is not in the file."""
    previous_date = (date.fromisoformat(run["date_et"]) - timedelta(days=1)).isoformat()
    ranks, views = {}, {}
    if os.path.exists(VIDEOS_FILE):
        old = pd.read_csv(VIDEOS_FILE, dtype="string", encoding="utf-8-sig",
                          usecols=["extraction_date", "region", "video_id", "rank", "view_count"])
        old = old[old["extraction_date"] == previous_date]
        for row in old.itertuples(index=False):
            ranks.setdefault(row.region, {})[row.video_id] = int(row.rank)
            if pd.notna(row.view_count):
                views[row.video_id] = int(row.view_count)
    return previous_date, ranks, views


def add_previous_day_fields(rows, region, previous):
    """daily_view_gain, rank_change, is_new_entrant. Returns False if this country has no
    data from the previous day (then the rank fields stay empty instead of being guessed)."""
    _, ranks_by_region, views_by_video = previous
    previous_ranks = ranks_by_region.get(region)

    for row in rows:
        views_before = views_by_video.get(row["video_id"])
        if views_before is not None and row["view_count"] is not None:
            row["daily_view_gain"] = row["view_count"] - views_before

        if previous_ranks is not None:
            rank_before = previous_ranks.get(row["video_id"])
            row["is_new_entrant"] = rank_before is None
            if rank_before is not None:
                row["rank_change"] = rank_before - row["rank"]      # positive = rising
    return previous_ranks is not None


def collect_region(region, run, previous):
    """STEP 2 + 3 for one country: get the list, drop sensitive videos, clean, calculate.
    Returns (clean_rows, category_names)."""
    categories = get_category_names(region)
    kept, excluded = fetch_top_videos(region)
    if SAVE_RAW:
        os.makedirs(RAW_DIR, exist_ok=True)
        raw_path = os.path.join(RAW_DIR, f"{run['date_et']}_{region}_videos.json")
        with open(raw_path, "w", encoding="utf-8") as f:
            json.dump(kept, f, ensure_ascii=False)
    rows = [clean_video(item, region, categories, run) for item in kept]
    has_previous = add_previous_day_fields(rows, region, previous)

    note = f" (excluded: {excluded})" if excluded else ""
    warning = "" if len(kept) >= TOP_N else f"  <-- only {len(kept)} of {TOP_N}, check this country"
    print(f"  [{region}] kept {len(kept)}{note}{warning}")
    if not has_previous:
        print(f"  [{region}] no data from {previous[0]} in the file: "
              f"rank_change and is_new_entrant left empty")
    return rows, categories


# =====================================================================
# STEP 4 - SAVE VIDEOS (+ category lookup)
# =====================================================================
def save_categories(all_categories, videos):
    """Category lookup table. A category_id used by a video but unknown to the API
    gets the name 'Unknown', so every video still finds its category."""
    names = dict(all_categories)
    already_saved = read_ids(CATEGORIES_FILE, "category_id")
    for category_id in videos["category_id"].dropna().unique():
        if category_id not in names and category_id not in already_saved:
            names[category_id] = "Unknown"
    if names:
        table = pd.DataFrame({"category_id": list(names), "category_name": list(names.values())})
        append_csv(table, CATEGORIES_FILE, key_cols=["category_id"])


def step4_save_videos(video_rows, all_categories):
    """Add today's videos to the videos file. Returns today's videos as a table."""
    os.makedirs(OUT_DIR, exist_ok=True)
    videos = pd.DataFrame(video_rows).drop_duplicates(["extraction_date", "region", "video_id"])
    total = append_csv(videos, VIDEOS_FILE, key_cols=["extraction_date", "region"])
    save_categories(all_categories, videos)
    print(f"  {VIDEOS_FILE}: {total} rows in total ({len(videos)} added today)")
    return videos


# =====================================================================
# STEP 5 - CHANNELS
# =====================================================================
def clean_channel(channel_id, item, run):
    """One channels.list item -> one row. item is None if the API returned nothing."""
    row = {"channel_id": channel_id, "channel_url": channel_url(channel_id), "extraction_date": run["date_et"]}
    if item is None:                                     # stub row: keeps the foreign key valid
        row.update(dict.fromkeys(["channel_title", "custom_url", "channel_created_at_utc", "country",
                                  "subscribers_hidden", "subscriber_count",
                                  "channel_view_count", "channel_video_count"]))
        return row
    snippet = item.get("snippet", {})
    stats = item.get("statistics", {})
    hidden = bool(stats.get("hiddenSubscriberCount", False))
    created = pd.to_datetime(snippet.get("publishedAt"), utc=True, errors="coerce")
    row.update({
        "channel_title": clean_text(snippet.get("title")),
        "custom_url": snippet.get("customUrl"),                  # the @handle, when the channel has one
        "channel_created_at_utc": fmt(created),
        "country": snippet.get("country"),                       # often missing
        "subscribers_hidden": hidden,
        "subscriber_count": None if hidden else to_int(stats.get("subscriberCount")),
        "channel_view_count": to_int(stats.get("viewCount")),
        "channel_video_count": to_int(stats.get("videoCount")),
    })
    return row


def fetch_channels(channel_ids, run):
    """channels.list takes up to 50 IDs per call."""
    rows = []
    ids = sorted(channel_ids)
    for start in range(0, len(ids), 50):
        batch = ids[start:start + 50]
        try:
            resp = call_api(youtube.channels().list(
                part="snippet,statistics", id=",".join(batch), maxResults=50))
        except HttpError as err:                         # no rows written: retried on the next run
            print(f"  channel batch skipped ({error_reason(err) or err.resp.status})")
            continue
        found = {item["id"]: item for item in resp.get("items", [])}
        rows += [clean_channel(channel_id, found.get(channel_id), run) for channel_id in batch]
    return rows


def step5_channels(videos, run):
    """Get and save info for channels that are not in the channels file yet."""
    new_channel_ids = set(videos["channel_id"].dropna()) - read_ids(CHANNELS_FILE, "channel_id")
    channel_rows = fetch_channels(new_channel_ids, run)
    if channel_rows:
        total = append_csv(pd.DataFrame(channel_rows), CHANNELS_FILE, key_cols=["channel_id"])
        print(f"  {CHANNELS_FILE}: {total} rows in total ({len(channel_rows)} new channels)")
    else:
        print("  no new channels today")
    return channel_rows


# =====================================================================
# STEP 6 - COMMENTS + SENTIMENT
# =====================================================================
def check_language(text):
    """Return (language, is_english, has_letters).
      no letters at all (emoji, numbers)         -> (None, None, False)
      mostly non-Latin letters (Korean, Thai...) -> (code or 'other', False, True)  at any length
      Latin letters, long enough                 -> langdetect decides
      Latin letters, very short                  -> (None, None, True)  unknown"""
    letters = [ch for ch in text if ch.isalpha()]
    if not letters:
        return None, None, False

    latin = sum(unicodedata.name(ch, "").startswith("LATIN") for ch in letters)
    if latin < len(letters) / 2:                         # mostly non-Latin script: clearly not English
        language = None
        if detect is not None:
            try:
                language = detect(text)                  # e.g. 'ko', 'th', 'ar', 'ru'
            except Exception:
                language = None
        if language in (None, "en"):
            language = "other"
        return language, False, True

    if detect is not None and len(text) >= MIN_CHARS_FOR_LANGDETECT:
        try:
            language = detect(text)                      # e.g. 'en', 'es', 'fr'
            return language, language == "en", True
        except Exception:
            return None, None, True
    return None, None, True                              # too short to tell


def score_sentiment(text):
    """VADER: returns (sentiment_compound, sentiment_label)."""
    compound = analyzer.polarity_scores(text)["compound"]
    if compound > 0.05:
        label = "positive"
    elif compound < -0.05:
        label = "negative"
    else:
        label = "neutral"
    return compound, label


def fetch_comments(video_id, region, run, order, since=None):
    """Collect up to COMMENTS_PER_VIDEO top-level comments for one video, skipping comments that are not
    English (when ENGLISH_ONLY) and reading further pages to replace them. since: when given (with order
    "time", newest first) reading stops at the first comment posted at or before that moment.
    Author names and IDs are never read. Returns (rows, status, counts)."""
    counts = {"scanned": 0, "kept": 0, "no_letters": 0, "not_english": 0, "unknown_language": 0}
    rows, page_token, pages, reached_old = [], None, 0, False

    while len(rows) < COMMENTS_PER_VIDEO and pages < MAX_COMMENT_PAGES and not reached_old:
        pages += 1
        try:
            page = call_api(youtube.commentThreads().list(
                part="snippet", videoId=video_id, order=order, textFormat="plainText",
                maxResults=100, pageToken=page_token))
        except HttpError as err:
            reason = error_reason(err)
            counts["kept"] = len(rows)
            if reason == "commentsDisabled":
                return rows, "comments_disabled", counts
            print(f"  [{video_id}] comments skipped ({reason or err.resp.status})")
            return rows, "error", counts

        for thread in page.get("items", []):
            top = thread["snippet"]["topLevelComment"]
            info = top["snippet"]
            published = pd.to_datetime(info.get("publishedAt"), utc=True, errors="coerce")
            if since is not None and pd.notna(published) and published <= since:
                reached_old = True                       # everything from here on was already collected
                break
            counts["scanned"] += 1
            text = clean_text(info.get("textOriginal") or info.get("textDisplay"))
            if not text:
                counts["no_letters"] += 1
                continue

            language, is_english, has_letters = check_language(text)
            skip_reason = None
            if not has_letters:
                skip_reason = "no_letters"
            elif is_english is False:
                skip_reason = "not_english"
            elif is_english is None and not KEEP_UNKNOWN_LANGUAGE:
                skip_reason = "unknown_language"
            if skip_reason and ENGLISH_ONLY:
                counts[skip_reason] += 1                 # skipped: the next comment takes its place
                continue

            compound = label = None
            if has_letters and is_english is not False:  # non-English and letter-less text is never scored
                compound, label = score_sentiment(text)
            rows.append({
                "extraction_date": run["date_et"],
                "comment_id": top["id"],
                "video_id": video_id,
                "region": region,
                "comment_rank": counts["scanned"],       # position in the order used (before skipping)
                "text": text,
                "like_count": to_int(info.get("likeCount")),
                "reply_count": to_int(thread["snippet"].get("totalReplyCount")),
                "published_at_utc": fmt(published),
                "published_at_et": fmt(published.tz_convert(REPORT_TZ)) if pd.notna(published) else None,
                "comment_language": language,
                "is_english": is_english,
                "sentiment_compound": compound,
                "sentiment_label": label,
            })
            if len(rows) >= COMMENTS_PER_VIDEO:
                break

        page_token = page.get("nextPageToken")
        if not page_token:                               # no more comments on this video
            break
    counts["kept"] = len(rows)
    return rows, "ok", counts


def load_comment_state(run, seen_before):
    """When each video's comments were last pulled, before today.
    Returns {video_id: {"since": Timestamp, "count": comment_count at that pull or None, "status": text}}.
    Videos collected by the older once-only version have no state row: the time they first appeared is used."""
    state = {}
    if os.path.exists(COMMENT_STATE_FILE):
        old = pd.read_csv(COMMENT_STATE_FILE, dtype="string", encoding="utf-8-sig")
        old = old[old["extraction_date"] < run["date_et"]].sort_values("extraction_date")
        for row in old.drop_duplicates("video_id", keep="last").itertuples(index=False):
            state[row.video_id] = {"since": pd.Timestamp(row.last_pull_utc, tz="UTC"),
                                   "count": None if pd.isna(row.last_comment_count) else int(row.last_comment_count),
                                   "status": row.status}
    missing = set(seen_before) - set(state)
    if missing and os.path.exists(VIDEOS_FILE):
        first = pd.read_csv(VIDEOS_FILE, dtype="string", encoding="utf-8-sig",
                            usecols=["video_id", "extraction_date", "extraction_ts_utc"])
        first = first[(first["extraction_date"] < run["date_et"]) & first["video_id"].isin(missing)]
        for video_id, stamp in first.groupby("video_id")["extraction_ts_utc"].min().items():
            state[video_id] = {"since": pd.Timestamp(stamp, tz="UTC"), "count": None, "status": "ok"}
    return state


def step6_comments(videos, seen_before, run):
    """Comments for the videos on today's list.
    A video with no earlier pull gets a first sample in COMMENT_ORDER. A video pulled before gets only the
    comments posted since that pull (newest first). Returns (comment_rows, state_rows)."""
    state = load_comment_state(run, seen_before) if DAILY_NEW_COMMENTS else {}
    todo = videos[["video_id", "region", "comment_count"]].drop_duplicates("video_id")
    if not DAILY_NEW_COMMENTS:
        todo = todo[~todo["video_id"].isin(seen_before)]

    comment_rows, state_rows = [], []
    first_pulls = daily_pulls = unchanged = no_comments = disabled = 0
    stopped_early = False
    totals = {"scanned": 0, "kept": 0, "no_letters": 0, "not_english": 0, "unknown_language": 0}

    for video_id, region, comment_count in todo.itertuples(index=False):
        known = state.get(video_id)
        count = None if pd.isna(comment_count) else int(comment_count)
        if known and known["status"] == "comments_disabled":
            continue                                             # not retried
        if count == 0:                                           # known zero comments: skip the API call
            no_comments += 1
            continue
        if known and known["count"] is not None and count is not None and count <= known["count"]:
            unchanged += 1                                       # nothing new since the last pull
            continue
        if quota_used >= MAX_DAILY_QUOTA:
            stopped_early = True                                 # the rest is caught up on the next run
            break

        order, since = (COMMENT_ORDER, None) if known is None else ("time", known["since"])
        pulled_at = utc_now()                                    # the next pull starts from this moment
        rows, status, counts = fetch_comments(video_id, region, run, order, since)
        comment_rows += rows
        first_pulls += known is None
        daily_pulls += known is not None
        disabled += status == "comments_disabled"
        for key in totals:
            totals[key] += counts[key]
        if status != "error":                                    # an error is retried on the next run
            state_rows.append({"extraction_date": run["date_et"], "video_id": video_id,
                               "last_pull_utc": pulled_at.strftime("%Y-%m-%d %H:%M:%S"),
                               "last_comment_count": count, "status": status})
        time.sleep(0.1)                                          # be gentle with the API

    print(f"  {first_pulls} first pulls | {daily_pulls} daily pulls (new comments only) | "
          f"{unchanged} unchanged, not called | {no_comments} with zero comments | {disabled} newly found disabled")
    print(f"  comments read: {totals['scanned']} | kept: {totals['kept']} | "
          f"skipped not English: {totals['not_english']} | skipped no letters: {totals['no_letters']}")
    if stopped_early:
        print(f"  <-- stopped at {quota_used} quota units (MAX_DAILY_QUOTA = {MAX_DAILY_QUOTA}); "
              f"the remaining videos are caught up on the next run")
    return comment_rows, state_rows


# =====================================================================
# STEP 7 - SAVE COMMENTS
# =====================================================================
def step7_save_comments(comment_rows, state_rows, run):
    """Save today's comments in their own file and remember when each video was pulled."""
    os.makedirs(COMMENTS_DIR, exist_ok=True)
    if state_rows:
        append_csv(pd.DataFrame(state_rows), COMMENT_STATE_FILE, key_cols=["extraction_date", "video_id"])
    if not comment_rows:
        print("  no new comments today")
        return None
    comments = pd.DataFrame(comment_rows).drop_duplicates("comment_id")
    if os.path.exists(COMMENTS_FILE):                    # the old single file: never save a comment twice
        comments = comments[~comments["comment_id"].isin(read_ids(COMMENTS_FILE, "comment_id"))]
        if comments.empty:
            print("  no new comments today")
            return None
    day_file = os.path.join(COMMENTS_DIR, f"youtube_comments_{run['date_et']}.csv")
    write_new_csv(comments, day_file)
    size_mb = sum(os.path.getsize(path) for path in comment_files()) / 1e6
    print(f"  {day_file}: {len(comments)} comments added today")
    print(f"  all comment files together: {size_mb:,.1f} MB")
    return comments


# =====================================================================
# KEY CHECKS
# =====================================================================
def check_keys():
    """Every foreign key must find its parent row, or the database load will fail."""
    checks = [
        ("videos.channel_id   -> channels.channel_id",     read_ids(VIDEOS_FILE, "channel_id"), read_ids(CHANNELS_FILE, "channel_id")),
        ("videos.category_id  -> categories.category_id",  read_ids(VIDEOS_FILE, "category_id"), read_ids(CATEGORIES_FILE, "category_id")),
        ("comments.video_id   -> videos.video_id",         set(read_comment_column("video_id").dropna()), read_ids(VIDEOS_FILE, "video_id")),
    ]
    for label, child_values, parent_values in checks:
        missing = child_values - parent_values
        result = "OK" if not missing else f"{len(missing)} value(s) have no parent row"
        print(f"  {label}: {result}")
    duplicates = int(read_comment_column("comment_id").duplicated().sum())
    print(f"  comments.comment_id  is unique: {'OK' if not duplicates else str(duplicates) + ' duplicate id(s)'}")


# =====================================================================
# MAIN - runs the steps in order
# =====================================================================
def main():
    check_countries()
    run = make_run_info()
    print(f"TrendLens extraction | date {run['date_et']} (New York) | "
          f"countries {COUNTRIES} | top {TOP_N}")

    print("\nSTEP 1  Connect to the YouTube API")
    step1_connect()
    seen_before = read_ids(VIDEOS_FILE, "video_id", exclude_date=run["date_et"])
    previous = load_previous_day(run)

    print("\nSTEP 2-3  Get top videos, drop sensitive ones, clean, calculate derived fields")
    video_rows, all_categories = [], {}
    for region in COUNTRIES:
        rows, categories = collect_region(region, run, previous)
        video_rows += rows
        all_categories.update(categories)

    print("\nSTEP 4  Save videos")
    videos = step4_save_videos(video_rows, all_categories)

    print("\nSTEP 5  Get info for new channels")
    step5_channels(videos, run)

    fill_missing_urls()                                  # links for rows saved by an older version

    print("\nSTEP 6  Get and score comments (first sample for new videos, new comments only after that)")
    comment_rows, state_rows = step6_comments(videos, seen_before, run)

    print("\nSTEP 7  Save comments")
    step7_save_comments(comment_rows, state_rows, run)

    print("\nKEY CHECKS  (every foreign key should find its parent)")
    check_keys()

    print(f"\nDone. API quota used this run: {quota_used} units (daily limit 10,000)")


if __name__ == "__main__":
    main()
