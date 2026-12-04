import argparse
import csv
import hashlib
import io
import json
import math
import os
import re
import sqlite3
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

PROJECT_DIR = Path(__file__).resolve().parent.parent
BASE_DIR = PROJECT_DIR / "control_collection"   # working folder: _state/ (progress database) and logs/
try:                                            # same data folders as the notebooks (config.py), including TRENDLENS_DATA_DIR
    sys.path.insert(0, str(PROJECT_DIR))
    import config as cfg
    DEFAULT_INPUT_DIR, DEFAULT_OUTPUT_DIR = Path(cfg.DATA_DIR), Path(cfg.CONTROL_DIR)
except ImportError:                             # config.py not found: <project folder>/data and data/control
    DEFAULT_INPUT_DIR, DEFAULT_OUTPUT_DIR = PROJECT_DIR / "data", PROJECT_DIR / "data" / "control"
COLLECTION_START_DATE = "2026-11-15"
CONTROLS_PER_VIDEO = 5
COMMENTS_PER_VIDEO = 2000
MAX_COMMENT_PAGES_PER_VIDEO_PER_RUN = 30
DAILY_NEW_COMMENTS = True
MAX_SEARCH_PAGES_PER_POOL = 3
PUBLICATION_GROUP_DAYS = 7
PUBLICATION_WINDOWS_DAYS = (3, 7)
SUBSCRIBER_RATIO_MIN = 0.5
SUBSCRIBER_RATIO_MAX = 2.0
SEARCH_ORDER = "relevance"
SEARCH_REGION = None
EXPECTED_REGIONS = {"US", "CA", "GB", "AU"}
DAILY_SEARCH_REQUEST_LIMIT = 100
DAILY_GENERAL_UNIT_LIMIT = 8000
SEARCH_GENERAL_UNIT_COST = 0
REPORT_TZ = ZoneInfo("America/New_York")
QUOTA_TZ = ZoneInfo("America/Los_Angeles")
VIDEO_ID = re.compile(r"[A-Za-z0-9_-]{11}\Z")
BLOCKED_RE = re.compile(r"(?<!\w)(?:nsfw|porn|xxx|gore|18\+)(?!\w)", re.I)
VIDEO_COLUMNS = "extraction_date extraction_ts_et extraction_ts_utc region video_id title description tags video_url channel_id channel_title channel_url category_id category_name published_at_utc published_at_et et_publish_day et_publish_hour local_publish_day local_publish_hour language duration_sec definition has_caption live_broadcast made_for_kids paid_placement view_count like_count comment_count age_days views_per_day engagement_rate like_ratio duration_min duration_bucket daily_view_gain".split()
CHANNEL_COLUMNS = "channel_id channel_url extraction_date channel_title custom_url channel_created_at_utc country subscribers_hidden subscriber_count channel_view_count channel_video_count".split()
COMMENT_COLUMNS = "extraction_date comment_id video_id region comment_rank text like_count reply_count published_at_utc published_at_et comment_language is_english sentiment_compound sentiment_label".split()
MATCH_COLUMNS = "listed_video_id control_video_id matched_date matched_at_utc source_data_date source_channel_data_date listed_category_id listed_published_at_utc listed_channel_id listed_subscriber_count control_published_at_utc control_channel_id control_subscriber_count control_channel_data_date publication_gap_days subscriber_ratio window_days search_region search_order candidate_pool_size".split()


def utc_now():
    return datetime.now(timezone.utc)


def stamp(value):
    return value.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def iso(value):
    return value.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_time(value):
    text = str(value or "").strip().replace("/", "-")
    if not text:
        return None
    try:
        parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        parsed = None
        for pattern in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d"):
            try:
                parsed = datetime.strptime(text, pattern)
                break
            except ValueError:
                continue
        if parsed is None:
            return None
    return parsed.replace(tzinfo=timezone.utc) if parsed.tzinfo is None else parsed.astimezone(timezone.utc)


def integer(value):
    if value is None or str(value).strip().lower() in {"", "null", "none", "nan"}:
        return None
    try:
        number = float(str(value).replace(",", ""))
        return int(number) if math.isfinite(number) and number.is_integer() else None
    except (TypeError, ValueError, OverflowError):
        return None


def clean_text(value):
    return " ".join(str(value or "").split()) or None


def read_csv(path):
    data = path.read_bytes()
    encoding = "utf-8-sig"
    try:
        text = data.decode(encoding)
    except UnicodeDecodeError:
        encoding = "cp1252"
        text = data.decode(encoding)
    reader = csv.DictReader(io.StringIO(text, newline=""))
    rows = list(reader)
    if any(None in row or any(v is None for v in row.values()) for row in rows):
        raise ValueError(f"Malformed CSV rows: {path.name}")
    return rows, reader.fieldnames or [], encoding


def load_inputs(folder):
    videos, vf, ve = read_csv(folder / "youtube_videos.csv")
    channels, cf, ce = read_csv(folder / "youtube_channels.csv")
    for fields, required, label in [
        (vf, {"video_id", "channel_id", "category_id", "published_at_utc", "extraction_date", "region"}, "videos"),
        (cf, {"channel_id", "subscriber_count", "extraction_date"}, "channels"),
    ]:
        if required - set(fields):
            raise ValueError(f"Missing {label} columns: {sorted(required - set(fields))}")
    if not videos or not channels:
        raise ValueError("Both input files must contain records.")
    repaired = 0
    latest_videos, latest_channels, first_dates, last_dates = {}, {}, {}, {}
    target_ids = set()
    for row in videos:
        vid = row["video_id"].strip()
        link_id = urllib.parse.parse_qs(urllib.parse.urlparse(row.get("video_url", "")).query).get("v", [""])[0]
        if not VIDEO_ID.fullmatch(vid):
            if not VIDEO_ID.fullmatch(link_id):
                raise ValueError("A video ID is invalid and cannot be recovered from video_url. Fix the input before collecting.")
            vid = link_id
            repaired += 1
        elif VIDEO_ID.fullmatch(link_id) and vid != link_id:
            raise ValueError(f"Conflicting video_id and video_url: {vid}")
        row["video_id"] = vid
        row["region"] = row["region"].strip().upper()
        captured = parse_time(row["extraction_date"])
        if captured is None:
            raise ValueError("An extraction_date cannot be parsed.")
        row["extraction_date"] = captured.date().isoformat()
        if row["region"] in EXPECTED_REGIONS and row["extraction_date"] >= COLLECTION_START_DATE:
            target_ids.add(vid)
        first_dates[vid] = min(first_dates.get(vid, row["extraction_date"]), row["extraction_date"])
        last_dates[vid] = max(last_dates.get(vid, row["extraction_date"]), row["extraction_date"])
        if vid not in latest_videos or row["extraction_date"] >= latest_videos[vid]["extraction_date"]:
            latest_videos[vid] = row
    for row in channels:
        cid = row["channel_id"].strip()
        captured = parse_time(row["extraction_date"])
        if not cid or captured is None:
            raise ValueError("A channel ID or channel extraction date is invalid.")
        row["extraction_date"] = captured.date().isoformat()
        if cid not in latest_channels or row["extraction_date"] >= latest_channels[cid]["extraction_date"]:
            latest_channels[cid] = row
    anchors = []
    categories = {}
    for vid, video in latest_videos.items():
        if vid not in target_ids:
            continue
        channel = latest_channels.get(video["channel_id"], {})
        published = parse_time(video["published_at_utc"])
        subs = integer(channel.get("subscriber_count"))
        category = str(video.get("category_id", "")).strip()
        if video.get("category_name"):
            categories[category] = video["category_name"]
        anchors.append({
            "video_id": vid, "channel_id": video["channel_id"], "category_id": category,
            "published_at_utc": stamp(published) if published else None,
            "subscriber_count": subs, "source_data_date": video["extraction_date"],
            "source_channel_data_date": channel.get("extraction_date"),
            "first_observed_date": first_dates[vid], "last_observed_date": last_dates[vid],
            "ready": bool(published and category.isdigit() and subs and subs > 0 and video["channel_id"]),
        })
    anchors.sort(key=lambda x: (x["first_observed_date"], x["video_id"]))
    report = {
        "video_rows": len(videos), "channel_rows": len(channels), "unique_listed_videos": len(latest_videos),
        "target_listed_videos": len(anchors), "target_regions": sorted(EXPECTED_REGIONS),
        "collection_start_date": COLLECTION_START_DATE,
        "recovered_video_ids": repaired, "input_encodings": [ve, ce],
        "latest_input_date": max(r["extraction_date"] for r in videos),
        "regions": sorted({r["region"] for r in videos}),
        "anchors_needing_review": sum(not a["ready"] for a in anchors),
        "latest_date_by_region": {region: max(r["extraction_date"] for r in videos if r["region"] == region) for region in sorted({r["region"] for r in videos})},
    }
    return anchors, set(latest_videos), categories, report


class Store:
    def __init__(self, path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(path)
        self.conn.execute("PRAGMA journal_mode=WAL")
        self.conn.execute("CREATE TABLE IF NOT EXISTS objects (kind TEXT, key TEXT, payload TEXT NOT NULL, PRIMARY KEY(kind,key))")
        self.conn.execute("CREATE TABLE IF NOT EXISTS quota (day TEXT, credential TEXT, bucket TEXT, used INTEGER NOT NULL, PRIMARY KEY(day,credential,bucket))")
        self.conn.commit()

    def get(self, kind, key, default=None):
        row = self.conn.execute("SELECT payload FROM objects WHERE kind=? AND key=?", (kind, key)).fetchone()
        return json.loads(row[0]) if row else default

    def put(self, kind, key, value):
        self.conn.execute("INSERT INTO objects VALUES (?,?,?) ON CONFLICT(kind,key) DO UPDATE SET payload=excluded.payload", (kind, key, json.dumps(value, ensure_ascii=False)))

    def rows(self, kind):
        cursor = self.conn.execute("SELECT key,payload FROM objects WHERE kind=? ORDER BY key", (kind,))
        for key, payload in cursor:
            yield key, json.loads(payload)

    def used(self, day, credential, bucket):
        row = self.conn.execute("SELECT used FROM quota WHERE day=? AND credential=? AND bucket=?", (day, credential, bucket)).fetchone()
        return row[0] if row else 0

    def reserve(self, day, credential, costs):
        with self.conn:
            for bucket, amount, limit in costs:
                if self.used(day, credential, bucket) + amount > limit:
                    raise BudgetStop(f"Local {bucket} budget reached for {day} (Pacific time).")
            for bucket, amount, limit in costs:
                if amount:
                    self.conn.execute("INSERT INTO quota VALUES (?,?,?,?) ON CONFLICT(day,credential,bucket) DO UPDATE SET used=used+excluded.used", (day, credential, bucket, amount))


class BudgetStop(Exception):
    pass


class ApiError(Exception):
    def __init__(self, status, reason):
        self.status, self.reason = status, reason
        super().__init__(f"YouTube API error {status}: {reason}")


class YouTube:
    def __init__(self, key, store):
        self.key, self.store = key, store
        self.credential = hashlib.sha256(key.encode()).hexdigest()[:16]
        self.search_blocked = False

    def get(self, endpoint, **params):
        if endpoint == "search" and self.search_blocked:
            raise BudgetStop("Search requests are paused for this run.")
        for attempt in range(3):
            day = utc_now().astimezone(QUOTA_TZ).date().isoformat()
            costs = [("general", 1, DAILY_GENERAL_UNIT_LIMIT)]
            if endpoint == "search":
                costs = [("search", 1, DAILY_SEARCH_REQUEST_LIMIT), ("general", SEARCH_GENERAL_UNIT_COST, DAILY_GENERAL_UNIT_LIMIT)]
            self.store.reserve(day, self.credential, costs)
            query = {k: v for k, v in params.items() if v is not None}
            query["key"] = self.key
            url = "https://www.googleapis.com/youtube/v3/" + endpoint + "?" + urllib.parse.urlencode(query)
            try:
                with urllib.request.urlopen(url, timeout=60) as response:
                    return json.load(response)
            except urllib.error.HTTPError as exc:
                try:
                    data = json.loads(exc.read())
                    reason = data.get("error", {}).get("errors", [{}])[0].get("reason", "httpError")
                except (ValueError, IndexError):
                    reason = "httpError"
                if reason in {"quotaExceeded", "dailyLimitExceeded"}:
                    if endpoint == "search":
                        self.search_blocked = True
                    raise BudgetStop(f"YouTube reported a quota limit for {endpoint}; progress is saved.") from None
                if exc.code in {429, 500, 502, 503, 504} and attempt < 2:
                    time.sleep(2 ** (attempt + 1))
                    continue
                raise ApiError(exc.code, reason) from None
            except (urllib.error.URLError, TimeoutError, OSError):
                if attempt < 2:
                    time.sleep(2 ** (attempt + 1))
                    continue
                raise RuntimeError("Network request failed. Check the connection and rerun; progress is saved.") from None


def chunks(values, size=50):
    values = list(dict.fromkeys(values))
    for start in range(0, len(values), size):
        yield values[start:start + size]


def fetch_details(api, store, endpoint, ids, now, force=False):
    result, pending = {}, []
    kind = "cache_" + endpoint
    for item_id in dict.fromkeys(ids):
        saved = store.get(kind, item_id)
        if saved and not force and now - parse_time(saved["fetched_at"]) < timedelta(days=1):
            if saved["item"]:
                result[item_id] = saved["item"]
        else:
            pending.append(item_id)
    for batch in chunks(pending):
        part = "snippet,statistics" if endpoint == "channels" else "snippet,contentDetails,statistics,status,paidProductPlacementDetails"
        try:
            data = api.get(endpoint, part=part, id=",".join(batch), maxResults=50)
        except ApiError as exc:
            if endpoint == "videos" and exc.status == 400 and exc.reason in {"invalidPart", "unknownPart"}:
                data = api.get(endpoint, part="snippet,contentDetails,statistics,status", id=",".join(batch), maxResults=50)
            else:
                raise
        found = {item["id"]: item for item in data.get("items", [])}
        with store.conn:
            for item_id in batch:
                item = found.get(item_id)
                store.put(kind, item_id, {"fetched_at": stamp(utc_now()), "item": item})
                if item:
                    result[item_id] = item
    return result


def allowed_video(item):
    snippet, details, status = item.get("snippet", {}), item.get("contentDetails", {}), item.get("status", {})
    text = (snippet.get("title") or "") + " " + " ".join(snippet.get("tags", []))
    return status.get("privacyStatus") == "public" and details.get("contentRating", {}).get("ytRating") != "ytAgeRestricted" and not BLOCKED_RE.search(text)


def eligible(anchor, video, channel, excluded, window):
    snippet = video.get("snippet", {})
    published = parse_time(snippet.get("publishedAt"))
    source_time = parse_time(anchor["published_at_utc"])
    stats = channel.get("statistics", {})
    subs = integer(stats.get("subscriberCount"))
    source_subs = anchor["subscriber_count"]
    if video.get("id") in excluded or snippet.get("channelId") == anchor["channel_id"]:
        return None
    if str(snippet.get("categoryId")) != anchor["category_id"] or not allowed_video(video):
        return None
    if not published or not source_time or not source_subs or not subs or stats.get("hiddenSubscriberCount"):
        return None
    gap = abs((published - source_time).total_seconds()) / 86400
    ratio = subs / source_subs
    if gap > window or not SUBSCRIBER_RATIO_MIN <= ratio <= SUBSCRIBER_RATIO_MAX:
        return None
    return gap, abs(math.log(ratio)), video["id"]


def pool_spec(anchor, now):
    published = parse_time(anchor["published_at_utc"])
    midnight = published.replace(hour=0, minute=0, second=0, microsecond=0)
    epoch = datetime(1970, 1, 1, tzinfo=timezone.utc)
    offset = (midnight - epoch).days // PUBLICATION_GROUP_DAYS * PUBLICATION_GROUP_DAYS
    group_start = epoch + timedelta(days=offset)
    start = group_start - timedelta(days=max(PUBLICATION_WINDOWS_DAYS))
    end = min(group_start + timedelta(days=PUBLICATION_GROUP_DAYS + max(PUBLICATION_WINDOWS_DAYS)), now)
    key = "|".join([anchor["category_id"], group_start.date().isoformat(), SEARCH_ORDER, str(SEARCH_REGION)])
    return key, {"start": iso(start), "end": iso(end), "category": anchor["category_id"], "token": None, "pages": 0, "done": False, "candidate_ids": []}


def candidate_options(api, store, anchor, excluded, now):
    ids = []
    for vid, saved in store.rows("cache_videos"):
        item = saved.get("item")
        if not item or vid in excluded:
            continue
        snippet = item.get("snippet", {})
        published = parse_time(snippet.get("publishedAt"))
        if str(snippet.get("categoryId")) == anchor["category_id"] and published and abs((published - parse_time(anchor["published_at_utc"])).total_seconds()) <= max(PUBLICATION_WINDOWS_DAYS) * 86400:
            ids.append(vid)
    videos = fetch_details(api, store, "videos", ids, now)
    channels = fetch_details(api, store, "channels", [v["snippet"]["channelId"] for v in videos.values()], now)
    options = []
    for item in videos.values():
        channel = channels.get(item["snippet"]["channelId"], {})
        score = eligible(anchor, item, channel, excluded, max(PUBLICATION_WINDOWS_DAYS))
        if score:
            options.append((score, item, channel))
    return sorted(options, key=lambda x: x[0]), len(ids)


def save_matches(store, task, options, pool_size, now):
    anchor = task["anchor"]
    existing = [m for _, m in store.rows("matches") if m["listed_video_id"] == anchor["video_id"]]
    used_channels = {m["control_channel_id"] for m in existing}
    used_ids = {m["control_video_id"] for m in existing}
    with store.conn:
        for score, video, channel in options:
            if len(used_ids) >= CONTROLS_PER_VIDEO:
                break
            cid, vid = video["snippet"]["channelId"], video["id"]
            if cid in used_channels or vid in used_ids:
                continue
            subs = integer(channel["statistics"]["subscriberCount"])
            cached_channel = store.get("cache_channels", cid)
            match = {
                "listed_video_id": anchor["video_id"], "control_video_id": vid,
                "matched_date": now.astimezone(REPORT_TZ).date().isoformat(), "matched_at_utc": stamp(now),
                "source_data_date": anchor["source_data_date"], "source_channel_data_date": anchor["source_channel_data_date"],
                "listed_category_id": anchor["category_id"], "listed_published_at_utc": anchor["published_at_utc"],
                "listed_channel_id": anchor["channel_id"], "listed_subscriber_count": anchor["subscriber_count"],
                "control_published_at_utc": stamp(parse_time(video["snippet"]["publishedAt"])),
                "control_channel_id": cid, "control_subscriber_count": subs,
                "control_channel_data_date": cached_channel["fetched_at"] if cached_channel else None,
                "publication_gap_days": round(score[0], 6), "subscriber_ratio": round(subs / anchor["subscriber_count"], 6),
                "window_days": 3 if score[0] <= 3 else 7, "search_region": SEARCH_REGION,
                "search_order": SEARCH_ORDER, "candidate_pool_size": pool_size,
            }
            store.put("matches", anchor["video_id"] + "|" + vid, match)
            if store.get("controls", vid) is None:
                store.put("controls", vid, {"selected_at": stamp(now), "channel_id": cid})
            used_ids.add(vid)
            used_channels.add(cid)
        task["matched_count"] = len(used_ids)
        if len(used_ids) >= CONTROLS_PER_VIDEO:
            task["status"] = "completed"
        store.put("matching_tasks", anchor["video_id"], task)


def run_matching(api, store, anchors, excluded, now, log):
    tasks = []
    for source in anchors:
        task = store.get("matching_tasks", source["video_id"])
        if task and task.get("status") == "completed" and task.get("matched_count", 0) >= CONTROLS_PER_VIDEO:
            continue
        if not source["ready"]:
            with store.conn:
                store.put("matching_tasks", source["video_id"], {"status": "needs_review", "reason": "Missing matching information."})
            continue
        if not task or not task.get("anchor"):
            task = {"anchor": source, "created_at": stamp(now)}
        task["status"] = "pending"
        tasks.append(task)
    def match_cached(task):
        options, size = candidate_options(api, store, task["anchor"], excluded, now)
        save_matches(store, task, options, size, now)
    for task in tasks:
        match_cached(task)
    groups = {}
    for task in tasks:
        if task["status"] != "completed":
            key, spec = pool_spec(task["anchor"], now)
            groups.setdefault(key, {"spec": spec, "tasks": []})["tasks"].append(task)
    search_stopped = False
    for key, group in groups.items():
        pool = store.get("candidate_pools", key, group["spec"])
        while True:
            pending = [t for t in group["tasks"] if t["status"] != "completed"]
            if not pending:
                break
            ids = [v for v in pool["candidate_ids"] if v not in excluded]
            fetch_details(api, store, "videos", ids, now)
            for task in pending:
                match_cached(task)
            if all(t["status"] == "completed" for t in pending) or pool["done"] or search_stopped:
                break
            try:
                data = api.get("search", part="snippet", type="video", videoCategoryId=pool["category"], publishedAfter=pool["start"], publishedBefore=pool["end"], order=SEARCH_ORDER, regionCode=SEARCH_REGION, maxResults=50, pageToken=pool["token"])
            except BudgetStop as exc:
                log(str(exc))
                search_stopped = True
                break
            except ApiError as exc:
                if exc.reason == "invalidPageToken":
                    pool.update(token=None, pages=0)
                    with store.conn:
                        store.put("candidate_pools", key, pool)
                    log("Search page token expired; saved candidates retained. Retry on the next run.")
                    break
                raise
            pool["candidate_ids"] = sorted(set(pool["candidate_ids"]) | {x["id"]["videoId"] for x in data.get("items", []) if x.get("id", {}).get("videoId")})
            pool["pages"] += 1
            pool["token"] = data.get("nextPageToken")
            pool["done"] = not pool["token"] or pool["pages"] >= MAX_SEARCH_PAGES_PER_POOL
            with store.conn:
                store.put("candidate_pools", key, pool)
        for task in group["tasks"]:
            if task["status"] != "completed":
                task["status"] = "insufficient_candidates" if pool["done"] else "pending"
            with store.conn:
                store.put("matching_tasks", task["anchor"]["video_id"], task)
    for task in tasks:
        log(f"Matched {task['anchor']['video_id']}: {task.get('matched_count', 0)}/{CONTROLS_PER_VIDEO}; status={task['status']}.")
    counts = {}
    for _, task in store.rows("matching_tasks"):
        status = task.get("status", "unknown")
        counts[status] = counts.get(status, 0) + 1
    log("Matching progress: " + json.dumps(counts, sort_keys=True))


def active_control_ids(store):
    return {match["control_video_id"] for _, match in store.rows("matches")}


def apply_matching_scope(store, anchors, state_dir, log):
    target_ids = {a["video_id"] for a in anchors}
    matches = list(store.rows("matches"))
    kept, counts, archived = set(), {}, []
    for key, match in sorted(matches, key=lambda pair: (pair[1]["listed_video_id"], pair[1].get("publication_gap_days", 999), pair[0])):
        vid = match["listed_video_id"]
        if vid in target_ids and counts.get(vid, 0) < CONTROLS_PER_VIDEO:
            kept.add(key)
            counts[vid] = counts.get(vid, 0) + 1
        else:
            archived.append((key, match))
    if archived:
        backup_path = state_dir / ("before_scope_update_" + utc_now().strftime("%Y%m%d_%H%M%S_%f") + ".sqlite3")
        backup = sqlite3.connect(backup_path)
        store.conn.backup(backup)
        backup.close()
        with store.conn:
            for key, match in archived:
                store.put("archived_matches", key, match)
                store.conn.execute("DELETE FROM objects WHERE kind='matches' AND key=?", (key,))
        log(f"Archived {len(archived)} previous matches outside the four-country/five-control scope. Backup: {backup_path.name}. Historical video, channel, and comment rows retained.")
    with store.conn:
        for vid, task in list(store.rows("matching_tasks")):
            if vid not in target_ids:
                task["status"] = "out_of_scope"
            elif counts.get(vid, 0) >= CONTROLS_PER_VIDEO:
                task.update(status="completed", matched_count=counts[vid])
            else:
                task.update(status="pending", matched_count=counts.get(vid, 0))
            store.put("matching_tasks", vid, task)


def duration_seconds(text):
    match = re.fullmatch(r"P(?:(\d+)D)?(?:T(?:(\d+)H)?(?:(\d+)M)?(?:(\d+(?:\.\d+)?)S)?)?", str(text or ""))
    if not match:
        return None
    days, hours, minutes, seconds = (float(x or 0) for x in match.groups())
    return int(days * 86400 + hours * 3600 + minutes * 60 + seconds)


def clean_channel(item, now):
    snippet, stats = item.get("snippet", {}), item.get("statistics", {})
    cid = item["id"]
    published = parse_time(snippet.get("publishedAt"))
    hidden = stats.get("hiddenSubscriberCount")
    return {"channel_id": cid, "channel_url": f"https://www.youtube.com/channel/{cid}", "extraction_date": now.astimezone(REPORT_TZ).date().isoformat(), "channel_title": clean_text(snippet.get("title")), "custom_url": snippet.get("customUrl"), "channel_created_at_utc": stamp(published) if published else None, "country": snippet.get("country"), "subscribers_hidden": hidden, "subscriber_count": None if hidden else integer(stats.get("subscriberCount")), "channel_view_count": integer(stats.get("viewCount")), "channel_video_count": integer(stats.get("videoCount"))}


def clean_video(item, now, categories, previous=None):
    snippet, stats = item.get("snippet", {}), item.get("statistics", {})
    details, status = item.get("contentDetails", {}), item.get("status", {})
    published = parse_time(snippet.get("publishedAt"))
    et = published.astimezone(REPORT_TZ) if published else None
    seconds = duration_seconds(details.get("duration"))
    views, likes, comments = (integer(stats.get(k)) for k in ["viewCount", "likeCount", "commentCount"])
    age = max((now - published).total_seconds() / 86400, 0) if published else None
    bucket = None if seconds is None or seconds <= 0 else "Under 1 min" if seconds < 60 else "1-5 min" if seconds < 300 else "5-20 min" if seconds < 1200 else "20+ min"
    row = dict.fromkeys(VIDEO_COLUMNS)
    row.update(extraction_date=now.astimezone(REPORT_TZ).date().isoformat(), extraction_ts_et=now.astimezone(REPORT_TZ).strftime("%Y-%m-%d %H:%M:%S"), extraction_ts_utc=stamp(now), video_id=item["id"], title=clean_text(snippet.get("title")), description=clean_text(snippet.get("description")), tags="|".join(snippet.get("tags", [])) or None, video_url=f"https://www.youtube.com/watch?v={item['id']}", channel_id=snippet.get("channelId"), channel_title=clean_text(snippet.get("channelTitle")), channel_url=f"https://www.youtube.com/channel/{snippet.get('channelId')}", category_id=snippet.get("categoryId"), category_name=categories.get(str(snippet.get("categoryId")), "Unknown"), published_at_utc=stamp(published) if published else None, published_at_et=et.strftime("%Y-%m-%d %H:%M:%S") if et else None, et_publish_day=et.strftime("%A") if et else None, et_publish_hour=et.hour if et else None, language=snippet.get("defaultLanguage") or snippet.get("defaultAudioLanguage"), duration_sec=seconds, definition=details.get("definition"), has_caption=details["caption"] == "true" if "caption" in details else None, live_broadcast=snippet.get("liveBroadcastContent"), made_for_kids=status.get("madeForKids"), paid_placement=item.get("paidProductPlacementDetails", {}).get("hasPaidProductPlacement"), view_count=views, like_count=likes, comment_count=comments, age_days=round(age, 4) if age is not None else None, views_per_day=round(views / max(age, 1 / 24), 2) if views is not None and age is not None else None, engagement_rate=round((likes + comments) / views, 6) if views and likes is not None and comments is not None else None, like_ratio=round(likes / views, 6) if views and likes is not None else None, duration_min=round(seconds / 60, 4) if seconds is not None else None, duration_bucket=bucket)
    if previous and views is not None and previous.get("view_count") is not None:
        row["daily_view_gain"] = views - previous["view_count"]
    return row


def refresh_controls(api, store, now, categories, log):
    today = now.astimezone(REPORT_TZ).date().isoformat()
    yesterday = (now.astimezone(REPORT_TZ).date() - timedelta(days=1)).isoformat()
    ids = sorted(vid for vid in active_control_ids(store) if store.get("videos", today + "|" + vid) is None)
    for batch in chunks(ids):
        videos = fetch_details(api, store, "videos", batch, now, force=True)
        cids = [v.get("snippet", {}).get("channelId") for v in videos.values() if v.get("snippet", {}).get("channelId")]
        missing = [cid for cid in cids if store.get("channels", cid) is None]
        channels = fetch_details(api, store, "channels", missing, now)
        with store.conn:
            for cid, item in channels.items():
                saved_at = parse_time(store.get("cache_channels", cid)["fetched_at"])
                store.put("channels", cid, clean_channel(item, saved_at))
            for vid, video in videos.items():
                cid = video.get("snippet", {}).get("channelId")
                if store.get("channels", cid) is None:
                    log(f"Channel details unavailable for {vid}; snapshot deferred.")
                    continue
                previous = store.get("videos", yesterday + "|" + vid)
                store.put("videos", today + "|" + vid, clean_video(video, now, categories, previous))
        absent = len(batch) - len(videos)
        if absent:
            log(f"Video details unavailable for {absent} selected controls; will retry on a later run.")


def detect_language(text, detect):
    letters = [ch for ch in text if ch.isalpha()]
    if not letters:
        return None, None, False
    latin = sum(unicodedata.name(ch, "").startswith("LATIN") for ch in letters)
    if latin < len(letters) / 2:
        try:
            language = detect(text)
        except Exception:
            language = None
        return language if language not in {None, "en"} else "other", False, True
    if len(text) >= 20:
        try:
            language = detect(text)
            return language, language == "en", True
        except Exception:
            return None, None, True
    return None, None, True


def comment_row(thread, now, rank, detect, analyzer):
    top = thread.get("snippet", {}).get("topLevelComment", {})
    info = top.get("snippet", {})
    text = clean_text(info.get("textOriginal") or info.get("textDisplay"))
    if not top.get("id") or not text:
        return None
    language, english, letters = detect_language(text, detect)
    score = analyzer.polarity_scores(text)["compound"] if letters and english is not False else None
    label = None if score is None else "positive" if score > 0.05 else "negative" if score < -0.05 else "neutral"
    published = parse_time(info.get("publishedAt"))
    return {"extraction_date": now.astimezone(REPORT_TZ).date().isoformat(), "comment_id": top["id"], "video_id": thread.get("snippet", {}).get("videoId"), "region": None, "comment_rank": rank, "text": text, "like_count": integer(info.get("likeCount")), "reply_count": integer(thread.get("snippet", {}).get("totalReplyCount")), "published_at_utc": stamp(published) if published else None, "published_at_et": published.astimezone(REPORT_TZ).strftime("%Y-%m-%d %H:%M:%S") if published else None, "comment_language": language, "is_english": english, "sentiment_compound": score, "sentiment_label": label}


def collect_one_comments(api, store, vid, now, detect, analyzer, log):
    today = now.astimezone(REPORT_TZ).date().isoformat()
    state = store.get("comment_progress", vid, {"watermark": None, "cycle": None, "last_completed_day": None, "status": "pending"})
    if state["status"] == "comments_disabled":
        return
    if state["cycle"] is None:
        if state["last_completed_day"] == today or (state["watermark"] and not DAILY_NEW_COMMENTS):
            return
        state["cycle"] = {"id": vid + "|" + iso(now), "upper": stamp(now), "lower": state["watermark"], "order": "time" if state["watermark"] else "relevance", "token": None, "scanned": 0, "accepted": 0, "pages": 0}
        state["status"] = "pending"
        with store.conn:
            store.put("comment_progress", vid, state)
    cycle = state["cycle"]
    pages_this_run = 0
    start_count = store.get("comment_daily_counts", today + "|" + vid, 0)
    accepted_today = start_count
    while pages_this_run < MAX_COMMENT_PAGES_PER_VIDEO_PER_RUN and accepted_today < COMMENTS_PER_VIDEO:
        max_results = min(100, COMMENTS_PER_VIDEO - accepted_today)
        if cycle["lower"] is None:
            max_results = min(max_results, COMMENTS_PER_VIDEO - cycle["accepted"])
        if max_results <= 0:
            break
        fields = "nextPageToken,items(snippet(videoId,totalReplyCount,topLevelComment(id,snippet(textOriginal,textDisplay,publishedAt,likeCount))))"
        try:
            data = api.get("commentThreads", part="snippet", videoId=vid, order=cycle["order"], textFormat="plainText", maxResults=max_results, pageToken=cycle["token"], fields=fields)
        except ApiError as exc:
            with store.conn:
                if exc.reason == "commentsDisabled":
                    state["status"] = "comments_disabled"
                elif exc.reason == "invalidPageToken":
                    cycle["token"] = None
                    state["status"] = "retry"
                else:
                    state["status"] = "retry"
                state["last_error"] = str(exc)
                store.put("comment_progress", vid, state)
            log(f"Comments for {vid}: {exc}; existing records retained.")
            return
        pages_this_run += 1
        cycle["pages"] += 1
        upper, lower = parse_time(cycle["upper"]), parse_time(cycle["lower"])
        reached_lower = False
        with store.conn:
            for thread in data.get("items", []):
                top = thread.get("snippet", {}).get("topLevelComment", {})
                published = parse_time(top.get("snippet", {}).get("publishedAt"))
                if not published or published > upper:
                    continue
                if lower and published <= lower:
                    reached_lower = True
                    continue
                cycle["scanned"] += 1
                row = comment_row(thread, utc_now(), cycle["scanned"], detect, analyzer)
                if row is None:
                    continue
                row["video_id"] = vid
                row["extraction_date"] = today
                member_key = cycle["id"] + "|" + row["comment_id"]
                if store.get("cycle_members", member_key) is not None:
                    continue
                store.put("cycle_members", member_key, True)
                cycle["accepted"] += 1
                accepted_today += 1
                if store.get("comments", row["comment_id"]) is None:
                    store.put("comments", row["comment_id"], row)
            cycle["token"] = data.get("nextPageToken")
            first_sample_complete = lower is None and cycle["accepted"] >= COMMENTS_PER_VIDEO
            complete = reached_lower or not cycle["token"] or first_sample_complete
            if complete:
                store.put("comment_cycles", cycle["id"], {**cycle, "completed_at": stamp(utc_now()), "reason": "initial_sample_limit" if first_sample_complete else "lower_bound" if reached_lower else "end_of_pages"})
                state.update(watermark=cycle["upper"], cycle=None, status="complete", last_completed_day=today)
            else:
                state["status"] = "pending"
            store.put("comment_daily_counts", today + "|" + vid, accepted_today)
            store.put("comment_progress", vid, state)
        if complete:
            break
    log(f"Comments {vid}: {accepted_today - start_count} accepted this run; status={state['status']}.")


def collect_comments(api, store, now, detect, analyzer, log):
    today = now.astimezone(REPORT_TZ).date().isoformat()
    tasks = []
    for vid in sorted(active_control_ids(store)):
        if store.get("videos", today + "|" + vid) is None:
            continue
        state = store.get("comment_progress", vid, {})
        tasks.append((state.get("last_attempt_day", ""), vid))
    for _, vid in sorted(tasks):
        collect_one_comments(api, store, vid, now, detect, analyzer, log)
        state = store.get("comment_progress", vid)
        if state:
            with store.conn:
                state["last_attempt_day"] = today
                store.put("comment_progress", vid, state)


def export_csv(store, folder):
    folder.mkdir(parents=True, exist_ok=True)
    specs = [("videos", "control_videos.csv", VIDEO_COLUMNS), ("channels", "control_channels.csv", CHANNEL_COLUMNS), ("comments", "control_comments.csv", COMMENT_COLUMNS), ("matches", "control_matches.csv", MATCH_COLUMNS)]
    report = {}
    for kind, name, columns in specs:
        path = folder / name
        temporary = path.with_suffix(".csv.tmp")
        count = 0
        with temporary.open("w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=columns, extrasaction="ignore")
            writer.writeheader()
            for _, row in store.rows(kind):
                writer.writerow(row)
                count += 1
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
        report[name] = {"rows": count, "bytes": path.stat().st_size}
    return report


def make_log(folder):
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / (utc_now().strftime("run_%Y%m%d_%H%M%S_%f") + ".txt")
    def log(message):
        print(message, flush=True)
        with path.open("a", encoding="utf-8") as handle:
            handle.write(iso(utc_now()) + " " + message + "\n")
    return log


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-dir", type=Path, default=BASE_DIR)
    parser.add_argument("--input-dir", type=Path, default=None,
                        help="folder with the cumulative youtube_videos.csv and youtube_channels.csv (default: the data folder; "
                             "control_collection/input is used if the data folder has no youtube_videos.csv)")
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR,
                        help="where the four control_*.csv files are written (default: data/control, where the notebooks read them)")
    parser.add_argument("--validate-only", action="store_true")
    parser.add_argument("--export-only", action="store_true")
    parser.add_argument("--phase", choices=["all", "match", "collect"], default="all")
    args = parser.parse_args(argv)
    base = args.base_dir.resolve()
    input_dir = (args.input_dir or (DEFAULT_INPUT_DIR if (DEFAULT_INPUT_DIR / "youtube_videos.csv").exists() else base / "input")).resolve()
    output_dir = args.output_dir.resolve()
    if args.validate_only:
        _, _, _, report = load_inputs(input_dir)
        print(json.dumps(report, indent=2))
        return 0
    try:
        from filelock import FileLock, Timeout
    except ImportError:
        raise SystemExit("Missing dependencies. Run: python -m pip install -r requirements.txt") from None
    state_dir = base / "_state"
    state_dir.mkdir(parents=True, exist_ok=True)
    lock = FileLock(str(state_dir / "collection.lock"), timeout=0)
    try:
        lock.acquire()
    except Timeout:
        raise SystemExit("Another collector is running in this project. Wait for it to finish.") from None
    store = Store(state_dir / "progress.sqlite3")
    log = make_log(base / "logs")
    code = 0
    try:
        existing_exports = list(output_dir.glob("control_*.csv")) if output_dir.exists() else []
        if existing_exports and not store.conn.execute("SELECT 1 FROM objects LIMIT 1").fetchone():
            raise ValueError("Existing exports were found without their progress database. Restore _state before running; exports will not be overwritten.")
        if args.export_only:
            log(json.dumps(export_csv(store, output_dir), indent=2))
            return 0
        anchors, excluded, categories, report = load_inputs(input_dir)
        now = utc_now()
        if report["latest_input_date"] != now.astimezone(REPORT_TZ).date().isoformat():
            raise ValueError("Inputs are not dated today in New York. Obtain today's cumulative exports before selecting controls.")
        missing_regions = EXPECTED_REGIONS - set(report["regions"])
        stale_regions = [r for r in EXPECTED_REGIONS if report["latest_date_by_region"].get(r) != report["latest_input_date"]]
        if missing_regions or stale_regions:
            raise ValueError(f"Today's four-country inputs are incomplete. Missing or stale regions: {sorted(set(stale_regions) | missing_regions)}")
        try:
            from dotenv import dotenv_values
            from langdetect import DetectorFactory, detect
            from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
        except ImportError:
            raise RuntimeError("Missing dependencies. Run: python -m pip install -r requirements.txt") from None
        env_file = base / "inf.env"
        if not env_file.exists():
            env_file = PROJECT_DIR / "inf.env"          # the shared project-level inf.env (the same file config.py reads)
        config = dotenv_values(env_file)
        key = str(config.get("YOUTUBE_KEY") or os.environ.get("YOUTUBE_KEY") or "").strip()
        if not key:
            raise ValueError("YOUTUBE_KEY is missing. Put YOUTUBE_KEY=your_key in inf.env in the project folder (the folder with config.py).")
        DetectorFactory.seed = 0
        if detect("This video is very interesting and I enjoyed watching it today.") != "en":
            raise RuntimeError("Language detection startup check failed.")
        analyzer = SentimentIntensityAnalyzer()
        api = YouTube(key, store)
        with store.conn:
            for vid in excluded:
                store.put("listed_ids", vid, True)
            store.put("run_reports", iso(now), report)
        excluded = {vid for vid, _ in store.rows("listed_ids")}
        apply_matching_scope(store, anchors, state_dir, log)
        log("Input check: " + json.dumps(report))
        log("No control listing-status tracking is performed. Region and local publish time remain blank for controls.")
        try:
            if args.phase in {"all", "match"}:
                run_matching(api, store, anchors, excluded, now, log)
        except BudgetStop as exc:
            log(str(exc))
        if args.phase in {"all", "collect"}:
            refresh_controls(api, store, now, categories, log)
            collect_comments(api, store, now, detect, analyzer, log)
    except BudgetStop as exc:
        log(str(exc))
    except KeyboardInterrupt:
        code = 130
        log("Interrupted. Committed progress is retained; rerun to continue.")
    except (ValueError, RuntimeError, ApiError, OSError) as exc:
        code = 1
        log(f"Stopped: {exc}")
    finally:
        if store.conn.execute("SELECT 1 FROM objects WHERE kind IN ('videos','channels','comments','matches') LIMIT 1").fetchone():
            try:
                output = export_csv(store, output_dir)
                log("Saved outputs: " + json.dumps(output))
                log(f"Total CSV size: {sum(x['bytes'] for x in output.values()) / 1e6:.2f} MB")
            except OSError:
                code = 1
                log("CSV export failed. Close files open in Excel, then run with --export-only. Database progress is intact.")
        store.conn.close()
        lock.release()
    log("Finished. Check the log for incomplete tasks; not every video is guaranteed 5 controls or 2,000 comments.")
    return code


if __name__ == "__main__":
    sys.exit(main())
