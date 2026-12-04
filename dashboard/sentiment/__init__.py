"""Sentiment area of the dashboard (Part 1, owner: Worakamon). Pages, chart API and the text that comes from the saved tables."""
from __future__ import annotations

import json

import pandas as pd
from flask import Blueprint, Response, abort, render_template, request

import common
from common import bullets, fmt_signed, load, pct

from . import charts

bp = Blueprint("sentiment", __name__, template_folder="templates")

PAGES = [  # (endpoint, label)
    ("overview", "Overview"),
    ("trending_vs_control", "Trending vs control"),
    ("categories", "Categories"),
    ("videos", "Videos and channels"),
    ("content", "What is trending"),
    ("gaming", "Gaming deep dive"),
    ("method", "Method and caveats"),
]


# ---------------------------------------------------------------- chart API
@bp.route("/api/chart/<name>")
def chart_api(name):
    func = charts.CHARTS.get(name)
    if func is None:
        abort(404)
    try:
        fig = func(request.args.to_dict())
    except Exception as error:  # a broken table should show a message in the chart box, not break the page
        fig = charts.empty(f"This chart could not be drawn: {error}")
    return Response(fig.to_json(), mimetype="application/json")


@bp.route("/status")
def status():
    """Which result tables the pages used, and which are missing (run cell 7.7 of insight.ipynb to create them)."""
    for name in list(charts.CHARTS):
        try:
            charts.CHARTS[name]({})
        except Exception:
            pass
    overview_data()
    categories_data()
    videos_data()
    rows = [{"name": n, "found": n not in common.MISSING} for n in sorted(common.USED)]
    return render_template("sentiment/status.html", rows=rows, folder=str(common.ANALYSIS_DIR))


# ---------------------------------------------------------------- text computed from the tables
def _t(x):
    """Text from a table cell: None when the cell is empty (pandas reads an empty cell as NaN)."""
    return None if pd.isna(x) or str(x).strip().lower() == "nan" or not str(x).strip() else str(x).strip()


def _row(df: pd.DataFrame, column: str, value):
    hit = df[df[column] == value] if not df.empty and column in df else df.iloc[0:0]
    return hit.iloc[0] if len(hit) else None


def coverage():
    df = load("overview_data_coverage")
    return {str(k).strip(): v for k, v in zip(df.iloc[:, 0], df.iloc[:, 1])} if not df.empty else {}


def headline_findings():
    """The headline findings with their numbers, written from the saved tables so they follow every new run."""
    out = []
    diff = load("sentiment_trending_vs_control_xlmr_difference")
    pairs = load("sentiment_matched_pairs_trending_vs_control")
    gem = load("sentiment_gemini_shares_random_sample")
    d = _row(diff, "metric", "xlmr_mean")
    if d is not None:
        if d["clear_difference"] and d["trending_minus_control"] > 0:
            head, lead = "Trending videos are not more negative than control videos. If anything they are slightly more positive.", fmt_signed(d["trending_minus_control"])
        elif d["clear_difference"]:
            head, lead = "Trending videos are more negative than control videos.", fmt_signed(d["trending_minus_control"])
        else:
            head, lead = "No clear difference in sentiment between trending and control videos.", fmt_signed(d["trending_minus_control"])
        text = f"XLM-R average score, trending minus control: {fmt_signed(d['trending_minus_control'])} (95% interval {fmt_signed(d['ci_low'])} to {fmt_signed(d['ci_high'])})."
        x = _row(pairs, "method", "xlmr") if "method" in pairs else None
        if x is not None and "mean_difference" in pairs:
            text += f" Matched pairs ({int(x['pairs']):,}): {fmt_signed(x['mean_difference'], 2)}, trending more positive in {pct(x['share_pairs_trending_more_positive'])} of pairs."
        both = _row(gem, "group", "both")
        tr, co = _row(gem, "group", "trending"), _row(gem, "group", "control")
        if tr is not None and co is not None:
            text += f" Gemini on {int(both['comments']) if both is not None else 500} random comments: negative {pct(tr['gemini_negative'], 1)} in trending and {pct(co['gemini_negative'], 1)} in control."
        out.append(dict(number=lead, head=head, text=text, page="trending_vs_control", ai=False))
    both = _row(gem, "group", "both")
    acc = load("sentiment_method_accuracy_vs_hand_labels")
    if both is not None and not acc.empty:
        accs = {r["method"]: r["accuracy"] for _, r in acc.iterrows()}
        text = (f"Share of the same comments called negative: XLM-R {pct(both['xlmr_negative_same_comments'], 1)}, Gemini {pct(both['gemini_negative'], 1)}, "
                f"VADER {pct(both['vader_negative_same_comments'], 1)}. Accuracy against hand labels: " + ", ".join(f"{k} {pct(v)}" for k, v in accs.items()) + ".")
        out.append(dict(number=f"{pct(both['gemini_negative'])} negative", head="The method changes the picture, so use Gemini for real shares and XLM-R to compare groups.",
                        text=text, page="method", ai=False))
    shares = load("sentiment_feeling_shares_by_category")
    s = shares[(shares["group"] == "both") & shares["enough_videos"] & (shares["category_name"] != "All categories")] if not shares.empty else shares
    if not s.empty:
        best, worst = s.sort_values("negative").iloc[0], s.sort_values("negative").iloc[-1]
        text = (f"{best['category_name']} is the most positive category ({pct(best['negative'])} negative comments), {worst['category_name']} the most negative "
                f"({pct(worst['negative'])}).")
        dn = _row(diff, "metric", "xlmr_negative")
        if dn is not None and (worst["negative"] - best["negative"]) > abs(dn["trending_minus_control"]):
            text += " The gap between categories is bigger than the gap between trending and control."
        cat = load("sentiment_trending_vs_control_by_category")
        if not cat.empty:
            clear = cat[cat["clear_difference"] & cat["enough_videos"]].sort_values("xlmr_difference", ascending=False)
            if len(clear):
                text += " Trending is clearly more positive than control in " + ", ".join(f"{r['category_name']} ({fmt_signed(r['xlmr_difference'], 2)})" for _, r in clear.iterrows()) + "."
        out.append(dict(number=f"{best['category_name']} vs {worst['category_name']}", head="Category matters more than trending status.", text=text, page="categories", ai=False))
    length = load("sentiment_trending_vs_control_by_video_length")
    if not length.empty:
        ok = length[length["clear_difference"] & length["enough_videos"]]
        if len(ok):
            r = ok.sort_values("xlmr_difference", ascending=False).iloc[0]
            out.append(dict(number=fmt_signed(r["xlmr_difference"], 2), head=f"{r['video_length']} trending videos are more positive than their controls.",
                            text="Longer videos show no clear difference, and the control group has very few long videos, so do not over-read them.", page="trending_vs_control", ai=False))
    pop = load("popular_video_reading")
    if not pop.empty:
        neg = pop[pop["group"] == "negative"]
        gta = int(neg["title"].str.contains("gta|grand theft", case=False, na=False).sum())
        banter = int((neg["banter"].astype(str).str.lower() == "yes").sum())
        tones = neg["tone"].value_counts().to_dict()
        pos_cat = pop[pop["group"] == "positive"]["category_name"].value_counts()
        text = (f"{gta} of the {len(neg)} most negative popular videos are about GTA 6. Gemini reads them as " + ", ".join(f"{v} {k}" for k, v in tones.items()) +
                f"; {banter} are flagged as banter. The {int((pop['group'] == 'positive').sum())} most positive popular videos are mostly {pos_cat.index[0]}.")
        out.append(dict(number=f"{gta} of {len(neg)}", head="Popular videos with negative scores are mostly GTA 6 hype, not unhappy viewers.", text=text, page="videos", ai=True))
    corr = load("sentiment_performance_correlation")
    r = _row(corr, "performance", "log_views")
    if r is not None:
        text = f"Spearman correlation between sentiment and views: {r['spearman']:+.3f} (95% interval {r['ci_low']:+.3f} to {r['ci_high']:+.3f})."
        e = _row(corr, "performance", "engagement_rate")
        if e is not None:
            text += f" With engagement rate: {e['spearman']:+.2f}."
        out.append(dict(number=f"{r['spearman']:+.2f}", head="No link between sentiment and views." if not r["clear_relation"] else "Sentiment and views are related.", text=text, page="videos", ai=False))
    mix = load("sentiment_content_mix_by_category_country")
    if not mix.empty:
        g = mix[(mix["scope"] == "All categories") & (mix["field"] == "gta6") & (mix["label"] == "yes")]
        if len(g):
            out.append(dict(number=pct(g["share"].iloc[0]), head="About a quarter of all trending videos are about GTA 6.",
                            text="The collection window is the GTA 6 launch, so part of what looks like a general pattern is this one event.", page="content", ai=True))
    return out


def overview_data():
    """The numbers at the top of the Overview, in two groups: what was collected (all countries) and what the sentiment results use."""
    from palette import COUNTRY_NAMES

    cov = coverage()
    x = load("sentiment_trending_vs_control_xlmr")
    groups = []
    if cov:
        trending, control = cov.get("of which trending", ""), cov.get("of which control", "")
        groups.append(dict(title=f"What was collected: all {cov.get('Countries (regions)', '')} countries",
                           cards=[("Days collected", cov.get("Days collected", ""), ""),
                                  ("Countries", cov.get("Countries (regions)", ""), "trending lists"),
                                  ("Videos in total", cov.get("Videos in total", ""), f"{trending} trending, {control} control" if trending else "")]))
    cards = [("Countries", str(len(COUNTRY_NAMES)), ", ".join(COUNTRY_NAMES))]
    if not x.empty:
        t, c = _row(x, "source", "trending"), _row(x, "source", "control")
        if t is not None:
            cards.append(("Trending videos scored", f"{int(t['videos']):,}", "with comment sentiment"))
        if c is not None:
            cards.append(("Control videos scored", f"{int(c['videos']):,}", "matched comparison videos"))
    groups.append(dict(title="What the sentiment results use: the four main countries", cards=cards))
    window = f"{cov.get('First day of trending data', '?')} to {cov.get('Last day of trending data', '?')}" if cov else ""
    return groups, headline_findings(), window


def categories_data():
    themes, insights, summaries = load("category_comment_themes"), load("category_insights"), load("category_video_summaries")
    shares = load("sentiment_feeling_shares_by_category")
    cat = load("sentiment_trending_vs_control_by_category")
    ranking = load("sentiment_top_categories_ranking")
    names = []
    for df, col in ((ranking, "category_name"), (themes, "category_name"), (insights, "category_name"), (summaries, "category_name")):
        if not df.empty:
            for n in df[col]:
                if n not in names:
                    names.append(n)
    out = []
    for name in names:
        t, i, c = _row(themes, "category_name", name), _row(insights, "category_name", name), _row(cat, "category_name", name)
        videos = summaries[summaries["category_name"] == name] if not summaries.empty else summaries
        item = dict(name=name, tone=t["tone"] if t is not None else None, summary=t["summary"] if t is not None else None, themes=bullets(t["themes"]) if t is not None else [],
                    insight=None, videos=[], stats=None)
        if i is not None:
            item["insight"] = dict(videos_used=int(i["videos_used"]), feeling=i["feeling"], love=bullets(i["people_love"]), dislike=bullets(i["people_dislike"]),
                                   creators=bullets(i["creator_ideas"]), brands=bullets(i["brand_notes"]))
        for _, v in videos.iterrows():
            item["videos"].append(dict(title=v["title"], channel=v["channel"], tone=_t(v["tone"]), themes=bullets(v["themes"]), likes=bullets(v["likes"]),
                                       dislikes=bullets(v["dislikes"]), quote=_t(v["quote"]), feeling=_t(v["feeling"])))
        if c is not None:
            item["stats"] = dict(trend=c["xlmr_trending"], control=c["xlmr_control"], diff=c["xlmr_difference"], clear=bool(c["clear_difference"]),
                                 n_trend=int(c["trending_videos_scored"]), n_control=int(c["control_videos"]), neg_trend=c["xlmr_negative_trending"], neg_control=c["xlmr_negative_control"])
        out.append(item)
    return out


def videos_data():
    pop, top1 = load("popular_video_reading"), load("top1_channel_summary")
    popular = []
    for _, r in pop.iterrows():
        popular.append(dict(group=r["group"], category=r["category_name"], title=r["title"], channel=r["channel"], views=int(r["views"]), score=r["xlmr_mean"], tone=_t(r["tone"]),
                            feeling=_t(r["feeling"]), themes=bullets(r["themes"]), likes=bullets(r["likes"]), dislikes=bullets(r["dislikes"]), banter=str(r["banter"]).lower() == "yes", quote=_t(r["quote"])))
    top = None
    if not top1.empty:
        r = top1.iloc[0]
        top = dict(name=r["channel_title"], tone=_t(r["tone"]), themes=bullets(r["themes"]), summary=r["summary"], videos=int(r["videos_used"]))
    return popular, top


# ---------------------------------------------------------------- pages
@bp.route("/")
def overview():
    kpi_groups, findings, window = overview_data()
    return render_template("sentiment/overview.html", page="overview", kpi_groups=kpi_groups, findings=findings, window=window)


@bp.route("/trending-vs-control")
def trending_vs_control():
    by_len = load("sentiment_trending_vs_control_length_by_category")   # length by category exists only for the categories with enough videos
    categories = ["All categories"] + (list(dict.fromkeys(by_len["category_name"])) if not by_len.empty else [])
    return render_template("sentiment/trending_vs_control.html", page="trending_vs_control", category_options=[(c, c) for c in categories],
                           comment_vader=load("sentiment_by_comment_length_trending_vs_control").to_dict("records"))


@bp.route("/categories")
def categories():
    data = categories_data()
    return render_template("sentiment/categories.html", page="categories", categories=data)


@bp.route("/videos")
def videos():
    popular, top = videos_data()
    cats = load("sentiment_top_categories_ranking")
    categories = ["All categories"] + (list(cats["category_name"]) if not cats.empty else [])
    neg = load("sentiment_popular_videos_most_negative")
    return render_template("sentiment/videos.html", page="videos", popular=popular, top=top, category_options=[(c, c) for c in categories],
                           top_groups=top_groups_data(), rank_notes=rank_text(), most_negative=neg.to_dict("records"))


@bp.route("/content")
def content():
    mix = load("sentiment_content_mix_by_category_country")
    scopes = list(dict.fromkeys(mix["scope"])) if not mix.empty else ["All categories"]
    topics = load("sentiment_content_topics_by_category")
    topic_cats = list(dict.fromkeys(topics["category_name"])) if not topics.empty else []
    return render_template("sentiment/content.html", page="content", scope_options=[(c, c) for c in scopes], topic_options=[(c, c) for c in topic_cats],
                           first_topic="Gaming" if "Gaming" in topic_cats else (topic_cats[0] if topic_cats else None))


@bp.route("/gaming")
def gaming():
    win = load("gaming_winning_factors")
    factors = None
    if not win.empty:
        r = win.iloc[0]
        factors = dict(videos=int(r["videos_used"]), well=bullets(r["well_received"]), poor=bullets(r["poorly_received"]), ideas=bullets(r["creator_ideas"]), caution=r["caution"])
    reading = load("gaming_best_vs_worst_reading")
    videos = []
    for _, r in reading.iterrows():
        videos.append(dict(group=r["group"], title=r["title"], channel=r["channel"], views=int(r["views"]), score=r["xlmr_mean"], tone=_t(r["tone"]), feeling=_t(r["feeling"]),
                           themes=bullets(r["themes"]), likes=bullets(r["likes"]), dislikes=bullets(r["dislikes"]), banter=str(r["banter"]).lower() == "yes", quote=_t(r["quote"])))
    features = load("sentiment_gaming_best_vs_worst_features")
    return render_template("sentiment/gaming.html", page="gaming", factors=factors, videos=videos, groups=sorted({v["group"] for v in videos}), has_features=not features.empty)


@bp.route("/method")
def method():
    acc, agree, lang = load("sentiment_method_accuracy_vs_hand_labels"), load("sentiment_method_agreement"), load("sentiment_language_scope_by_country")
    langs = load("sentiment_top_non_english_languages_by_country")
    countries = list(dict.fromkeys(langs.sort_values("comments", ascending=False)["country"])) if not langs.empty else []
    return render_template("sentiment/method.html", page="method", agree=agree.to_dict("records"), lang=lang.to_dict("records"), lang_cols=list(lang.columns),
                           country_options=[(c, c) for c in countries], first_country="BR" if "BR" in countries else (countries[0] if countries else None),
                           vader_overview=load("sentiment_trending_vs_control_overview").to_dict("records"), vader_country=load("sentiment_trending_vs_control_vader").to_dict("records"),
                           vader_pooled=load("sentiment_trending_vs_control_vader_pooled").to_dict("records"))


# ---------------------------------------------------------------- more tables for the pages
def top_groups_data():
    """The three 'top video' groups of the notebook (most views, longest on the list, the #1 YouTuber) with Gemini's summary of each video's comments.

    The saved summaries have no group column, so the groups are rebuilt the same way as in the notebook: 10 most-viewed videos,
    10 videos longest on the list, and all videos of the #1 YouTuber (the channel in top1_channel_summary.csv).
    """
    stats, summ, direction, top1 = (load("sentiment_trending_video_stats_vader"), load("video_comment_summaries"),
                                    load("sentiment_top_videos_direction"), load("top1_channel_summary"))
    if stats.empty or summ.empty:
        return []
    channel = top1.iloc[0]["channel_title"] if not top1.empty else None
    groups = [("most views", "Most views", stats.sort_values("views", ascending=False).head(10)),
              ("longest on the list", "Longest on the list", stats.sort_values(["days_on_list", "views"], ascending=False).head(10)),
              ("top 1 YouTuber", f"#1 YouTuber{': ' + channel if channel else ''}", stats[stats["channel_title"] == channel].sort_values("views", ascending=False) if channel else stats.head(0))]
    by_id = summ.set_index("video_id")
    out = []
    for key, label, g in groups:
        videos = []
        for _, r in g.iterrows():
            if r["video_id"] not in by_id.index:
                continue
            sm = by_id.loc[r["video_id"]]
            videos.append(dict(title=r["title"], channel=r["channel_title"], views=int(r["views"]), likes=None if pd.isna(r["likes"]) else int(r["likes"]), days=int(r["days_on_list"]),
                               category=_t(r["category_name"]), tone=_t(sm["tone"]), themes=bullets(sm["themes"]), summary=_t(sm["summary"])))
        d = _row(direction, "group", key)
        out.append(dict(key=key, label=label, videos=videos, total=len(g),
                        direction=None if d is None else dict(positive=int(d["positive"]), mixed=int(d["mixed"]), negative=int(d["negative"]), summarised=int(d["summarised"]), vader=d["mean_vader"])))
    return out


def rank_text():
    corr = load("sentiment_days_on_list_correlation")
    out = []
    for _, r in corr.iterrows():
        what = "Days on the list" if r["measure"] == "days_on_list" else "Best rank reached"
        link = bool(r["clear_relation"])
        if r["measure"] == "best_rank" and link:
            meaning = "videos that reached a better position (closer to #1) tend to have somewhat more positive comments" if r["spearman_with_xlmr_mean"] < 0 else "videos that reached a better position tend to have somewhat more negative comments"
        elif link:
            meaning = "videos that stay longer tend to have more positive comments" if r["spearman_with_xlmr_mean"] > 0 else "videos that stay longer tend to have more negative comments"
        else:
            meaning = "no clear link"
        out.append(f"{what}: Spearman {r['spearman_with_xlmr_mean']:+.2f} (95% interval {r['ci_low']:+.2f} to {r['ci_high']:+.2f}), {meaning}.")
    return out


@bp.app_template_filter("signed")
def _signed(x):
    try:
        return f"{float(x):+.3f}"
    except (TypeError, ValueError):
        return x


@bp.app_template_filter("thousands")
def _thousands(x):
    try:
        return f"{int(x):,}"
    except (TypeError, ValueError):
        return x
