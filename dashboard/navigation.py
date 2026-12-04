"""The four main areas of the TrendLens dashboard and their sub-pages (one place to edit the menu).

status "ready"   = built and reading saved results
status "waiting" = placeholder page until the owner's data or code arrives
"""
AREAS = [
    dict(key="sentiment", label="Sentiment", icon="◉", owner="Worakamon Punark", status="ready", blueprint="sentiment",
         blurb="How viewers feel about trending videos: Trending vs control, categories, top videos, Gemini reading of comments.",
         pages=[("sentiment.overview", "Overview"), ("sentiment.trending_vs_control", "Trending vs control"),
                ("sentiment.categories", "Categories"), ("sentiment.videos", "Videos and channels"),
                ("sentiment.content", "What is trending"), ("sentiment.gaming", "Gaming deep dive"),
                ("sentiment.method", "Method and caveats")]),
    dict(key="content", label="Content", icon="✦", owner="Shizi Wang + Aleksandra Evdokimova", status="ready", blueprint="content",
         blurb="What content is made and what performs: category strategy, video format and data coverage.",
         pages=[("content.strategy", "Content strategy"), ("content.format", "Format strategy"), ("content.coverage", "Data coverage")]),
    dict(key="performance", label="Video performance", icon="▶", owner="Shizi Wang", status="ready", blueprint="performance",
         blurb="How video length, upload timing and topics relate to views and engagement.",
         pages=[("performance.length", "Video length"), ("performance.time", "Upload timing"), ("performance.topics", "Content topics")]),
    dict(key="trends", label="Trends and comparison", icon="⇄", owner="Aleksandra Evdokimova", status="ready", blueprint="trends",
         blurb="Market timing, emerging topics, partnerships and how long videos stay on the lists.",
         pages=[("trends.timing", "Market timing"), ("trends.signals", "Emerging topics"), ("trends.reach", "Partnerships and reach"),
                ("trends.longevity", "Longevity"), ("trends.method", "Methodology")]),
]
BY_KEY = {a["key"]: a for a in AREAS}
