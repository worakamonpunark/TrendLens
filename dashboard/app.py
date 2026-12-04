"""TrendLens dashboard (Flask).

Run from the project folder:   python dashboard/app.py      then open http://127.0.0.1:5000
Needs:                         pip install flask plotly pandas
Reads:                         the saved result tables in outputs/analysis/ (no database needed)

Four areas, one blueprint each: sentiment/ (Worakamon Punark), performance/ (Shizi Wang), and content/ + trends/ (Shizi Wang and Aleksandra Evdokimova, built in areas/).
The sidebar menu is listed in navigation.py.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from flask import Flask, Response, render_template, request  # noqa: E402

import common  # noqa: E402,F401
from areas import make as make_area_bp  # noqa: E402
from navigation import AREAS, BY_KEY  # noqa: E402
from performance import bp as performance_bp  # noqa: E402
from sentiment import bp as sentiment_bp  # noqa: E402


def create_app() -> Flask:
    app = Flask(__name__)
    app.register_blueprint(sentiment_bp, url_prefix="/sentiment")
    app.register_blueprint(performance_bp, url_prefix="/performance")
    app.register_blueprint(make_area_bp("content"), url_prefix="/content")
    app.register_blueprint(make_area_bp("trends"), url_prefix="/trends")

    @app.context_processor
    def inject_areas():
        """The four areas for the sidebar, and the one the current page belongs to."""
        return {"areas": AREAS, "area": BY_KEY.get(request.blueprint or "")}

    @app.route("/")
    def home():
        return render_template("home.html")

    @app.route("/plotly.min.js")
    def plotly_js():
        """Serve plotly's own JavaScript from the installed package, so the charts also work without internet."""
        from plotly.offline import get_plotlyjs

        return Response(get_plotlyjs(), mimetype="application/javascript", headers={"Cache-Control": "max-age=86400"})

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.getenv("DASHBOARD_PORT", "5000")), debug=False)
