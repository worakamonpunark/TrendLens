"""Every chart of the sentiment dashboard. Each function takes the filter values (a dict of strings) and returns a plotly figure.

The pages ask for a chart by name (/sentiment/api/chart/<name>?metric=...), so a filter change draws the chart again
without reloading the page. Charts read the tables that cell 7.7 of insight.ipynb saved in outputs/analysis/.
"""
from __future__ import annotations

import textwrap

import numpy as np
import pandas as pd
import plotly.graph_objects as go

from common import load

# Colours (checked for colour-blind separation; every group is also named in the legend and in the hover text)
from palette import CATEGORY_COLORS, CONTROL, FADED, LENGTH_COLORS, NEG, NEU, POS, RED, TREND, category_color  # noqa: E402,F401  (one colour per meaning)

INK, MUTED, GRID = "#1f2328", "#5b636e", "#eceff3"

YES_NO = {"yes": "About GTA 6", "no": "Not about GTA 6"}
METRICS = {   # label shown to the user -> (trending column, control column, difference label)
    "mean": ("xlmr_trending", "xlmr_control", "Average score (-1 negative to +1 positive)"),
    "negative": ("xlmr_negative_trending", "xlmr_negative_control", "Share of negative comments"),
}


def base_layout(fig: go.Figure, title: str | None = None, height: int = 380, legend: bool = True) -> go.Figure:
    """One look for every chart: larger text, soft grid, legend above the plot, white hover card."""
    extra = 24 * title.count("<br>") if title else 0   # room for a claim title that wraps onto more lines
    fig.update_layout(
        template="plotly_white", height=int(height * 1.12) + extra,
        title=dict(text=f"<b>{title}</b>", x=0, xanchor="left", y=0.98, yref="container", yanchor="top", pad=dict(t=12), font=dict(size=17, color=INK)) if title else None,
        margin=dict(l=12, r=24, t=((112 if legend else 62) + extra) if title else (50 if legend else 24), b=14),
        font=dict(family="Inter, Segoe UI, system-ui, sans-serif", size=14, color=INK),
        legend=dict(orientation="h", yanchor="bottom", y=1.0, x=0, traceorder="normal", font=dict(size=14), itemsizing="constant"), showlegend=legend,
        hoverlabel=dict(font_size=14, bgcolor="#202124", bordercolor="#202124", font_color="white"), bargap=0.32, bargroupgap=0.06,
        plot_bgcolor="white", paper_bgcolor="white", uniformtext=dict(minsize=12, mode="hide"))
    axis = dict(gridcolor=GRID, zerolinecolor="#aab1bb", automargin=True, tickfont=dict(size=13, color=INK),
                title_font=dict(size=13, color=MUTED), linecolor="#d9dde3", ticks="outside", tickcolor="#d9dde3")
    fig.update_xaxes(**axis)
    fig.update_yaxes(**axis)
    return fig


def empty(message: str, height: int = 240) -> go.Figure:
    fig = go.Figure()
    fig.add_annotation(text=message, showarrow=False, font=dict(size=14, color=MUTED), x=0.5, y=0.5, xref="paper", yref="paper")
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False)
    return base_layout(fig, height=height, legend=False)


def claim(text: str, sub: str | None = None, width: int = 62) -> str:
    """A claim title: one sentence that says what to see, built from the numbers in the table (never typed by hand).
    The optional sub line names the measure and the scope in small, normal-weight text. Wording stays 'associated with',
    never 'because'."""
    text = str(text)
    lines = "<br>".join(textwrap.wrap(text[:1].upper() + text[1:], width, break_on_hyphens=False))
    if sub:
        lines += f'</b><br><span style="font-size:13px;font-weight:normal;color:{MUTED}">{sub}</span><b>'
    return lines


def rank_colors(values, top=3):
    """Top-3 red gradient (darkest = largest), everything else grey. Equal values get the same shade, and a tie that crosses the top-3 line
    stays grey for all of its members (so nothing is picked arbitrarily)."""
    values = np.asarray(values, dtype=float)
    cols = [FADED] * len(values)
    if len(values) == 0:
        return cols
    ordered = np.sort(values)[::-1]
    cutoff = ordered[top] if len(ordered) > top else -np.inf   # value of the first bar outside the top 3
    shades = sorted({v for v in values if v > cutoff}, reverse=True)[:top]
    for i, v in enumerate(values):
        if v in shades:
            cols[i] = (RED[3], RED[1], RED[0])[shades.index(v)]
    return cols


def hatched(colors, small):
    """Bar marker where groups with fewer than 30 videos are drawn with diagonal stripes (shown, but marked as a hint)."""
    colors, small = list(colors), [bool(x) for x in small]
    return dict(color=colors, line=dict(color=colors, width=[1.5 if x else 0 for x in small]),
                pattern=dict(shape=["/" if x else "" for x in small], fgcolor=colors, bgcolor="white", size=7, solidity=0.35))


def legend_swatch(fig, name, color):
    """A solid legend entry for a series whose bars are grey or striped."""
    fig.add_trace(go.Scatter(x=[None], y=[None], mode="markers", name=name, marker=dict(symbol="square", size=12, color=color), hoverinfo="skip"))


def need(df: pd.DataFrame, table: str):
    return empty(f"The table {table}.csv is not in outputs/analysis yet. Run cell 7.7 of insight.ipynb.") if df.empty else None


# ---------------------------------------------------------------- trending vs control
def difference_overview(p):
    df = load("sentiment_trending_vs_control_xlmr_difference")
    if (e := need(df, "sentiment_trending_vs_control_xlmr_difference")) is not None:
        return e
    labels = {"xlmr_mean": "Average score (XLM-R)", "xlmr_positive": "Share positive (XLM-R)", "xlmr_negative": "Share negative (XLM-R)",
              "vader_mean": "Average score (VADER)", "vader_positive": "Share positive (VADER)", "vader_negative": "Share negative (VADER)"}
    df["label"] = df["metric"].map(labels).fillna(df["metric"])
    df = df.iloc[::-1]
    colors = [TREND if clear else FADED for clear in df["clear_difference"]]
    fig = go.Figure(go.Scatter(
        x=df["trending_minus_control"], y=df["label"], mode="markers", marker=dict(size=15, color=colors, line=dict(width=2, color="white")),
        error_x=dict(type="data", symmetric=False, array=df["ci_high"] - df["trending_minus_control"],
                     arrayminus=df["trending_minus_control"] - df["ci_low"], color="#8a919b", thickness=2.5, width=0),
        customdata=np.c_[df["ci_low"], df["ci_high"], np.where(df["clear_difference"], "clear difference", "no clear difference")],
        hovertemplate="%{y}<br>Trending minus control: %{x:+.3f}<br>95% interval %{customdata[0]:+.3f} to %{customdata[1]:+.3f}<br>%{customdata[2]}<extra></extra>"))
    fig.add_vline(x=0, line_color="#5b636e", line_width=1.5, line_dash="dot")
    fig.update_xaxes(title="Trending minus control, with 95% interval")
    k, n = int(df["clear_difference"].sum()), len(df)
    return base_layout(fig, claim(f"Trending and control differ clearly on {k} of {n} sentiment measures",
                                  "Dot = trending minus control; coloured = clear difference, grey = no clear difference"), 330, legend=False)


def matched_pairs(p):
    df = load("sentiment_matched_pairs_trending_vs_control")
    if (e := need(df, "sentiment_matched_pairs_trending_vs_control")) is not None:
        return e
    if "mean_difference" not in df.columns:
        return empty("sentiment_matched_pairs_trending_vs_control.csv does not hold the matched-pairs table. Run cell 7.6g, then 7.7.")
    names = {"xlmr": "XLM-RoBERTa", "vader": "VADER"}
    df["label"] = df["method"].map(names).fillna(df["method"])
    df = df.iloc[::-1]
    colors = [TREND if clear else FADED for clear in df["clear_difference"]]
    fig = go.Figure(go.Scatter(
        x=df["mean_difference"], y=df["label"], mode="markers", marker=dict(size=16, color=colors, line=dict(width=2, color="white")),
        error_x=dict(type="data", symmetric=False, array=df["ci_high"] - df["mean_difference"],
                     arrayminus=df["mean_difference"] - df["ci_low"], color="#8a919b", thickness=2.5, width=0),
        customdata=np.c_[df["pairs"], df["share_pairs_trending_more_positive"] * 100, df["ci_low"], df["ci_high"]],
        hovertemplate="%{y}<br>Trending minus its own control: %{x:+.3f}<br>95% interval %{customdata[2]:+.3f} to %{customdata[3]:+.3f}"
                      "<br>%{customdata[0]:,.0f} pairs, trending more positive in %{customdata[1]:.0f}% of them<extra></extra>"))
    fig.add_vline(x=0, line_color="#5b636e", line_width=1.5, line_dash="dot")
    fig.update_xaxes(title="Trending minus its own control video (average score)")
    title = "Matched pairs: each trending video against its own control"
    x = df[df["method"] == "xlmr"]
    if not x.empty:
        v, clear = float(x["mean_difference"].iloc[0]), bool(x["clear_difference"].iloc[0])
        title = claim(f"Against its own control video, a trending video's comments score {abs(v):.2f} {'higher' if v > 0 else 'lower'} on average (XLM-R)"
                      + ("" if clear else ", not a clear difference"), "Matched pairs: each trending video against its own control")
    return base_layout(fig, title, 260, legend=False)


def gemini_shares(p):
    df = load("sentiment_gemini_shares_random_sample")
    if (e := need(df, "sentiment_gemini_shares_random_sample")) is not None:
        return e
    df = df[df["group"].isin(["trending", "control"])].copy()
    df["name"] = df["group"].str.capitalize() + " (" + df["comments"].astype(int).astype(str) + " comments)"
    fig = go.Figure()
    for col, name, color in (("gemini_positive", "Positive", POS), ("gemini_neutral", "Neutral", NEU), ("gemini_negative", "Negative", NEG)):
        fig.add_bar(y=df["name"], x=df[col], name=name, orientation="h", marker_color=color,
                    text=[f"{v * 100:.0f}%" for v in df[col]], textposition="inside", insidetextanchor="middle",
                    textfont=dict(size=14, color="white" if color != NEU else INK),
                    hovertemplate="%{y}<br>" + name + ": %{x:.1%}<extra></extra>")
    fig.update_layout(barmode="stack")
    fig.update_xaxes(tickformat=".0%", range=[0, 1])
    t, c = df[df["group"] == "trending"]["gemini_negative"], df[df["group"] == "control"]["gemini_negative"]
    title = "How Gemini reads 500 random comments"
    if len(t) and len(c):
        title = claim(f"Gemini reads {t.iloc[0] * 100:.0f}% of trending and {c.iloc[0] * 100:.0f}% of control comments as negative", "How Gemini reads 500 random comments")
    return base_layout(fig, title, 270)


def by_country(p):
    df = load("sentiment_trending_vs_control_xlmr_by_country")
    if (e := need(df, "sentiment_trending_vs_control_xlmr_by_country")) is not None:
        return e
    metric = p.get("metric", "xlmr_mean")
    names = {"xlmr_mean": "Average score (XLM-R)", "xlmr_negative": "Share negative (XLM-R)",
             "xlmr_positive": "Share positive (XLM-R)", "vader_mean": "Average score (VADER)"}
    metric = metric if metric in names else "xlmr_mean"
    fig = go.Figure()
    for source, color in (("trending", TREND), ("control", CONTROL)):
        d = df[df["source"] == source]
        small = d["videos"] < 30
        fig.add_bar(x=d["country"], y=d[metric], name=source.capitalize(), marker=hatched([color] * len(d), small), showlegend=False,
                    text=[f"{v:.0%}" if "mean" not in metric else f"{v:+.2f}" for v in d[metric]], textposition="outside", textfont=dict(size=13, color=INK), cliponaxis=False,
                    customdata=np.c_[d["videos"], np.where(small, "(fewer than 30 videos: a hint only)", "")],
                    hovertemplate="%{x} " + source + "<br>" + names[metric] + ": %{y:.3f}<br>%{customdata[0]} videos %{customdata[1]}<extra></extra>")
        legend_swatch(fig, source.capitalize(), color)
    fig.update_layout(barmode="group")
    fig.update_yaxes(title=names[metric], tickformat=".0%" if "mean" not in metric else None)
    t = df[df["source"] == "trending"].set_index("country")[metric]
    c = df[df["source"] == "control"].set_index("country")[metric]
    both = t.index.intersection(c.index)
    if len(both):
        lower = metric == "xlmr_negative"
        k = int(((t[both] < c[both]) if lower else (t[both] > c[both])).sum())
        phrase = {"xlmr_mean": "a higher average score", "vader_mean": "a higher average score", "xlmr_positive": "a higher share of positive comments",
                  "xlmr_negative": "a lower share of negative comments"}[metric]
        n_small = int((df[df["source"] == "control"]["videos"] < 30).sum())
        note = f"; control has fewer than 30 videos in {n_small} of {len(both)} countries" if n_small else ""
        title = claim(f"Trending videos have {phrase} than control in {k} of {len(both)} countries", f"By country (striped bars: fewer than 30 videos, a hint only{note})")
        fig.update_xaxes(categoryorder="array", categoryarray=list(t.sort_values(ascending=False).index))   # highest trending value first
    else:
        title = "By country (striped bars: fewer than 30 videos, a hint only)"
    return base_layout(fig, title, 360)


def _compare(df, xcol, metric, view, title, height=360, xtitle=None, noun="groups", sort=False, emphasise=False):
    """Trending vs control for any grouping (category, video length ...). view = means or difference."""
    metric = metric if metric in METRICS else "mean"
    tcol, ccol, label = METRICS[metric]
    if sort:   # groups without a natural order (categories): largest first
        df = df.sort_values("xlmr_difference" if view == "difference" else tcol, ascending=False)
    fig = go.Figure()
    enough = df["enough_videos"] if "enough_videos" in df else pd.Series(True, index=df.index)
    if view == "difference":
        d = df.copy()
        d["colors"] = np.where(enough & d["clear_difference"], TREND, FADED)
        fig.add_trace(go.Scatter(
            y=d[xcol], x=d["xlmr_difference"], mode="markers", marker=dict(size=15, color=d["colors"], symbol=np.where(enough, "circle", "circle-open"), line=dict(width=2, color=np.where(enough, "white", "#8a919b"))),
            error_x=dict(type="data", symmetric=False, array=d["ci_high"] - d["xlmr_difference"], arrayminus=d["xlmr_difference"] - d["ci_low"],
                         color="#8a919b", thickness=2.5, width=0),
            customdata=np.c_[d["trending_videos_scored"] if "trending_videos_scored" in d else d["trending_videos"], d["control_videos"], d["ci_low"], d["ci_high"],
                             np.where(d["clear_difference"], "clear difference", "no clear difference")],
            hovertemplate="%{y}<br>Trending minus control: %{x:+.3f}<br>95% interval %{customdata[2]:+.3f} to %{customdata[3]:+.3f}"
                          "<br>%{customdata[0]} trending, %{customdata[1]} control videos<br>%{customdata[4]}<extra></extra>"))
        fig.add_vline(x=0, line_color="#5b636e", line_width=1.5, line_dash="dot")
        fig.update_xaxes(title="Trending minus control (XLM-R score), with 95% interval")
        fig.update_yaxes(autorange="reversed")
        clear = int((enough & d["clear_difference"]).sum())
        return base_layout(fig, claim(f"The difference from control is clear in {clear} of {int(enough.sum())} {noun} with enough videos", title), max(height, 90 + 46 * len(df)), legend=False)
    small = ~enough.to_numpy()
    n_t = df["trending_videos_scored" if "trending_videos_scored" in df else "trending_videos"].to_numpy()
    n_c = df["control_videos"].to_numpy()
    emph = emphasise and metric == "mean" and "clear_difference" in df
    clear_mask = (enough & df["clear_difference"]).to_numpy() if emph else np.ones(len(df), bool)
    for col, name, color, grey, n in ((tcol, "Trending", TREND, "#9aa1ab", n_t), (ccol, "Control", CONTROL, "#cfd3d9", n_c)):
        cols = [color if c else grey for c in clear_mask]
        labels = [(f"{v:.0%}" if metric == "negative" else f"{v:+.2f}") + ((f"  n={k}, hint" if k < 30 else f"  n={k}, other group small") if sm else "") for v, sm, k in zip(df[col], small, n)]
        fig.add_bar(y=df[xcol], x=df[col], name=name, orientation="h", marker=hatched(cols, small), showlegend=False,
                    text=labels, textposition="outside", textfont=dict(size=13, color=INK), cliponaxis=False,
                    customdata=np.c_[n, np.where(small, "(fewer than 30 videos: a hint only)", "")],
                    hovertemplate="%{y} " + name.lower() + "<br>" + label + ": %{x:.3f}<br>%{customdata[0]} videos %{customdata[1]}<extra></extra>")
        legend_swatch(fig, name, color)
    fig.update_layout(barmode="group")
    fig.update_yaxes(autorange="reversed")
    fig.update_xaxes(title=label, tickformat=".0%" if metric == "negative" else None)
    if emph:
        n_enough = int(enough.sum())
        clr = df[enough & df["clear_difference"]]
        if clr.empty:
            text = f"No group of {noun} scores clearly differently from control"
        else:
            parts = ", ".join(f"{r[xcol]} ({r[tcol]:+.2f} vs {r[ccol]:+.2f})" for _, r in clr.iterrows())
            word = "higher" if (clr[tcol] > clr[ccol]).all() else "lower" if (clr[tcol] < clr[ccol]).all() else "differently"
            where = "only at" if len(clr) < n_enough else "at every one of"
            if len(clr) < n_enough:
                text = f"Trending videos score clearly {word} than control {where} {parts}"
            elif n_enough == 1:
                text = f"Only {parts} has enough videos to compare, and trending scores clearly {word} there"
            else:
                text = f"Trending videos score clearly {word} than control in all {n_enough} groups with enough videos"
        out = base_layout(fig, claim(text, f"{title} (striped bars: fewer than 30 videos, a hint only)"), max(height, 90 + 62 * len(df)))
    else:
        ok = df[enough]
        if metric == "negative":
            k, phrase = int((ok[tcol] < ok[ccol]).sum()), "a lower share of negative comments"
        else:
            k, phrase = int((ok[tcol] > ok[ccol]).sum()), "a higher average score"
        out = base_layout(fig, claim(f"Trending videos have {phrase} than control in {k} of {len(ok)} {noun} with enough videos", title), max(height, 90 + 62 * len(df)))
    out.update_layout(uniformtext=dict(mode=False))
    if view != "difference":
        lo_x, hi_x = float(min(df[tcol].min(), df[ccol].min(), 0)), float(max(df[tcol].max(), df[ccol].max(), 0))
        pad = (hi_x - lo_x) * 0.3
        out.update_xaxes(range=[lo_x - (pad if (df[[tcol, ccol]].min().min() < 0) else 0), hi_x + pad])
    return out


def by_category(p):
    df = load("sentiment_trending_vs_control_by_category")
    if (e := need(df, "sentiment_trending_vs_control_by_category")) is not None:
        return e
    return _compare(df, "category_name", p.get("metric", "mean"), p.get("view", "means"), "Top categories: trending vs control (striped bars: fewer than 30 videos, a hint only)", noun="categories", sort=True)


def by_length(p):
    category = p.get("category", "All categories")
    if category in ("", "All categories"):
        df = load("sentiment_trending_vs_control_by_video_length")
        if (e := need(df, "sentiment_trending_vs_control_by_video_length")) is not None:
            return e
        return _compare(df, "video_length", p.get("metric", "mean"), p.get("view", "means"), "By video length", 300, noun="video lengths", emphasise=True)
    df = load("sentiment_trending_vs_control_length_by_category")
    if (e := need(df, "sentiment_trending_vs_control_length_by_category")) is not None:
        return e
    df = df[df["category_name"] == category]
    if df.empty:
        return empty(f"No length table for {category}.")
    return _compare(df, "video_length_3", p.get("metric", "mean"), p.get("view", "means"), f"{category}: by video length", 300, noun="video lengths", emphasise=True)


def comment_length(p):
    df = load("sentiment_by_comment_length_xlmr")
    if (e := need(df, "sentiment_by_comment_length_xlmr")) is not None:
        return e
    metric = "xlmr_negative" if p.get("metric") == "negative" else "xlmr_mean"
    fig = go.Figure()
    for source, color in (("trending", TREND), ("control", CONTROL)):
        d = df[df["source"] == source]
        fig.add_bar(x=d["comment_length"], y=d[metric], name=source.capitalize(), marker_color=color, customdata=d["comments"],
                    text=[f"{v:.0%}" if metric == "xlmr_negative" else f"{v:+.2f}" for v in d[metric]], textposition="outside", textfont=dict(size=13, color=INK), cliponaxis=False,
                    hovertemplate="%{x} characters, " + source + "<br>%{y:.3f}<br>%{customdata:,} comments<extra></extra>")
    fig.update_layout(barmode="group")
    fig.update_xaxes(title="Comment length (characters)")
    fig.update_yaxes(title="Share negative" if metric == "xlmr_negative" else "Average score", tickformat=".0%" if metric == "xlmr_negative" else None)
    d = df[df["source"] == "trending"]
    title = "Comment length"
    if len(d) >= 2:
        a, b = d.iloc[0], d.iloc[-1]
        if metric == "xlmr_negative":
            text = f"{b[metric]:.0%} of the longest comments ({b['comment_length']} characters) are negative vs {a[metric]:.0%} of the shortest ({a['comment_length']})"
        else:
            text = f"The longest comments ({b['comment_length']} characters) score {b[metric]:+.2f} on average vs {a[metric]:+.2f} for the shortest ({a['comment_length']})"
        title = claim(text, "Trending videos; control shown alongside")
    return base_layout(fig, title, 340)


# ---------------------------------------------------------------- categories
def category_group_shares(p):
    df = load("sentiment_feeling_shares_by_category")
    if (e := need(df, "sentiment_feeling_shares_by_category")) is not None:
        return e
    category = p.get("category", "Gaming")
    d = df[(df["category_name"] == category) & (df["group"].isin(["trending", "control"]))]
    if d.empty:
        return empty(f"No sentiment shares for {category} (only the top categories are scored).")
    d = d.copy()
    d["name"] = d["group"].str.capitalize() + " (" + d["videos"].astype(int).astype(str) + " videos)"
    fig = go.Figure()
    for col, name, color in (("positive", "Positive", POS), ("neutral", "Neutral", NEU), ("negative", "Negative", NEG)):
        fig.add_bar(y=d["name"], x=d[col], name=name, orientation="h", marker_color=color, text=[f"{v * 100:.0f}%" for v in d[col]],
                    textposition="inside", insidetextanchor="middle", textfont=dict(size=14, color="white" if color != NEU else INK),
                    hovertemplate="%{y}<br>" + name + ": %{x:.1%}<extra></extra>")
    fig.update_layout(barmode="stack")
    fig.update_xaxes(tickformat=".0%", range=[0, 1])
    fig.update_yaxes(autorange="reversed")
    t, c = d[d["group"] == "trending"]["negative"], d[d["group"] == "control"]["negative"]
    title = f"{category}: share of videos by feeling (XLM-R)"
    if len(t) and len(c):
        title = claim(f"In {category}, {t.iloc[0] * 100:.0f}% of trending videos lean negative vs {c.iloc[0] * 100:.0f}% of control", f"{category}: share of videos by feeling (XLM-R)")
    return base_layout(fig, title, 250)


def category_shares(p):
    df = load("sentiment_feeling_shares_by_category")
    if (e := need(df, "sentiment_feeling_shares_by_category")) is not None:
        return e
    group = p.get("group", "both")
    group = group if group in ("trending", "control", "both") else "both"
    d = df[df["group"] == group]
    allrow = d[d["category_name"] == "All categories"]
    d = pd.concat([allrow, d[d["category_name"] != "All categories"].sort_values("negative")])   # "All categories" is the reference row at the bottom
    cats = d[d["category_name"] != "All categories"]
    fig = go.Figure()
    for col, name, color in (("positive", "Positive", POS), ("neutral", "Neutral", NEU), ("negative", "Negative", NEG)):
        fig.add_bar(y=d["category_name"], x=d[col], name=name, orientation="h", marker_color=color, text=[f"{v * 100:.0f}%" for v in d[col]],
                    textposition="inside", insidetextanchor="middle", textfont=dict(size=14, color="white" if color != NEU else INK),
                    customdata=d["videos"], hovertemplate="%{y}<br>" + name + ": %{x:.1%}<br>%{customdata} videos<extra></extra>")
    fig.update_layout(barmode="stack")
    fig.update_xaxes(tickformat=".0%", range=[0, 1])
    title = "Share of videos by feeling (XLM-R)"
    if len(cats) >= 2:
        hi, lo = cats.iloc[-1], cats.iloc[0]
        title = claim(f"{hi['category_name']} has the most negative videos ({hi['negative'] * 100:.0f}%), {lo['category_name']} the fewest ({lo['negative'] * 100:.0f}%)",
                      "Share of videos by feeling (XLM-R)")
    return base_layout(fig, title, 120 + 55 * len(d))


# ---------------------------------------------------------------- videos and performance
def perf_scatter(p):
    df = load("sentiment_video_level_sentiment_and_performance")
    if (e := need(df, "sentiment_video_level_sentiment_and_performance")) is not None:
        return e
    ycol = p.get("y", "log_views")
    names = {"log_views": "Views (log scale)", "engagement_rate": "Engagement rate (likes + comments / views)", "views_per_day": "Views per day (log scale)"}
    ycol = ycol if ycol in names else "log_views"
    category = p.get("category", "All categories")
    if category not in ("", "All categories"):
        df = df[df["category_name"] == category]
    df = df.dropna(subset=["xlmr_mean", ycol])
    if ycol == "engagement_rate":
        df = df[df[ycol] <= df[ycol].quantile(0.99)]
    corr = load("sentiment_performance_correlation")
    note = ""
    if not corr.empty and category in ("", "All categories"):
        r = corr[corr["performance"] == ycol]
        if not r.empty:
            note = f" (Spearman {r['spearman'].iloc[0]:+.2f})"
    fig = go.Figure()
    df = df.assign(group=np.where(df["category_name"].isin(CATEGORY_COLORS), df["category_name"], "Other categories"))
    for grp, d in df.groupby("group"):
        fig.add_trace(go.Scatter(x=d["xlmr_mean"], y=d[ycol], mode="markers", name=grp, marker=dict(size=6, opacity=0.55, color=category_color(grp)),
                                 customdata=np.c_[d["video_id"], d["views"], d["country"], d["category_name"]],
                                 hovertemplate="%{customdata[3]}<br>XLM-R score %{x:+.2f}<br>views %{customdata[1]:,.0f}<br>%{customdata[2]} · id %{customdata[0]}<extra></extra>"))
    fig.update_xaxes(title="Average XLM-R sentiment of the video's comments")
    fig.update_yaxes(title=names[ycol], type="log" if ycol == "views_per_day" else "linear")
    short = {"log_views": "views", "engagement_rate": "engagement rate", "views_per_day": "views per day"}[ycol]
    title = f"Does sentiment go with performance?{note}"
    if len(df) >= 10:
        r = float(df[["xlmr_mean", ycol]].corr(method="spearman").iloc[0, 1])
        strength = "barely" if abs(r) < 0.1 else "weakly" if abs(r) < 0.3 else "moderately" if abs(r) < 0.5 else "strongly"
        text = f"Sentiment is barely related to {short}" if strength == "barely" else f"Sentiment is {strength} {'positively' if r > 0 else 'negatively'} related to {short}"
        title = claim(f"{text} (Spearman {r:+.2f})", "Each dot is one video" + ("" if category in ("", "All categories") else f" in {category}"))
    base_layout(fig, title, 400)
    fig.update_layout(legend=dict(orientation="v", x=1.01, y=1, yanchor="top"), margin=dict(l=10, r=10, t=56 + 24 * title.count("<br>"), b=10))
    return fig


def perf_groups(p):
    df = load("sentiment_performance_by_sentiment_group")
    if (e := need(df, "sentiment_performance_by_sentiment_group")) is not None:
        return e
    metric = p.get("metric", "median_engagement_rate")
    names = {"median_views": "Median views", "median_engagement_rate": "Median engagement rate", "median_views_per_day": "Median views per day"}
    metric = metric if metric in names else "median_engagement_rate"
    order = ["least positive", "middle", "most positive"]
    df = df.set_index("sentiment_group").reindex(order).reset_index()
    fig = go.Figure(go.Bar(x=df["sentiment_group"], y=df[metric], marker_color=[NEG, NEU, POS], customdata=df["videos"],
                           text=[f"{v:.1%}" if metric == "median_engagement_rate" else f"{v:,.0f}" for v in df[metric]], textposition="outside", textfont=dict(size=14, color=INK), cliponaxis=False,
                           hovertemplate="%{x}<br>" + names[metric] + ": %{y:,.3f}<br>%{customdata} videos<extra></extra>"))
    fig.update_yaxes(title=names[metric], tickformat=".1%" if metric == "median_engagement_rate" else None)
    fig.update_xaxes(title="Videos split into thirds by average sentiment")
    best = df.loc[df[metric].idxmax(), "sentiment_group"]
    return base_layout(fig, claim(f"Videos in the {best} third have the highest {names[metric].lower()}", "Performance of the least, middle and most positive thirds"), 340, legend=False)


def days_rank(p):
    view = p.get("view", "days")
    df = load("sentiment_by_days_on_list" if view == "days" else "sentiment_by_best_rank")
    if (e := need(df, "sentiment_by_days_on_list" if view == "days" else "sentiment_by_best_rank")) is not None:
        return e
    xcol = "days_group" if view == "days" else "rank_group"
    big = df["videos"].where(df["enough_videos"], -1).idxmax()   # the group with the most videos carries the colour
    colors = [RED[3] if i == big else FADED for i in df.index]
    small = ~df["enough_videos"].to_numpy()
    fig = go.Figure(go.Bar(x=df[xcol], y=df["xlmr_mean"], marker=hatched(colors, small), customdata=np.c_[df["videos"], df["xlmr_negative"] * 100],
                           text=[f"{v:+.2f}<br>n={k:,}" + (" (hint)" if sm else "") for v, k, sm in zip(df["xlmr_mean"], df["videos"], small)],
                           textposition="outside", textfont=dict(size=13, color=INK), cliponaxis=False,
                           hovertemplate="%{x}<br>Average score %{y:+.3f}<br>%{customdata[0]} videos, %{customdata[1]:.0f}% negative<extra></extra>"))
    fig.add_hline(y=0, line_color="#5b636e", line_width=1.5, line_dash="dot")
    fig.update_yaxes(title="Average XLM-R score")
    fig.update_xaxes(title="Days on the popular list" if view == "days" else "Best rank reached")
    what = "days-on-list" if view == "days" else "best-rank"
    sub = f"Sentiment by {what} group (red = the group with the most videos; striped = fewer than 30 videos)"
    e = df[df["enough_videos"]]
    if len(e) >= 2:
        hi, lo = e.loc[e["xlmr_mean"].idxmax()], e.loc[e["xlmr_mean"].idxmin()]
        title = claim(f"Across {what} groups with enough videos, average sentiment stays between {lo['xlmr_mean']:+.2f} ({lo[xcol]}) and {hi['xlmr_mean']:+.2f} ({hi[xcol]})", sub)
    else:
        title = sub
    out = base_layout(fig, title, 340, legend=False)
    out.update_layout(uniformtext=dict(mode=False))
    return out


def top_channels(p):
    df = load("sentiment_top_channels")
    if (e := need(df, "sentiment_top_channels")) is not None:
        return e
    d = df.sort_values("share_negative").copy()   # largest share of negative comments on top
    d["neutral"] = (1 - d["share_positive"] - d["share_negative"]).clip(lower=0)
    fig = go.Figure()
    for col, name, color in (("share_positive", "Positive", POS), ("neutral", "Neutral", NEU), ("share_negative", "Negative", NEG)):
        fig.add_bar(y=d["channel_title"], x=d[col], name=name, orientation="h", marker_color=color, customdata=np.c_[d["trending_videos"], d["english_comments"]],
                    text=[f"{v:.0%}" for v in d[col]] if col == "share_negative" else None, textposition="inside", insidetextanchor="middle", textfont=dict(size=13, color="white"),
                    hovertemplate="%{y}<br>" + name + ": %{x:.1%}<br>%{customdata[0]} trending videos, %{customdata[1]:,} English comments<extra></extra>")
    fig.update_layout(barmode="stack")
    fig.update_xaxes(tickformat=".0%", range=[0, 1])
    worst = d.loc[d["share_negative"].idxmax()]
    return base_layout(fig, claim(f"{worst['channel_title']} draws the largest share of negative comments among the 10 most-trending YouTubers ({worst['share_negative']:.0%})",
                                  "How viewers feel (VADER, English comments), sorted by share of negative comments"), 120 + 38 * len(d))


# ---------------------------------------------------------------- what is trending
def content_mix(p):
    df = load("sentiment_content_mix_by_category_country")
    if (e := need(df, "sentiment_content_mix_by_category_country")) is not None:
        return e
    scope, field = p.get("scope", "All categories"), p.get("field", "origin")
    d = df[(df["scope"] == scope) & (df["field"] == field)].sort_values("share")
    if d.empty:
        return empty(f"No content labels for {scope}.")
    d = d.assign(label=(d["label"].replace(YES_NO) if field == "gta6" else d["label"]).map(lambda x: str(x)[:1].upper() + str(x)[1:]))
    colors = rank_colors(d["share"])   # the three largest groups, darkest first
    fig = go.Figure(go.Bar(y=d["label"], x=d["share"], orientation="h", marker_color=colors, text=[f"{v * 100:.0f}%" for v in d["share"]], textposition="outside", textfont=dict(size=14, color=INK), cliponaxis=False,
                           customdata=np.c_[d["videos"], d["scope_videos"]], hovertemplate="%{y}: %{x:.1%}<br>%{customdata[0]} of %{customdata[1]} videos<extra></extra>"))
    fig.update_xaxes(tickformat=".0%", range=[0, min(1.05, d["share"].max() * 1.25 + 0.02)])
    titles = {"origin": "Where the content comes from", "kind": "What kind of content it is", "gta6": "Is it about GTA 6?"}
    top = d.iloc[-1]
    return base_layout(fig, claim(f"Largest group: {str(top['label'])[:1].upper() + str(top['label'])[1:]} ({top['share'] * 100:.0f}% of {int(top['scope_videos']):,} trending videos)",
                                  f"{titles.get(field, field)}: {scope}"), max(240, 110 + 36 * len(d)), legend=False)


def content_sentiment(p):
    df = load("sentiment_content_sentiment")
    if (e := need(df, "sentiment_content_sentiment")) is not None:
        return e
    field = p.get("field", "kind")
    d = df[df["field"] == field].sort_values("xlmr_mean")
    if d.empty:
        return empty("No sentiment per label for this field.")
    small = ~d["enough_videos"].astype(bool).to_numpy()
    colors = [FADED if sm else (POS if v >= 0 else NEG) for v, sm in zip(d["xlmr_mean"], small)]
    d = d.assign(label=(d["label"].replace(YES_NO) if field.startswith("gta6") else d["label"]).map(lambda x: str(x)[:1].upper() + str(x)[1:]))
    fig = go.Figure(go.Bar(y=d["label"], x=d["xlmr_mean"], orientation="h", marker=hatched(colors, small), customdata=np.c_[d["videos"], d["xlmr_negative"] * 100],
                           text=[f"{v:+.2f}  n={k}" + (", hint" if sm else "") for v, k, sm in zip(d["xlmr_mean"], d["videos"], small)], textposition="outside", textfont=dict(size=13, color=INK), cliponaxis=False,
                           hovertemplate="%{y}<br>Average score %{x:+.3f}<br>%{customdata[0]} videos, %{customdata[1]:.0f}% negative<extra></extra>"))
    fig.add_vline(x=0, line_color="#5b636e", line_width=1.5, line_dash="dot")
    fig.update_xaxes(title="Average XLM-R score (striped grey = fewer than 30 videos, a hint only)", range=[d["xlmr_mean"].min() - 0.12, d["xlmr_mean"].max() + 0.16])
    e = d[d["enough_videos"]]
    title = "How viewers feel, by content label"
    if len(e) >= 2:
        hi, lo = e.iloc[-1], e.iloc[0]
        title = claim(f"Comments score highest for {hi['label']} ({hi['xlmr_mean']:+.2f}) and lowest for {lo['label']} ({lo['xlmr_mean']:+.2f})", "How viewers feel, by content label")
    out = base_layout(fig, title, max(260, 110 + 34 * len(d)), legend=False)
    out.update_layout(uniformtext=dict(mode=False))
    return out


def topics(p):
    df = load("sentiment_content_topics_by_category")
    if (e := need(df, "sentiment_content_topics_by_category")) is not None:
        return e
    category = p.get("category", "Gaming")
    d = df[df["category_name"] == category].sort_values("videos").tail(10)
    if d.empty:
        return empty(f"No topics for {category}.")
    d = d.assign(topic=d["topic"].map(lambda t: " ".join(w.upper() if w in ("gta", "ea", "fc") else w if w in ("of", "and", "vs") else w.capitalize() for w in str(t).split())))
    fig = go.Figure(go.Bar(y=d["topic"], x=d["videos"], orientation="h", marker_color=rank_colors(d["videos"]), text=d["videos"], textposition="outside", textfont=dict(size=14, color=INK), cliponaxis=False,
                           hovertemplate="%{y}: %{x} videos<extra></extra>"))
    fig.update_xaxes(title="Trending videos")
    top = d.iloc[-1]
    return base_layout(fig, claim(f"In {category}, {top['topic']} is the most common topic ({int(top['videos'])} videos)", f"{category}: what the trending videos are about"), max(260, 110 + 34 * len(d)), legend=False)


# ---------------------------------------------------------------- gaming
def gaming_features(p):
    df = load("sentiment_gaming_best_vs_worst_features")
    if (e := need(df, "sentiment_gaming_best_vs_worst_features")) is not None:
        return e
    kind = p.get("kind", "sentiment")
    d = df[df["winner_definition"].str.startswith(kind)]
    d = d[d["feature"].str.startswith("share ")]
    if d.empty:
        return empty("No features for this grouping.")
    d = d.assign(gap=(d["top_group"] - d["bottom_group"]).abs()).sort_values("gap", ascending=False)   # features with the biggest gap first
    top_name, bottom_name = ("Most positive quarter", "Least positive quarter") if kind == "sentiment" else ("Highest engagement", "Lowest engagement")
    fig = go.Figure()
    for col, name, color in (("top_group", top_name, POS), ("bottom_group", bottom_name, NEG), ("all_gaming", "All Gaming videos", NEU)):
        fig.add_bar(x=d["feature"].str.replace("share ", "Share ", regex=False), y=d[col], name=name, marker_color=color,
                    text=[f"{v * 100:.0f}%" for v in d[col]], textposition="outside", textfont=dict(size=14, color=INK), cliponaxis=False, hovertemplate="%{x}<br>" + name + ": %{y:.1%}<extra></extra>")
    fig.update_layout(barmode="group")
    fig.update_yaxes(tickformat=".0%", range=[0, 1.05])
    gap = (d["top_group"] - d["bottom_group"]).abs()
    r = d.loc[gap.idxmax()]
    feat = str(r["feature"]).replace("share ", "")
    return base_layout(fig, claim(f"The groups differ most on {feat}: {int(r['top_group'] * 100 + 0.5)}% in the {top_name.lower()} vs {int(r['bottom_group'] * 100 + 0.5)}% in the {bottom_name.lower()}",
                                  "Best vs worst received Gaming videos"), 370)


def gaming_games(p):
    df = load("sentiment_gaming_sentiment_by_game")
    if (e := need(df, "sentiment_gaming_sentiment_by_game")) is not None:
        return e
    d = df.sort_values("xlmr_mean").copy()
    d["name"] = d["game"].map(lambda g: {"gta 6": "GTA 6", "gta 5": "GTA 5", "ea sports fc": "EA Sports FC"}.get(g, g.title().replace(" Of ", " of ")))
    small = ~d["enough_videos"].to_numpy()
    colors = [FADED if sm else (POS if v >= 0 else NEG) for v, sm in zip(d["xlmr_mean"], small)]
    fig = go.Figure(go.Bar(y=d["name"], x=d["xlmr_mean"], orientation="h", marker=hatched(colors, small), customdata=np.c_[d["videos"], d["xlmr_negative"] * 100],
                           text=[f"{v:+.2f}  n={k}" + (", hint" if sm else "") for v, k, sm in zip(d["xlmr_mean"], d["videos"], small)],
                           textposition="outside", textfont=dict(size=13, color=INK), cliponaxis=False,
                           hovertemplate="%{y}<br>Average score %{x:+.3f}<br>%{customdata[0]} videos, %{customdata[1]:.0f}% negative<extra></extra>"))
    fig.add_vline(x=0, line_color="#5b636e", line_width=1.5, line_dash="dot")
    lo_x, hi_x = d["xlmr_mean"].min(), d["xlmr_mean"].max()
    fig.update_xaxes(title="Average XLM-R score (striped grey = fewer than 30 videos, a hint only)", range=[lo_x - 0.08, hi_x + 0.11])
    e = d[d["enough_videos"]]
    title = "Gaming: sentiment by game"
    if len(e) >= 2:
        hi, lo = e.iloc[-1], e.iloc[0]
        text = f"Among games with at least 30 videos, {hi['name']} scores highest ({hi['xlmr_mean']:+.2f}) and {lo['name']} lowest ({lo['xlmr_mean']:+.2f})"
        higher = d[~d["enough_videos"] & (d["xlmr_mean"] > hi["xlmr_mean"])]
        if not higher.empty:
            text += f"; {', '.join(higher['name'])} is higher but has only {', '.join(str(int(v)) for v in higher['videos'])} videos"
        title = claim(text, "Gaming: sentiment by game")
    out = base_layout(fig, title, max(280, 120 + 34 * len(d)), legend=False)
    out.update_layout(uniformtext=dict(mode=False))
    return out


# ---------------------------------------------------------------- method check
def method_accuracy(p):
    df = load("sentiment_method_accuracy_vs_hand_labels")
    if (e := need(df, "sentiment_method_accuracy_vs_hand_labels")) is not None:
        return e
    d = df.sort_values("accuracy")
    fig = go.Figure(go.Bar(y=d["method"], x=d["accuracy"], orientation="h", marker_color=[TREND if i == len(d) - 1 else FADED for i in range(len(d))], text=[f"{v * 100:.0f}%" for v in d["accuracy"]], textposition="outside", textfont=dict(size=14, color=INK), cliponaxis=False,
                           customdata=d["labelled_by_you"], hovertemplate="%{y}: %{x:.1%} correct on %{customdata} hand-labelled comments<extra></extra>"))
    fig.update_xaxes(tickformat=".0%", range=[0, 1])
    top = d.iloc[-1]
    return base_layout(fig, claim(f"{top['method']} agrees with the hand labels most often: {top['accuracy'] * 100:.0f}%", f"How often each method agrees with hand labels ({int(d['labelled_by_you'].max())} comments labelled by hand)"), 240, legend=False)


def method_negative(p):
    df = load("sentiment_gemini_shares_random_sample")
    if (e := need(df, "sentiment_gemini_shares_random_sample")) is not None:
        return e
    row = df[df["group"] == "both"]
    if row.empty:
        return empty("No row for both groups.")
    r = row.iloc[0]
    data = pd.DataFrame({"method": ["VADER", "Gemini", "XLM-RoBERTa"],
                         "negative": [r["vader_negative_same_comments"], r["gemini_negative"], r["xlmr_negative_same_comments"]]}).sort_values("negative")
    fig = go.Figure(go.Bar(y=data["method"], x=data["negative"], orientation="h", marker_color=NEG, text=[f"{v * 100:.1f}%" for v in data["negative"]], textposition="outside", textfont=dict(size=14, color=INK), cliponaxis=False,
                           hovertemplate="%{y}: %{x:.1%} of the same 500 comments called negative<extra></extra>"))
    fig.update_xaxes(tickformat=".0%", range=[0, 0.6])
    return base_layout(fig, claim(f"The three methods call {data['negative'].min() * 100:.0f}% to {data['negative'].max() * 100:.0f}% of the same 500 comments negative",
                                  "Same 500 comments: share called negative"), 240, legend=False)


def language_scope(p):
    df = load("sentiment_language_scope_by_country")
    if (e := need(df, "sentiment_language_scope_by_country")) is not None:
        return e
    group = "control" if p.get("group") == "control" else "trending"
    measure = "vader_scored_pct" if p.get("measure") == "vader" else "english_pct"
    d = df[df["source"] == group].sort_values("comments", ascending=False)
    if p.get("show", "top10") != "all":
        d = d.head(10)
    d = d.sort_values(measure)
    label = {"english_pct": "Comments written in English", "vader_scored_pct": "Comments the English baseline (VADER) could score"}[measure]
    names = d["country"].str.replace("control (matched to several countries)", "Several countries", regex=False)
    fig = go.Figure(go.Bar(y=names, x=d[measure] / 100, orientation="h", marker_color=rank_colors(d[measure]),
                           text=[f"{v:.0f}%" for v in d[measure]], textposition="outside", textfont=dict(size=14, color=INK), cliponaxis=False,
                           customdata=d["comments"], hovertemplate="%{y}: %{x:.1%}<br>%{customdata:,} comments<extra></extra>"))
    fig.update_xaxes(tickformat=".0%", range=[0, 1.08])
    phrase = "are written in English" if measure == "english_pct" else "can be scored by the English baseline (VADER)"
    ranked = d.assign(name=names.to_numpy()).sort_values(measure, ascending=False)
    top, second = ranked.iloc[0], (ranked.iloc[1] if len(ranked) > 1 else None)
    if second is not None and round(top[measure]) == round(second[measure]):
        lead = f"{top['name']} and {second['name']} have the highest share of {group} comments that {phrase} (about {top[measure]:.0f}% each)"
    else:
        lead = f"{top['name']} has the highest share of {group} comments that {phrase}: {top[measure]:.0f}%"
    return base_layout(fig, claim(lead, f"{label}, {group} videos ({len(d)} countries; the three highest in red)"), max(260, 110 + 34 * len(d)), legend=False)


LANGUAGES = {"ar": "Arabic", "ru": "Russian", "fa": "Persian", "ur": "Urdu", "ko": "Korean", "id": "Indonesian", "ja": "Japanese", "pt": "Portuguese", "es": "Spanish",
             "tr": "Turkish", "de": "German", "fr": "French", "hi": "Hindi", "th": "Thai", "vi": "Vietnamese", "zh": "Chinese", "it": "Italian", "pl": "Polish", "nl": "Dutch",
             "tl": "Tagalog", "ms": "Malay", "sw": "Swahili", "bn": "Bengali", "ta": "Tamil", "te": "Telugu", "uk": "Ukrainian", "en": "English", "ca": "Catalan", "el": "Greek", "he": "Hebrew", "cs": "Czech", "ro": "Romanian", "hu": "Hungarian", "sv": "Swedish", "no": "Norwegian", "da": "Danish", "fi": "Finnish", "af": "Afrikaans", "so": "Somali", "am": "Amharic", "ha": "Hausa", "yo": "Yoruba", "zu": "Zulu", "ne": "Nepali", "mr": "Marathi", "gu": "Gujarati", "kn": "Kannada", "ml": "Malayalam", "pa": "Punjabi", "my": "Burmese", "km": "Khmer", "lo": "Lao", "mn": "Mongolian", "ka": "Georgian", "hy": "Armenian", "az": "Azerbaijani", "kk": "Kazakh", "uz": "Uzbek", "sq": "Albanian", "sr": "Serbian", "hr": "Croatian", "bg": "Bulgarian", "sk": "Slovak", "sl": "Slovenian", "lt": "Lithuanian", "lv": "Latvian", "et": "Estonian", "cy": "Welsh", "eu": "Basque", "gl": "Galician", "la": "Latin", "jv": "Javanese", "su": "Sundanese", "(none)": "Language not detected"}


def language_mix(p):
    df = load("sentiment_top_non_english_languages_by_country")
    if (e := need(df, "sentiment_top_non_english_languages_by_country")) is not None:
        return e
    country = p.get("country", "BR")
    d = df[df["country"] == country]
    if d.empty:
        return empty(f"No language table for {country}.")
    unknown = int(d.loc[d["language"] == "(none)", "comments"].sum())
    d = d[d["language"] != "(none)"].sort_values("comments")
    if d.empty:
        return empty(f"No detected language other than English for {country}.")
    names = d["language"].map(lambda x: LANGUAGES.get(x, f"Language code {x}"))
    fig = go.Figure(go.Bar(y=names, x=d["comments"], orientation="h", marker_color=rank_colors(d["comments"]),
                           text=[f"{v:,.0f}" for v in d["comments"]], textposition="outside", textfont=dict(size=14, color=INK), cliponaxis=False,
                           hovertemplate="%{y}: %{x:,.0f} comments<extra></extra>"))
    fig.update_xaxes(title="Comments", range=[0, d["comments"].max() * 1.2])
    sub = f"{country}: most common languages other than English" + (f" ({unknown:,} comments had no detectable language, e.g. emoji only)" if unknown else "")
    return base_layout(fig, claim(f"In {country}, {names.iloc[-1]} is the most common detected language other than English ({int(d['comments'].iloc[-1]):,} comments)", sub), 330, legend=False)


def length_by_category_trending(p):
    df = load("sentiment_video_length_by_category_trending_only")
    if (e := need(df, "sentiment_video_length_by_category_trending_only")) is not None:
        return e
    order = ["under 5 min", "5-15 min", "over 15 min"]
    cats = df.groupby("category_name")["videos"].sum().sort_values(ascending=False).index   # categories keep their colour; biggest first
    fig = go.Figure()
    for cat in cats:
        d = df[df["category_name"] == cat].set_index("video_length_3").reindex(order).dropna(subset=["xlmr_mean"])
        small = ~d["enough_videos"].astype(bool).to_numpy()
        col = category_color(cat)
        fig.add_bar(x=d.index, y=d["xlmr_mean"], name=cat, showlegend=False, marker=hatched([col] * len(d), small),
                    text=[f"{v:+.2f}" + (f"<br>n={int(k)}" if sm else "") for v, k, sm in zip(d["xlmr_mean"], d["videos"], small)],
                    textposition="outside", constraintext="none", textfont=dict(size=12, color=INK), cliponaxis=False, customdata=np.c_[d["videos"], d["xlmr_negative"] * 100],
                    hovertemplate="%{x}, " + cat + "<br>Average score %{y:+.3f}<br>%{customdata[0]:.0f} videos, %{customdata[1]:.0f}% negative<extra></extra>")
        legend_swatch(fig, cat, col)
    fig.update_layout(barmode="group")
    fig.update_yaxes(title="Average XLM-R score")
    e = df[df["enough_videos"].astype(bool)]
    sub = "Trending videos only: average score by video length and category (striped = fewer than 30 videos, a hint only)"
    if len(e) >= 2:
        hi = e.loc[e["xlmr_mean"].idxmax()]
        title = claim(f"{hi['category_name']} videos {hi['video_length_3']} score highest ({hi['xlmr_mean']:+.2f}) among groups with at least 30 videos", sub)
    else:
        title = sub
    out = base_layout(fig, title, 400)
    out.update_layout(uniformtext=dict(mode=False), bargap=0.18, bargroupgap=0.02)
    return out


TONE_COLORS = {"positive": POS, "mixed": NEU, "negative": NEG}


def ai_tone(p):
    """How Gemini read the comments: the tone (positive, mixed, negative) of every video it summarised, by source."""
    source = p.get("source", "category")
    rows: list[tuple[str, str, int]] = []   # (label, tone, videos)
    if source == "top":
        df = load("sentiment_top_videos_direction")
        names = {"top 1 YouTuber": "The #1 YouTuber", "longest on the list": "Longest on the list", "most views": "Most views"}
        for _, r in df.iterrows():
            for tone in TONE_COLORS:
                rows.append((names.get(r["group"], r["group"]), tone, int(r[tone])))
        title = "Top videos: tone of the comments Gemini summarised"
        order = ["Most views", "Longest on the list", "The #1 YouTuber"]
    else:
        table, key, title = {"category": ("category_video_summaries", "category_name", "Most-viewed videos per category: tone of the comments"),
                             "popular": ("popular_video_reading", "group", "Popular videos with the most negative and most positive scores: tone of the comments"),
                             "gaming": ("gaming_best_vs_worst_reading", "group", "Gaming: least and most positive videos, tone of the comments")}.get(source, ("category_video_summaries", "category_name", ""))
        df = load(table)
        if df.empty:
            return empty(f"The table {table}.csv is not in outputs/analysis yet.")
        counts = df.groupby([key, "tone"]).size()
        for (k, tone), n in counts.items():
            if tone in TONE_COLORS:
                rows.append((str(k).capitalize() if source != "category" else str(k), tone, int(n)))
        order = None
    if not rows:
        return empty("No summarised videos for this source.")
    data = pd.DataFrame(rows, columns=["label", "tone", "videos"])
    labels = order or list(data[data["tone"] == "positive"].groupby("label")["videos"].sum().reindex(dict.fromkeys(data["label"])).fillna(0).sort_values(ascending=False).index)   # most positive first
    fig = go.Figure()
    for tone, color in TONE_COLORS.items():
        d = data[data["tone"] == tone].set_index("label").reindex(labels).fillna(0)
        fig.add_bar(y=labels, x=d["videos"], name=tone.capitalize(), orientation="h", marker_color=color,
                    text=[f"{int(v)}" if v else "" for v in d["videos"]], textposition="inside", insidetextanchor="middle",
                    textfont=dict(size=14, color="white" if tone != "mixed" else INK), hovertemplate="%{y}<br>" + tone + ": %{x} videos<extra></extra>")
    fig.update_layout(barmode="stack")
    fig.update_yaxes(autorange="reversed")
    fig.update_xaxes(title="Videos")
    total = int(data["videos"].sum())
    pos, neg = (int(data.loc[data["tone"] == t, "videos"].sum()) for t in ("positive", "negative"))
    claim_text = f"Gemini reads {pos} of {total} summarised videos as positive and {neg} as negative"
    return base_layout(fig, claim(claim_text, title), 140 + 62 * len(labels))


_STOP = set("a an the of for and or to in on with about by from as at is are be its it their his her this that these those over into more most very new vs".split())


def theme_words(p):
    """The words Gemini's themes use most often for one category (counted once per video)."""
    import collections
    import re
    df = load("category_video_summaries")
    if (e := need(df, "category_video_summaries")) is not None:
        return e
    category = p.get("category", "Gaming")
    d = df[df["category_name"] == category]
    if d.empty:
        return empty(f"Gemini did not summarise the videos of {category} (only the top 3 categories).")
    counts = collections.Counter()
    for themes in d["themes"].dropna():
        words = set()
        for phrase in str(themes).split("|"):
            words |= {w for w in re.findall(r"[a-zA-Z0-9']+", phrase.lower()) if w not in _STOP and len(w) > 2}
        counts.update(words)
    top = sorted(counts.items(), key=lambda t: (-t[1], t[0]))[:10]   # most used first; words with the same count in alphabetical order
    top = [t for t in top if t[1] >= 2] or top[:5]
    labels = [w.upper() if w == "gta" else w.capitalize() for w, _ in top][::-1]
    fig = go.Figure(go.Bar(y=labels, x=[n for _, n in top][::-1], orientation="h", marker_color=rank_colors([n for _, n in top][::-1]), text=[n for _, n in top][::-1], textposition="outside",
                           textfont=dict(size=14, color=INK), cliponaxis=False, hovertemplate="%{y}: in the themes of %{x} videos<extra></extra>"))
    fig.update_xaxes(title=f"Videos (of {len(d)}) whose themes use the word", range=[0, max(n for _, n in top) * 1.2])
    best = [lab for lab, (_, n) in zip(labels[::-1], top) if n == top[0][1]]
    if len(best) == 1:
        text = f"In {category}, \"{best[0]}\" is the word most used in the themes ({top[0][1]} of {len(d)} videos)"
    else:
        text = f"In {category}, {', '.join(best[:-1])} and {best[-1]} are tied as the most used words in the themes ({top[0][1]} of {len(d)} videos each)"
    return base_layout(fig, claim(text, f"{category}: words most used in the themes (top 10; words with equal counts in alphabetical order)"),
                       max(260, 110 + 32 * len(top)), legend=False)


CHARTS = {f.__name__: f for f in (
    difference_overview, matched_pairs, gemini_shares, by_country, by_category, by_length, comment_length, category_group_shares, category_shares,
    perf_scatter, perf_groups, days_rank, top_channels, content_mix, content_sentiment, topics, gaming_features, gaming_games, method_accuracy, method_negative, language_scope, language_mix, length_by_category_trending, ai_tone, theme_words)}
