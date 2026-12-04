"""Content and Trends areas, built from Aleksandra's saved tables (content_*.csv, trends_*.csv in outputs/analysis/).

Each page is a list of blocks (PAGES below), drawn by one template. To change a page, edit its blocks; to use Aleksandra's own
layout later, give the page its own template instead. Blocks:
  ("h2", text)  ("note", text)  ("scope", text)  ("charts", [(id, chart name, params, height), ...])  ("select", label, chart id, param, [(value, text)], default)
  ("table", csv name, [(column, label, kind)], max rows, sort column, ascending)   kind: int / pct1 / text
"""
from flask import Blueprint, Response, abort, render_template, request

import common
from . import charts

KEYWORDS = ["avengers", "breakdown", "chapter", "doomsday", "final", "gta", "hidden", "keyword", "money", "reaction", "supercars", "thunderstruck", "trailer"]
CATS = ["Music", "Gaming", "Entertainment", "People & Blogs", "Film & Animation", "Sports", "Comedy", "News & Politics", "Howto & Style"]

PAGES = {
    "content": {
        "strategy": dict(title="Content strategy", lead="Popularity is not performance: the categories that fill the trending lists are not always the ones with the most views or the most engagement.", blocks=[
            ("scope", 'Trending videos of the US, Canada, the UK and Australia, 12 to 27 Nov 2026 (16 days); a video counts once. Engagement rankings use only categories with at least 30 videos that have engagement data. The country charts and the leaders table cover all 24 countries on the 12 days they share (16 to 27 Nov).'),
            ("charts", [("c1", "content_share", {}, None)]),
            ("note", "Share of each country's trending videos by category (US, Canada, UK, Australia). Gaming fills about two thirds of the lists, followed by Music and Entertainment."),
            ("charts", [("c0", "category_views", {}, None)]),
            ("charts", [("c2", "content_reach_engagement", {}, None)]),
            ("note", "Bubbles far to the right have the highest reach, bubbles high up have the most interaction per view. The two are rarely the same category."),
            ("charts", [("c5", "category_engagement", {}, None)]),
            ("charts", [("c3", "content_leaders", {}, None)]),
            ("h2", "A category in every country"),
            ("select", "Category", "c4", "category", [(c, c) for c in CATS], "Music"),
            ("charts", [("c4", "content_country_views", {"category": "Music"}, None)]),
            ("h2", "Category leaders by country"),
            ("table", "content_category_leaders_all_countries", [("region", "Country", "text"), ("most_popular", "Most popular", "text"), ("category_share_pct", "Share of list (%)", "pct1"),
                                                                 ("highest_reach", "Highest reach", "text"), ("highest_engagement", "Highest engagement", "text"), ("country_unique_videos", "Videos", "int")], 30, "region", True),
        ]),
        "format": dict(title="Format strategy", lead="Videos of 1 to 5 minutes lead engagement in most core markets, while 20 to 60 minute videos are the largest group: what video length does to engagement and how long the trending videos are.", blocks=[
            ("scope", 'Trending videos of the US, Canada, the UK and Australia, 12 to 27 Nov 2026; a video counts once, and videos without a duration are left out. Lengths are grouped as up to 1, 1 to 5, 5 to 10, 10 to 20, 20 to 60 and over 60 minutes.'),
            ("select", "Measure", "f1", "metric", [("median_engagement_pct", "Median engagement"), ("avg_engagement_pct", "Average engagement")], "median_engagement_pct"),
            ("charts", [("f1", "format_engagement", {}, None)]),
            ("charts", [("f2", "format_duration_mix", {}, None)]),
            ("note", "Engagement is interaction per view. Medians are less sensitive to a few very popular videos than averages."),
        ]),
        "coverage": dict(title="Data coverage", lead="Which days and countries the content tables cover.", blocks=[
            ("scope", 'The first table lists every country in the data with its own first and last day; the second covers the four core countries (12 to 27 Nov, 16 days). Comparisons across all 24 countries use only the 12 days they share (16 to 27 Nov).'),
            ("table", "content_country_coverage", [("region", "Country", "text"), ("first_day", "First day", "text"), ("last_day", "Last day", "text"),
                                                   ("collection_days", "Days", "int"), ("unique_videos", "Unique videos", "int"), ("total_snapshots", "Snapshots", "int")], 30, "unique_videos", False),
            ("table", "content_by_category", [("category_name", "Category", "text"), ("videos", "Videos", "int"), ("avg_views", "Average views", "int"),
                                              ("avg_engagement_rate", "Engagement rate", "pct1x"), ("engagement_coverage_pct", "Engagement coverage (%)", "pct1")], 20, "videos", False),
        ]),
    },
    "trends": {
        "timing": dict(title="Market timing", lead="How quickly each market refreshes its trending list, and how long a video stays on it.", blocks=[
            ("scope", 'Trending lists of the US, Canada, the UK and Australia, 12 to 27 Nov 2026 (16 days). The country comparison of days on the list covers all 24 countries on the 12 days they share (16 to 27 Nov). Rank movements compare a video with the day before, in the same country.'),
            ("charts", [("t1", "days_by_country", {}, None)]),
            ("note", "The four core markets are coloured; the other countries are grey. All 24 countries are counted on the same 12 days (16 to 27 Nov), so they can be compared; the 16-day figures of the four core markets (Longevity page) are a little different."),
            ("select", "Measure", "t2", "metric", [("new_entrant_pct", "New entrants"), ("avg_absolute_rank_change", "Average rank change"), ("pct_moving_down", "Videos moving down")], "new_entrant_pct"),
            ("charts", [("t2", "rank_refresh", {}, None)]),
            ("charts", [("t4", "rank_volatility", {}, None)]),
            ("charts", [("t3", "daily_refresh", {}, None)]),
        ]),
        "signals": dict(title="Emerging topics", lead="Keywords whose share of trending titles grew or fell between the first and the second half of the collection period.", blocks=[
            ("scope", 'Titles of trending videos in the US, Canada, the UK and Australia. Early period: 12 to 19 Nov; late period: 20 to 27 Nov. Words of at least 3 letters, common words removed; a video counts once per period, and a keyword needs at least 5 videos in the late period.'),
            ("select", "Show", "s1", "kind", [("Growing", "Growing keywords"), ("Declining", "Declining keywords")], "Growing"),
            ("charts", [("s1", "emerging_keywords", {}, None)]),
            ("charts", [("s3", "keyword_heatmap", {}, None)]),
            ("note", "Each cell is the share of that day's trending titles that contain the keyword."),
            ("h2", "One keyword day by day"),
            ("select", "Keyword", "s2", "keyword", [(k, k) for k in KEYWORDS], "avengers"),
            ("charts", [("s2", "keyword_daily", {}, None)]),
        ]),
        "reach": dict(title="Partnerships and reach", lead="Repeated international presence is more informative than one viral hit.", blocks=[
            ("scope", 'Trending videos and creators of the US, Canada, the UK and Australia, 12 to 27 Nov 2026. The overlap chart on the right covers all 24 countries on the 12 common days (16 to 27 Nov); the creator table lists creators with the most countries and trending videos.'),
            ("charts", [("r1", "overlap", {}, None), ("r3", "international_reach", {}, None)]),
            ("charts", [("r2", "creator_reach", {}, None)]),
            ("h2", "Creators trending in all four core markets"),
            ("table", "trends_creator_cross_country_reach", [("channel_title", "Creator", "text"), ("countries", "Countries", "int"), ("trending_videos", "Trending videos", "int"),
                                                              ("multi_market_video_pct", "Multi-market videos (%)", "pct1"), ("best_rank", "Best rank", "int"), ("reach_type", "Reach", "text")], 25, "trending_videos", False),
        ]),
        "longevity": dict(title="Longevity", lead="How many days videos stay on the list, by category, length and creator.", blocks=[
            ("scope", 'Days on the list of videos in the US, Canada, the UK and Australia, 12 to 27 Nov 2026 (16 days at most); a video counts once across the four countries. The category chart shows categories with at least 10 videos, the creator chart creators with at least 3 videos. Videos already on the list before 12 Nov are counted from that day.'),
            ("charts", [("l1", "days_by_category", {}, None), ("l2", "days_by_length", {}, None)]),
            ("charts", [("l3", "days_by_creator", {}, None)]),
            ("note", "Most videos stay one day. A long stay is rare, so creators with only a few videos should be read with care."),
        ]),
        "method": dict(title="Methodology", lead="How the Content and Trends tables were made.", blocks=[
            ("scope", 'Core results: the US, Canada, the UK and Australia, 12 to 27 Nov 2026 (16 days). The international extension uses all 24 countries on the 12 days they share (16 to 27 Nov), so the two are not mixed in one comparison.'),
            ("note", "The tables are built from the daily snapshots of YouTube's most-popular lists. A video's days on the list are the number of collection days it appeared; the country comparison counts every country on the same 12 shared days (16 to 27 Nov), while the core-market pages use all 16 days, so the two are not mixed."),
            ("note", "Keyword growth compares the first and the second half of the collection period (percentage-point change in the share of trending titles). It shows direction, not cause."),
            ("note", "Rank movements compare a video's position on consecutive days; a new entrant has no earlier position. Engagement is interactions per view and covers videos with valid counts only."),
        ]),
    },
}


def _format(value, kind):
    try:
        if kind == "int":
            return f"{int(value):,}"
        if kind == "pct1":
            return f"{float(value):.1f}"
        if kind == "pct1x":
            return f"{float(value) * 100:.1f}%"
    except (TypeError, ValueError):
        return ""
    return "" if value != value else str(value)


def _table(block):
    _, name, cols, limit, sort, asc = block
    df = common.load(name)
    if df.empty:
        return dict(name=name, missing=True, cols=[], rows=[])
    if sort in df:
        df = df.sort_values(sort, ascending=asc)
    rows = [[_format(r[c], k) for c, _, k in cols] for _, r in df.head(limit).iterrows()]
    return dict(name=name, missing=False, cols=[label for _, label, _ in cols], rows=rows, total=len(df))


def make(area_key: str) -> Blueprint:
    bp = Blueprint(area_key, __name__, template_folder="templates")
    pages = PAGES[area_key]

    def view(page):
        def render():
            info = pages[page]
            blocks = [(b, _table(b)) if b[0] == "table" else (b, None) for b in info["blocks"]]
            extra = {}
            return render_template("areas/page.html", info=info, blocks=blocks, extra=extra, page_key=page)
        return render

    for page in pages:
        bp.add_url_rule(f"/{page}", endpoint=page, view_func=view(page))
    bp.add_url_rule("/", endpoint="index", view_func=view(next(iter(pages))))

    @bp.route("/api/chart/<name>")
    def chart_api(name):
        func = charts.CHARTS.get(name)
        if func is None:
            abort(404)
        try:
            fig = func(request.args.to_dict())
        except Exception as error:
            fig = charts.empty(f"This chart could not be drawn: {error}")
        return Response(fig.to_json(), mimetype="application/json")

    return bp
