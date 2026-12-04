"""Save the whole dashboard as plain HTML files that open without Python, Flask or internet.

    python dashboard/export_static.py                 # writes outputs/dashboard_site/ and outputs/TrendLens_dashboard.zip

or from a notebook:   from export_static import export_static ; export_static()

How it works: every page is requested from the Flask app (so it shows the same numbers), every chart a page can ask for
(each filter choice) is built in advance and stored inside the page, and a small script (assets/static_shim.js) answers the
page's chart requests from that store. Open index.html in a browser. The filters keep working; the download buttons of the
Video performance page need the live app.
"""
from __future__ import annotations

import itertools
import json
import posixpath
import re
import shutil
import sys
from html.parser import HTMLParser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

HERE = Path(__file__).resolve().parent
MAX_COMBINATIONS = 300     # most filter combinations stored for one chart

SHIM = """(function () {
  var store = window.TL_STATIC || {}, real = window.fetch;
  function key(u) {
    try {
      var x = new URL(u, "http://x"), e = [];
      x.searchParams.forEach(function (v, k) { e.push([k, v]); });
      e.sort(function (a, b) { return a[0] < b[0] ? -1 : a[0] > b[0] ? 1 : 0; });
      return x.pathname + "|" + JSON.stringify(e);
    } catch (err) { return u; }
  }
  window.fetch = function (u) {
    var k = key(String(u));
    if (k in store) return Promise.resolve(new Response(store[k], {status: 200, headers: {"Content-Type": "application/json"}}));
    return real ? real.apply(this, arguments) : Promise.reject(new Error("This chart is only available in the live dashboard."));
  };
  window.addEventListener("message", function (e) {          // the embedded Video performance page reports its height
    var f = document.getElementById("perf-frame");
    if (f && e.data && e.data.tlHeight) f.style.height = e.data.tlHeight + "px";
  });
})();
"""
EMBED_SCRIPT = """<style>#download{display:none}</style>
<script>setInterval(function(){var m=document.querySelector('main');if(m&&parent!==window)parent.postMessage({tlHeight:m.scrollHeight+30},'*');},500);</script>"""


class _Scan(HTMLParser):
    """Finds the charts of a page and the filter values that can change them."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.charts, self.controls, self._select = {}, [], None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        cls = (a.get("class") or "").split()
        if "chart" in cls and a.get("data-chart"):
            try:
                params = json.loads(a.get("data-params") or "{}")
            except ValueError:
                params = {}
            self.charts[a.get("id")] = (a["data-chart"], params)
        elif tag == "select" and a.get("data-param"):
            self._select = dict(charts=(a.get("data-charts") or "").split(), param=a["data-param"], values=[])
            self.controls.append(self._select)
        elif tag == "option" and self._select is not None and "value" in a:
            self._select["values"].append(a["value"])
        elif a.get("data-param") and a.get("data-value") is not None:
            self.controls.append(dict(charts=(a.get("data-charts") or "").split(), param=a["data-param"], values=[a["data-value"]]))

    def handle_endtag(self, tag):
        if tag == "select":
            self._select = None


def _key(path, params):
    return path + "|" + json.dumps(sorted((str(k), str(v)) for k, v in params.items()), separators=(",", ":"), ensure_ascii=False)


def _file_for(url: str) -> str | None:
    """Where the page of a URL is saved (relative to the site folder); None for URLs that are not exported."""
    path = url.split("#")[0].split("?")[0]
    if path in ("", "/"):
        return "index.html"
    parts = [p for p in path.strip("/").split("/") if p]
    if path.endswith("/"):
        return "/".join(parts) + "/index.html"
    return "/".join(parts) + ".html"


def export_static(out_dir=None, make_zip: bool = True) -> Path:
    """Write the dashboard as HTML files into out_dir (default outputs/dashboard_site) and return the folder."""
    import common
    from app import create_app
    from navigation import AREAS
    from plotly.offline import get_plotlyjs

    app = create_app()
    client = app.test_client()
    out = Path(out_dir) if out_dir else common.OUTPUT_DIR / "dashboard_site"
    if out.exists():
        shutil.rmtree(out)
    (out / "assets").mkdir(parents=True)

    # ---- which pages are exported
    urls = ["/"]
    with app.test_request_context():
        from flask import url_for
        for area in AREAS:
            urls += [url_for(endpoint) for endpoint, _ in area["pages"]]
    perf_app = "/performance/app"
    files = {u: _file_for(u) for u in urls}
    files[perf_app] = "performance/app.html"
    files["/performance/"] = "performance/index.html"

    assets = {
        "/plotly.min.js": "assets/plotly.min.js",
        "/static/dashboard.css": "assets/dashboard.css",
        "/static/dashboard.js": "assets/dashboard.js",
        "/performance/static/app.js": "assets/perf_app.js",
        "/performance/static/style.css": "assets/perf_style.css",
    }
    (out / "assets" / "plotly.min.js").write_text(get_plotlyjs(), encoding="utf-8")
    (out / "assets" / "dashboard.css").write_bytes((HERE / "static" / "dashboard.css").read_bytes())
    (out / "assets" / "dashboard.js").write_bytes((HERE / "static" / "dashboard.js").read_bytes())
    (out / "assets" / "perf_app.js").write_bytes((HERE / "performance" / "static" / "app.js").read_bytes())
    (out / "assets" / "perf_style.css").write_bytes((HERE / "performance" / "static" / "style.css").read_bytes())
    (out / "assets" / "static_shim.js").write_text(SHIM, encoding="utf-8")

    def relink(html: str, here: str) -> str:
        base = posixpath.dirname(here) or "."

        def fix(m):
            attr, value = m.group(1), m.group(2)
            if value.startswith("//") or not value.startswith("/"):
                return m.group(0)
            pure = value.split("#")[0].split("?")[0]
            if pure in assets:
                target = assets[pure]
            elif value.startswith("/performance/app"):
                target = files[perf_app]
            elif pure in files and files[pure]:
                target = files[pure]
            elif pure.rstrip("/") + "/" in files:
                target = files[pure.rstrip("/") + "/"]
            else:
                return f'{attr}="#"'
            rel = posixpath.relpath(target, base)
            suffix = ""
            if value.startswith("/performance/app"):
                q = value.split("#")[0].split("?", 1)
                suffix = ("?" + q[1] if len(q) > 1 else "") + ("#" + value.split("#", 1)[1] if "#" in value else "")
            return f'{attr}="{rel}{suffix}"'
        return re.sub(r'\b(href|src)="([^"]*)"', fix, html)

    def inject(html: str, here: str, store: dict, extra_head: str = "") -> str:
        base = posixpath.dirname(here) or "."
        shim = posixpath.relpath("assets/static_shim.js", base)
        data = json.dumps(store, ensure_ascii=False).replace("</", "<\\/")
        head = f"<script>window.TL_STATIC={data};</script>\n<script src=\"{shim}\"></script>\n{extra_head}"
        return html.replace("</head>", head + "</head>", 1)

    def chart_store(html: str, api: str) -> dict:
        scan = _Scan()
        scan.feed(html)
        store = {}
        for cid, (name, fixed) in scan.charts.items():
            options: dict[str, list[str]] = {k: [str(v)] for k, v in fixed.items()}
            for control in scan.controls:
                if cid in control["charts"]:
                    options.setdefault(control["param"], [])
                    for v in control["values"]:
                        if v not in options[control["param"]]:
                            options[control["param"]].append(v)
            keys = list(options)
            combos = list(itertools.product(*[options[k] for k in keys])) or [()]
            if len(combos) > MAX_COMBINATIONS:
                combos = combos[:MAX_COMBINATIONS]
            for combo in combos:
                params = dict(zip(keys, combo))
                res = client.get(api + name, query_string=params)
                if res.status_code == 200:
                    store[_key(api + name, params)] = res.get_data(as_text=True)
        return store

    # ---- the pages
    written = 0
    for url, file in list(files.items()):
        if url == "/performance/":
            continue
        if url == perf_app:
            res = client.get(perf_app, query_string={"embed": "1"})
            html = res.get_data(as_text=True)
            data = client.get("/performance/api/data").get_data(as_text=True)
            html = relink(html, file)
            html = inject(html, file, {"/performance/api/data|[]": data}, EMBED_SCRIPT)
        else:
            res = client.get(url)
            if res.status_code != 200:
                print("skipped", url, res.status_code)
                continue
            html = res.get_data(as_text=True)
            m = re.search(r'data-api="([^"]*)"', html)
            store = chart_store(html, m.group(1)) if m else {}
            html = relink(html, file)
            html = inject(html, file, store)
            html = html.replace('<iframe id="perf-frame"', '<iframe id="perf-frame" style="min-height:900px"')
        target = out / file
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(html, encoding="utf-8")
        written += 1
    (out / "index.html").exists() or print("no home page written")

    # the Video performance menu entry opens its first page
    if "performance/length.html" in files.values():
        (out / "performance" / "index.html").write_text(
            '<meta http-equiv="refresh" content="0; url=length.html">', encoding="utf-8")

    (out / "README.txt").write_text(
        "TrendLens dashboard, saved as HTML.\n\nOpen index.html in a browser (Chrome, Edge, Firefox). No Python or internet is needed.\n"
        "Keep the folders together (assets/, sentiment/, content/, performance/, trends/). The numbers are those of the day it was saved.\n"
        "Filters work; the download buttons of the Video performance page need the live dashboard (python dashboard/app.py).\n", encoding="utf-8")

    print(f"Saved {written} pages to {out}")
    if make_zip:
        archive = shutil.make_archive(str(out.parent / "TrendLens_dashboard"), "zip", root_dir=out)
        print("Zip to send:", archive)
    return out


if __name__ == "__main__":
    export_static()
