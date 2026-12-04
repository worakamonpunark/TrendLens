"""Video performance (Shizi): video length, upload timing, content topics.

His six CSVs are read from outputs/analysis/ when they are there, otherwise from the copy in dashboard/performance/data/.
His page is shown unchanged (same charts and filters) inside the common sidebar.
"""
import csv
from pathlib import Path

from flask import Blueprint, abort, jsonify, render_template, request, send_from_directory

import common

HERE = Path(__file__).resolve().parent
BUNDLED = HERE / "data"
FILES = {
    "length": "performance_by_category_length_all_countries.csv",
    "lengthCompare": "performance_length_trending_vs_controls.csv",
    "timeAll": "performance_upload_time_all_countries.csv",
    "timeCountry": "performance_upload_time_by_country.csv",
    "topics": "performance_gemini_topic_performance_core4.csv",
    "topicCompare": "performance_topics_trending_vs_controls_core4.csv",
}
PAGES = {"length": "Video length", "time": "Upload timing", "topics": "Content topics"}
SCOPE = {
    "length": "Trending videos of the US, Canada, the UK and Australia (one row per video, latest day in 12 to 27 Nov 2026), in categories with more than 50 videos. Medians are used because a few videos have very large views. 'Trending vs. controls' compares with control videos of the same category that never trended; groups under 50 videos are only a hint.",
    "time": "Upload day and hour in local time (New York, Toronto, London, Sydney); the all-countries view uses New York time. Trending videos, 12 to 27 Nov 2026; videos with a missing upload time are left out.",
    "topics": "Trending videos of the US, Canada, the UK and Australia and their matched control videos, in the five largest categories, 12 to 27 Nov 2026. Gemini chose one format per video from its title, tags and description, so a format with few videos is only a hint.",
}

bp = Blueprint("performance", __name__, template_folder="templates", static_folder="static", static_url_path="/static")


def data_dir_for(filename: str) -> Path:
    live = common.ANALYSIS_DIR / filename
    return common.ANALYSIS_DIR if live.exists() else BUNDLED


@bp.route("/")
def index():
    return render_template("performance/page.html", page="length", src="/performance/app?embed=1#length", scope_text=SCOPE["length"])


for _page in PAGES:
    bp.add_url_rule(f"/{_page}", endpoint=_page, view_func=(lambda p=_page: render_template(
        "performance/page.html", page=p, src=f"/performance/app?embed=1#{p}", scope_text=SCOPE[p])))


@bp.route("/app")
def app_page():
    return render_template("performance/app.html", embed=bool(request.args.get("embed")))


@bp.route("/api/data")
def api_data():
    out = {}
    try:
        for key, name in FILES.items():
            with (data_dir_for(name) / name).open(encoding="utf-8-sig", newline="") as f:
                out[key] = {"file": name, "rows": list(csv.DictReader(f))}
    except (OSError, UnicodeError, csv.Error):
        return jsonify(error="Unable to read the video performance CSV files."), 500
    resp = jsonify(out)
    resp.headers["Cache-Control"] = "no-store"
    return resp


@bp.route("/download/<filename>")
def download(filename):
    if filename not in FILES.values():
        abort(404)
    return send_from_directory(data_dir_for(filename), filename, as_attachment=True)
