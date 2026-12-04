"""One colour for one meaning, on every page of the dashboard.

  * Trending = TrendLens red, control = near-black (sentiment pages)
  * Sentiment: positive teal, neutral grey, negative brick orange (kept off the red of "trending")
  * A country keeps its colour everywhere (US, CA, GB, AU)
  * A video category keeps its colour everywhere
  * Ordered scales (video length, reach) use one slate ramp, light to dark
Change a colour here and every chart follows. The country and category sets were checked with the colour validator
(colour-blind separation and contrast on white); every group is also named in the legend or on the axis.
"""
TREND, CONTROL = "#e60035", "#3a3f47"
POS, NEU, NEG = "#1a9e8f", "#c4c9d1", "#c2410c"
FADED = "#c7ccd4"

COUNTRY_COLORS = {"US": "#2563eb", "CA": "#65a30d", "GB": "#6366f1", "AU": "#d97706"}
COUNTRY_NAMES = {"US": "United States", "CA": "Canada", "GB": "United Kingdom", "AU": "Australia"}
_NAME_TO_CODE = {v.lower(): k for k, v in COUNTRY_NAMES.items()} | {"uk": "GB", "united states of america": "US"}

CATEGORY_COLORS = {"Gaming": "#7c3aed", "Music": "#db2777", "Entertainment": "#ea580c", "People & Blogs": "#0284c7", "Film & Animation": "#92400e"}
OTHER_CATEGORY = "#9ca3af"

SLATE = ["#e2e8f0", "#cbd5e1", "#94a3b8", "#64748b", "#334155", "#0f172a"]   # light to dark, for ordered scales
LENGTH_COLORS = SLATE
# TrendLens red, light to dark, for counts of trending videos. The part a claim is about gets the darkest red (RED[3]); the rest stay grey (FADED),
# so the eye goes to the claim first.
RED = ["#f9bcc8", "#f06f8a", "#e60035", "#f5002d"]
REACH_COLORS = {"Single market": RED[3], "Multiple markets": FADED, "All core markets": RED[1]}


def country_color(country, default=FADED):
    """Colour of a country given as a code (US) or a name (United States); other countries get the neutral grey."""
    key = str(country).strip()
    code = key.upper() if key.upper() in COUNTRY_COLORS else _NAME_TO_CODE.get(key.lower())
    return COUNTRY_COLORS.get(code, default)


def category_color(category, default=OTHER_CATEGORY):
    return CATEGORY_COLORS.get(str(category).strip(), default)
