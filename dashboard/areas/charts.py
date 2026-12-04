"""Charts of the Content and Trends areas (Aleksandra's tables: content_*.csv and trends_*.csv in outputs/analysis/).

Same rules as sentiment/charts.py: each function takes the filter values and returns a plotly figure; the pages ask by name.
"""
from __future__ import annotations

from collections import Counter

import pandas as pd
import plotly.graph_objects as go

from common import load
from palette import (CATEGORY_COLORS, COUNTRY_COLORS, COUNTRY_NAMES, FADED, LENGTH_COLORS, RED, REACH_COLORS, SLATE, TREND, category_color, country_color)
from sentiment.charts import base_layout, claim, empty, hatched, need

REGIONS = COUNTRY_NAMES
REGION_COLORS = COUNTRY_COLORS
BUCKETS = [("pct_up_to_1_min", "Up to 1 min"), ("pct_1_to_5_min", "1 to 5 min"), ("pct_5_to_10_min", "5 to 10 min"),
           ("pct_10_to_20_min", "10 to 20 min"), ("pct_20_to_60_min", "20 to 60 min"), ("pct_over_60_min", "Over 60 min")]
BUCKET_COLORS = LENGTH_COLORS
DURATION_ORDER = ["Up to 1 min", "1-5 min", "5-10 min", "10-20 min", "20-60 min", "Over 60 min"]


def _bar(df, x, y, title, color=TREND, height=380, fmt=",.0f", xtitle=None, hover=None, colors=None, small=None):
    """Horizontal bars. small = a True/False per bar: groups with fewer than 30 videos are drawn striped (shown, but marked as a hint)."""
    cols = list(colors) if colors is not None else [color] * len(df)
    marker = hatched(cols, small) if small is not None and any(small) else dict(color=cols)
    fig = go.Figure(go.Bar(x=df[x], y=df[y], orientation="h", marker=marker, text=[f"{v:{fmt}}" for v in df[x]],
                           textposition="outside", cliponaxis=False, customdata=hover, hovertemplate=("%{y}<br>%{x:" + fmt + "}" + ("<br>%{customdata}" if hover is not None else "") + "<extra></extra>")))
    fig.update_yaxes(autorange="reversed")
    top = max([float(v) for v in df[x] if v == v] + [0.0])
    fig.update_xaxes(title=xtitle, range=[0, top * 1.18] if top > 0 else None)   # room for the value labels at the end of the bars
    return base_layout(fig, title, height, legend=False)


def _emphasis(names, highlight, fallback=SLATE[4]):
    """Gray for every bar except the ones the claim is about; those keep their own category colour (a category without one gets a dark slate)."""
    return [CATEGORY_COLORS.get(c, fallback) if c in highlight else FADED for c in names]


def _top_vs_largest(d, name_col, value_col):
    """The category with the highest value and the largest category (most videos) to compare it with; the runner-up if they are the same."""
    top = d.sort_values(value_col, ascending=False).iloc[0]
    big = d.sort_values("videos", ascending=False).iloc[0]
    if big[name_col] == top[name_col]:
        big = d.sort_values(value_col, ascending=False).iloc[1] if len(d) > 1 else top
    return top, big


# ---------------------------------------------------------------- Content
def content_share(p):
    df = load("content_by_category_by_country")
    if (e := need(df, "content_by_category_by_country")) is not None:
        return e
    order = df.groupby("category_name")["category_share_pct"].mean().sort_values().index.tolist()
    fig = go.Figure()
    for r, name in REGIONS.items():
        d = df[df["region"] == r].set_index("category_name").reindex(order)
        fig.add_bar(y=order, x=d["category_share_pct"], name=name, orientation="h", marker_color=REGION_COLORS[r],
                    hovertemplate=name + "<br>%{y}: %{x:.1f}% of its trending videos<extra></extra>")
    fig.update_xaxes(title="Share of the country's trending videos (%)")
    fig.update_layout(barmode="group")
    share = df.groupby("category_name")["category_share_pct"].mean().sort_values(ascending=False)
    title = "Popularity: which categories fill the trending lists"
    if len(share) >= 2:
        title = claim(f"{share.index[0]} fills the largest share of the trending lists: {share.iloc[0]:.0f}% on average across the four markets, ahead of {share.index[1]} ({share.iloc[1]:.0f}%)",
                      "Share of each country's trending videos, by category")
    return base_layout(fig, title, 560)


def content_reach_engagement(p):
    df = load("content_by_category")
    if (e := need(df, "content_by_category")) is not None:
        return e
    df = df.dropna(subset=["avg_views", "avg_engagement_rate"])
    fig = go.Figure()
    for _, r in df.iterrows():
        color = category_color(r["category_name"])
        label = r["category_name"] if r["videos"] >= 30 else ""   # name the categories with enough videos; the small ones are in the hover
        fig.add_scatter(x=[r["avg_views"]], y=[r["avg_engagement_rate"] * 100], mode="markers+text", name=r["category_name"], text=[label], textposition="bottom center" if r["category_name"] == "Gaming" else "top center", textfont=dict(size=13, color="#1f2328"), cliponaxis=False,
                        marker=dict(size=float(min(max(r["videos"] ** 0.5 * 3, 10), 60)), color=color, opacity=0.85, line=dict(width=2, color="white")),
                        hovertemplate=r["category_name"] + "<br>Average views %{x:,.0f}<br>Engagement %{y:.2f}%<br>" + f"{int(r['videos'])} videos<extra></extra>")
    fig.update_xaxes(title="Average views (reach)", rangemode="tozero")
    fig.update_yaxes(title="Average engagement rate (%)", rangemode="tozero")
    big = df[df["videos"] >= 30] if (df["videos"] >= 30).sum() >= 2 else df   # rankings use categories with at least 30 videos
    a, b = big.loc[big["avg_views"].idxmax(), "category_name"], big.loc[big["avg_engagement_rate"].idxmax(), "category_name"]
    text = f"{a} leads on both average views and engagement rate" if a == b else f"{a} has the highest average views, {b} the highest engagement rate"
    out = base_layout(fig, claim(text, "Reach vs. engagement, core markets (bubble size = videos; named = at least 30 videos)"), 520, legend=False)
    out.update_xaxes(range=[0, float(df["avg_views"].max()) * 1.12])
    return out


def category_views(p):
    df = load("content_by_category")
    if (e := need(df, "content_by_category")) is not None:
        return e
    d = df.sort_values("avg_views", ascending=False)
    ranked = d[d["videos"] >= 30] if (d["videos"] >= 30).sum() >= 2 else d   # claims use categories with at least 30 videos
    top, big = _top_vs_largest(ranked, "category_name", "avg_views")
    title = claim(f"{top['category_name']} has the highest average views: {top['avg_views']:,.0f}, vs {big['avg_views']:,.0f} for {big['category_name']}", "Average views by category, core markets (striped: fewer than 30 videos)")
    return _bar(d, "avg_views", "category_name", title, height=480, xtitle="Average views",
                hover=[f"{int(v):,} videos" for v in d["videos"]], colors=_emphasis(d["category_name"], {top["category_name"], big["category_name"]}), small=(d["videos"] < 30).tolist())


def category_engagement(p):
    df = load("content_by_category_by_country")
    if (e := need(df, "content_by_category_by_country")) is not None:
        return e
    fig = go.Figure()
    for cat in ("Music", "Entertainment", "Gaming"):
        d = df[df["category_name"] == cat].set_index("region").reindex(list(REGIONS))
        fig.add_bar(x=[REGIONS[r] for r in REGIONS], y=d["avg_engagement_rate"] * 100, name=cat, marker_color=category_color(cat),
                    customdata=d[["videos"]], hovertemplate=cat + "<br>%{x}: %{y:.2f}%<br>%{customdata[0]} videos<extra></extra>")
    fig.update_yaxes(title="Average engagement rate (%)", rangemode="tozero")
    fig.update_layout(barmode="group")
    wide = df[df["category_name"].isin(["Music", "Entertainment", "Gaming"])].pivot_table(index="region", columns="category_name", values="avg_engagement_rate").reindex(list(REGIONS)).dropna(how="all")
    title = "Category engagement across the core markets"
    if len(wide):
        wins = Counter(wide.idxmax(axis=1))
        best, k = wins.most_common(1)[0]
        title = claim(f"{best} has the highest engagement rate in {k} of {len(wide)} core markets", "Music, Entertainment and Gaming compared")
    return base_layout(fig, title, 420)


def content_leaders(p):
    df = load("content_category_leaders_all_countries")
    if (e := need(df, "content_category_leaders_all_countries")) is not None:
        return e
    measures = (("most_popular", "Most popular"), ("highest_reach", "Highest reach"), ("highest_engagement", "Highest engagement"))
    cats = sorted(set().union(*[set(df[c].dropna()) for c, _ in measures]), key=lambda c: -sum((df[col] == c).sum() for col, _ in measures))
    fig = go.Figure()
    for cat in cats:
        fig.add_bar(x=[label for _, label in measures], y=[int((df[col] == cat).sum()) for col, _ in measures], name=cat, marker_color=category_color(cat),
                    hovertemplate=cat + "<br>%{x}: leads in %{y} countries<extra></extra>")
    fig.update_yaxes(title=f"Countries (of {len(df)})")
    fig.update_layout(barmode="stack")
    pop = df["most_popular"].mode()
    title = "Which category leads, by country"
    if len(pop):
        c = pop.iloc[0]
        title = claim(f"{c} is the most popular category in {int((df['most_popular'] == c).sum())} of {len(df)} countries, but leads on engagement in {int((df['highest_engagement'] == c).sum())}",
                      "Which category leads, by country")
    return base_layout(fig, title, 420)


def content_country_views(p):
    df = load("content_by_category_all_countries")
    if (e := need(df, "content_by_category_all_countries")) is not None:
        return e
    cat = p.get("category") or "Music"
    d = df[df["category_name"] == cat].sort_values("avg_views", ascending=False).head(15)
    if d.empty:
        return empty(f"No countries with {cat} videos.")
    enough = d[d["videos"] >= 30]
    sub = f"{cat}: average views by country (top 15; striped = fewer than 30 videos)"
    if len(enough):   # the claim names the best country among those with enough videos
        t = enough.iloc[0]
        text = f"{cat}: {t['region']} has the highest average views among countries with enough videos ({t['avg_views']:,.0f}, from {int(t['videos']):,} videos)"
        if d.iloc[0]["region"] != t["region"]:
            text += f"; {d.iloc[0]['region']} is higher from only {int(d.iloc[0]['videos'])} video{'s' if int(d.iloc[0]['videos']) != 1 else ''}"
    else:
        text = f"{cat}: no country has 30 videos; {d.iloc[0]['region']} is highest ({d.iloc[0]['avg_views']:,.0f}, from {int(d.iloc[0]['videos'])} video{'s' if int(d.iloc[0]['videos']) != 1 else ''}, a hint only)"
    return _bar(d, "avg_views", "region", claim(text, sub), height=420, xtitle="Average views",
                hover=[f"{v} videos" for v in d["videos"]], colors=[country_color(r) for r in d["region"]], small=(d["videos"] < 30).tolist())


# ---------------------------------------------------------------- Format
def format_engagement(p):
    df = load("trends_engagement_by_country_length")
    if (e := need(df, "trends_engagement_by_country_length")) is not None:
        return e
    col = p.get("metric") or "median_engagement_pct"
    label = "Median engagement (%)" if col.startswith("median") else "Average engagement (%)"
    fig = go.Figure()
    for r, name in REGIONS.items():
        d = df[df["region"] == r].set_index("duration_group").reindex(DURATION_ORDER)
        small = (d["videos"].fillna(0) < 30).tolist()
        fig.add_bar(x=DURATION_ORDER, y=d[col], name=name, marker=hatched([REGION_COLORS[r]] * len(d), small) if any(small) else dict(color=REGION_COLORS[r]),
                    customdata=d[["videos"]], hovertemplate=name + "<br>%{x}: %{y:.2f}%<br>%{customdata[0]} videos<extra></extra>")
    fig.update_yaxes(title=label, rangemode="tozero")
    fig.update_layout(barmode="group")
    wide = df[df["duration_group"].isin(DURATION_ORDER) & (df["videos"] >= 30)].pivot_table(index="region", columns="duration_group", values=col).reindex(index=list(REGIONS))   # not the "All durations" row, only groups with enough videos
    title = "Engagement by video length"
    if wide.notna().any().any():
        best, k = Counter(wide.dropna(how="all").idxmax(axis=1)).most_common(1)[0]
        title = claim(f"{best} videos have the highest {label.lower().replace(' (%)', '')} in {k} of {len(wide.dropna(how='all'))} core markets", "Engagement by video length (striped: fewer than 30 videos)")
    return base_layout(fig, title, 420)


def format_duration_mix(p):
    df = load("trends_video_duration_by_country")
    if (e := need(df, "trends_video_duration_by_country")) is not None:
        return e
    fig = go.Figure()
    for (col, name), color in zip(BUCKETS, BUCKET_COLORS):
        fig.add_bar(y=[REGIONS.get(r, r) for r in df["region"]], x=df[col], name=name, orientation="h", marker_color=color,
                    hovertemplate="%{y}<br>" + name + ": %{x:.1f}% of videos<extra></extra>")
    fig.update_layout(barmode="stack")
    fig.update_xaxes(title="Share of trending videos (%)", range=[0, 100])
    fig.update_yaxes(autorange="reversed")
    means = {name: df[col].mean() for col, name in BUCKETS if col in df}
    top = max(means, key=means.get)
    return base_layout(fig, claim(f"{top} videos are the largest group: {means[top]:.0f}% of trending videos on average across the markets", "How long are the trending videos?"), 360)


# ---------------------------------------------------------------- Trends: timing
def days_by_country(p):
    df = load("trends_days_on_list_by_country_all_countries")
    if (e := need(df, "trends_days_on_list_by_country_all_countries")) is not None:
        return e
    d = df.sort_values("avg_days_listed", ascending=False)
    colors = [REGION_COLORS.get(r, FADED) if r in REGIONS else FADED for r in d["region"]]
    core = d[d["region"].isin(list(REGIONS))]
    text = f"Videos stay longest on the list in {d.iloc[0]['region']} ({d.iloc[0]['avg_days_listed']:.1f} days on average)"
    if len(core) and d.iloc[0]["region"] not in REGIONS:   # all countries are counted on the same shared days, so they can be ranked together
        text += f"; among the four core markets, {core.iloc[0]['region']} leads ({core.iloc[0]['avg_days_listed']:.1f})"
    days = int(d["collection_days"].max()) if "collection_days" in d else None
    sub = "Average days a video stays on the list, by country" + (f" (all countries on the same {days} days)" if days else "")
    return _bar(d, "avg_days_listed", "region", claim(text, sub), height=700, fmt=".1f", xtitle="Average days listed",
                hover=[f"{v:,} videos · {s:.0f}% on the list one day only" for v, s in zip(d["videos"], d["pct_listed_one_day"])], colors=colors)


def rank_refresh(p):
    df = load("trends_rank_movements_by_country")
    if (e := need(df, "trends_rank_movements_by_country")) is not None:
        return e
    col = p.get("metric") or "new_entrant_pct"
    label = {"new_entrant_pct": "New entrants (% of the day's list)", "avg_absolute_rank_change": "Average rank change (places)", "pct_moving_down": "Videos moving down (%)"}[col]
    d = df.sort_values(col, ascending=False)
    colors = [REGION_COLORS.get(r, FADED) for r in d["region"]]
    d = d.assign(name=[REGIONS.get(r, r) for r in d["region"]])
    short = {"new_entrant_pct": "share of new entrants", "avg_absolute_rank_change": "average rank change", "pct_moving_down": "share of videos moving down"}[col]
    unit = " places" if col == "avg_absolute_rank_change" else "%"
    return _bar(d, col, "name", claim(f"{d.iloc[0]['name']} has the highest {short}: {d.iloc[0][col]:.1f}{unit}", f"How fast each market refreshes: {label.lower()}"), height=320, fmt=".1f", xtitle=label, colors=colors)


def rank_volatility(p):
    df = load("trends_rank_movements_by_country")
    if (e := need(df, "trends_rank_movements_by_country")) is not None:
        return e
    d = df.set_index("region").reindex(list(REGIONS)).dropna(subset=["avg_absolute_rank_change"]).sort_values("avg_absolute_rank_change", ascending=False)   # biggest change first
    fig = go.Figure()
    fig.add_bar(x=[REGIONS[r] for r in d.index], y=d["avg_absolute_rank_change"], name="Average absolute change", marker_color=RED[3],
                hovertemplate="%{x}<br>Average absolute change: %{y:.1f} places<extra></extra>")
    fig.add_bar(x=[REGIONS[r] for r in d.index], y=d["avg_signed_rank_change"], name="Average signed change", marker_color=RED[1],
                hovertemplate="%{x}<br>Average signed change: %{y:+.1f} places (negative = moving down the list)<extra></extra>")
    fig.add_hline(y=0, line_color="#5b636e", line_width=1.5)
    fig.update_yaxes(title="Average rank positions")
    fig.update_layout(barmode="group")
    big = d["avg_absolute_rank_change"].idxmax()
    return base_layout(fig, claim(f"Rankings move most in {REGIONS[big]}: {d.loc[big, 'avg_absolute_rank_change']:.1f} places a day on average", "Ranking volatility and direction across the core markets"), 420)


def daily_refresh(p):
    df = load("trends_daily_rank_movements")
    if (e := need(df, "trends_daily_rank_movements")) is not None:
        return e
    fig = go.Figure()
    for r, name in REGIONS.items():
        d = df[df["region"] == r].sort_values("extraction_date")
        fig.add_scatter(x=d["extraction_date"], y=d["new_entrant_pct"], name=name, mode="lines+markers", line=dict(color=REGION_COLORS[r], width=3), marker=dict(size=7),
                        hovertemplate=name + "<br>%{x}: %{y:.0f}% new entrants<extra></extra>")
    fig.update_yaxes(title="New entrants (% of the day's list)", rangemode="tozero")
    avg = df[df["region"].isin(list(REGIONS))].groupby("region")["new_entrant_pct"].mean()
    title = "New entrants per day"
    if len(avg):
        title = claim(f"{REGIONS[avg.idxmax()]} has the highest daily share of new entrants ({avg.max():.0f}% on average)", "New entrants per day")
    return base_layout(fig, title, 400)


# ---------------------------------------------------------------- Trends: signals
def emerging_keywords(p):
    df = load("trends_emerging_keywords")
    if (e := need(df, "trends_emerging_keywords")) is not None:
        return e
    kind = p.get("kind") or "Growing"
    d = df[df["trend_type"] == kind]
    d = d.sort_values("growth_percentage_points", ascending=(kind != "Growing")).head(15)
    if d.empty:
        return empty(f"No {kind.lower()} keywords.")
    d = d.sort_values("growth_percentage_points", ascending=(kind == "Growing")).iloc[::-1] if False else d
    t = d.iloc[0]
    verb = "gained" if kind == "Growing" else "lost"
    accent = RED[3] if kind == "Growing" else SLATE[4]
    return _bar(d, "growth_percentage_points", "keyword",
                claim(f"“{t['keyword']}” {verb} the most share of trending titles: {t['growth_percentage_points']:+.2f} points ({t['early_prevalence_pct']:.1f}% early to {t['late_prevalence_pct']:.1f}% late)",
                      f"{kind} keywords: change in share of trending titles"), height=520, fmt="+.2f",
                xtitle="Change in prevalence, early to late period (percentage points)",
                hover=[f"{a:.1f}% early, {b:.1f}% late" for a, b in zip(d["early_prevalence_pct"], d["late_prevalence_pct"])],
                colors=[accent if i == 0 else FADED for i in range(len(d))])


def keyword_heatmap(p):
    df = load("trends_daily_keyword_trends")
    if (e := need(df, "trends_daily_keyword_trends")) is not None:
        return e
    m = df.pivot_table(index="keyword", columns="extraction_date", values="prevalence_pct")
    m = m.loc[m.max(axis=1).sort_values(ascending=False).index]
    fig = go.Figure(go.Heatmap(z=m.values, x=list(m.columns), y=list(m.index), colorscale=[[0, "#fff5f6"], [0.5, "#f59aa9"], [1, "#a8001f"]],
                               colorbar=dict(title="% of titles"), hovertemplate="%{y}<br>%{x}: %{z:.1f}% of the day's titles<extra></extra>"))
    fig.update_yaxes(autorange="reversed")
    fig.update_xaxes(title="Collection date")
    peak = m.max(axis=1)
    return base_layout(fig, claim(f"“{peak.index[0]}” reaches the highest share of a day's titles: {peak.iloc[0]:.1f}%", "Emerging keyword trends across the core markets"), 520, legend=False)


def keyword_daily(p):
    df = load("trends_daily_keyword_trends")
    if (e := need(df, "trends_daily_keyword_trends")) is not None:
        return e
    kws = sorted(df["keyword"].unique())
    kw = p.get("keyword") if p.get("keyword") in kws else kws[0]
    d = df[df["keyword"] == kw].sort_values("extraction_date")
    fig = go.Figure(go.Scatter(x=d["extraction_date"], y=d["prevalence_pct"], mode="lines+markers", line=dict(color=TREND, width=3), marker=dict(size=8),
                               customdata=d[["keyword_videos", "total_videos"]],
                               hovertemplate="%{x}<br>%{y:.1f}% of titles<br>%{customdata[0]} of %{customdata[1]} videos<extra></extra>"))
    fig.update_yaxes(title="Share of the day's trending videos (%)", rangemode="tozero")
    top = d.loc[d["prevalence_pct"].idxmax()]
    return base_layout(fig, claim(f"“{kw}” peaks on {top['extraction_date']} at {top['prevalence_pct']:.1f}% of the day's titles", f"Keyword \"{kw}\" day by day"), 380, legend=False)


# ---------------------------------------------------------------- Trends: reach
def overlap(p):
    df = load("trends_cross_country_video_overlap")
    if (e := need(df, "trends_cross_country_video_overlap")) is not None:
        return e
    names = ["1 market" if c == 1 else f"{c} markets" for c in df["countries"]]
    fig = go.Figure(go.Pie(labels=names, values=df["videos"], hole=0.5, sort=False, marker=dict(colors=[RED[3] if v == df["videos"].max() else FADED for v in df["videos"]], line=dict(color="white", width=2)),
                           textinfo="label+percent", hovertemplate="%{label}<br>%{value:,} videos (%{percent})<extra></extra>"))
    one = df.loc[df["countries"] == 1, "videos"].sum() / df["videos"].sum()
    return base_layout(fig, claim(f"{one:.0%} of trending videos appear in only one of the four core markets", "Video overlap across the four core markets"), 420, legend=False)


def international_reach(p):
    df = load("trends_cross_country_video_overlap_all_countries")
    if (e := need(df, "trends_cross_country_video_overlap_all_countries")) is not None:
        return e
    d = df.sort_values("countries")
    n = int(d["countries"].max())
    kind = ["Single market" if c == 1 else ("All markets" if c >= n else "Multiple markets") for c in d["countries"]]
    fig = go.Figure()
    for k, color in (("Single market", REACH_COLORS["Single market"]), ("Multiple markets", REACH_COLORS["Multiple markets"]), ("All markets", REACH_COLORS["All core markets"])):
        m = [x == k for x in kind]
        if any(m):
            fig.add_bar(x=d["countries"][m].astype(str), y=d["videos"][m], name=k, marker_color=color,
                        hovertemplate="Trended in %{x} countries<br>%{y:,} videos<extra></extra>")
    fig.update_yaxes(type="log", title="Unique videos (log scale)")
    fig.update_xaxes(title="Number of countries", type="category")
    one = d.loc[d["countries"] == 1, "videos"].sum() / d["videos"].sum()
    top = int(d.loc[d["countries"] == n, "videos"].sum())
    return base_layout(fig, claim(f"{one:.0%} of unique videos trended in only one country; {top:,} trended in all {n}", "International reach, all countries (log scale)"), 420)


def creator_reach(p):
    df = load("trends_creator_cross_country_reach")
    if (e := need(df, "trends_creator_cross_country_reach")) is not None:
        return e
    d = df.sort_values(["countries", "all_core_market_videos", "trending_videos"], ascending=False).head(15).sort_values("trending_videos", ascending=False)   # same 15 creators, most trending videos on top
    fig = go.Figure()
    lead = d.loc[d["trending_videos"].idxmax()]
    single = d["reach_type"].nunique() == 1   # one reach type only: light bars, and the leader named in the claim in the darkest red
    for k, color in REACH_COLORS.items():
        m = d["reach_type"] == k
        if m.any():
            x = d[m]
            fig.add_bar(y=x["channel_title"], x=x["trending_videos"], name=k, orientation="h",
                        marker_color=[RED[3] if (single and c == lead["channel_title"]) else (FADED if single else color) for c in x["channel_title"]],
                        customdata=x[["countries", "markets"]], hovertemplate="%{y}<br>%{x} trending videos<br>%{customdata[0]} countries: %{customdata[1]}<extra></extra>")
    fig.update_yaxes(autorange="reversed", categoryorder="array", categoryarray=list(d["channel_title"]))
    fig.update_xaxes(title="Number of trending videos")
    fig.update_layout(barmode="stack")
    k = int((d["reach_type"] == "All core markets").sum())
    lead = d.loc[d["trending_videos"].idxmax()]
    text = (f"All {k} creators shown trended in all four core markets; {lead['channel_title']} has the most trending videos ({int(lead['trending_videos'])})"
            if k == len(d) else f"{k} of the top {len(d)} creators trended in all four core markets")
    return base_layout(fig, claim(text, "Top 15 creators by consistent cross-market presence"), 540, legend=not single)


# ---------------------------------------------------------------- Trends: longevity
def days_by_category(p):
    df = load("trends_days_on_list_by_category")
    if (e := need(df, "trends_days_on_list_by_category")) is not None:
        return e
    d = df[df["videos"] >= 10].sort_values("avg_days_listed", ascending=False)
    ranked = d[d["videos"] >= 30] if (d["videos"] >= 30).sum() >= 2 else d   # claims use categories with at least 30 videos
    top, big = _top_vs_largest(ranked, "category_name", "avg_days_listed")
    title = claim(f"{top['category_name']} videos stay on the list longest: {top['avg_days_listed']:.2f} days on average vs {big['avg_days_listed']:.2f} for {big['category_name']}",
                  "Average days on the list by category (categories with at least 10 videos; striped: fewer than 30)")
    return _bar(d, "avg_days_listed", "category_name", title, height=420, fmt=".2f",
                xtitle="Average days listed", hover=[f"{v:,} videos · {s:.1f}% stay 7+ days" for v, s in zip(d["videos"], d["pct_listed_7plus_days"])],
                colors=_emphasis(d["category_name"], {top["category_name"], big["category_name"]}), small=(d["videos"] < 30).tolist())


def days_by_length(p):
    df = load("trends_days_on_list_by_length")
    if (e := need(df, "trends_days_on_list_by_length")) is not None:
        return e
    d = df.sort_values("avg_days_listed", ascending=False)
    top, low = d.iloc[0], d.iloc[-1]
    return _bar(d, "avg_days_listed", "video_length", claim(f"{top['video_length']} videos stay longest on the list: {top['avg_days_listed']:.2f} days vs {low['avg_days_listed']:.2f} for {low['video_length']}", "Average days on the list by video length"),
                height=340, fmt=".2f", xtitle="Average days listed",
                hover=[f"{v:,} videos · {s:.1f}% stay 7+ days" for v, s in zip(d["videos"], d["pct_listed_7plus_days"])], colors=[RED[3] if i == 0 else FADED for i in range(len(d))])


def days_by_creator(p):
    df = load("trends_days_on_list_by_creator")
    if (e := need(df, "trends_days_on_list_by_creator")) is not None:
        return e
    d = df[df["videos"] >= 3].sort_values("avg_days_listed", ascending=False).head(15)
    return _bar(d, "avg_days_listed", "channel_title", claim(f"{d.iloc[0]['channel_title']} keeps videos on the list longest: {d.iloc[0]['avg_days_listed']:.1f} days on average",
                                                              "Creators whose videos stay longest (3+ videos, top 15)"), height=520, fmt=".1f", xtitle="Average days listed",
                hover=[f"{v} videos · longest {m} days" for v, m in zip(d["videos"], d["max_days_listed"])], colors=[RED[3] if i == 0 else FADED for i in range(len(d))])


CHARTS = {f.__name__: f for f in (
    content_share, content_reach_engagement, category_views, category_engagement, content_leaders, content_country_views, format_engagement, format_duration_mix,
    days_by_country, rank_refresh, rank_volatility, daily_refresh, emerging_keywords, keyword_heatmap, keyword_daily, overlap, international_reach, creator_reach,
    days_by_category, days_by_length, days_by_creator)}
