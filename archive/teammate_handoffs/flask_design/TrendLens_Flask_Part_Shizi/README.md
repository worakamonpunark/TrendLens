# TrendLens — Flask Dashboard

An English-language, YouTube-inspired research dashboard using six included CSVs.
No Gemini key, inf.env file, or database connection is needed to display these results.

## Run on Windows or macOS

Open this folder in PyCharm. Select a Python 3.10+ interpreter.
In the PyCharm terminal, run:

```sh
python -m pip install -r requirements.txt
python app.py
```

On macOS, use `python3` if `python` is unavailable.
Open http://127.0.0.1:5000 in a browser. Keep the terminal running.
Press Ctrl+C to stop the website. If port 5000 is occupied, change `port=5000`
to `port=5001` at the bottom of app.py and open port 5001 instead.
The built-in server is for local development, not public production hosting.

## Files

- app.py: Flask server, CSV reading and download routes.
- templates/index.html: page structure.
- static/style.css: red, black and white styling and responsive layout.
- static/app.js: filters, charts and interaction logic.
- data/: six final analysis CSV files, read directly by Flask.
- requirements.txt: Python dependency.

## Dashboard

Video length: trending performance and matched group distributions.
Upload timing: all-country and four-market views, weekday/hour/heatmap charts.
Content topics: topic performance and topics more common in trending videos.
Use the metric selector to switch between views and engagement.
Use About the data for methodology and sample limitations.

The app uses GET /api/data for all six datasets and GET /download/<filename>
for allowlisted CSV downloads. Chart filtering runs in the browser.

## Update the data

Replace the matching CSVs inside data/ with the same filenames and columns,
then refresh the browser. The app reads the files again on each request.
It does not run analysis, contact Gemini, or automatically query PostgreSQL.
Keep database/API credentials out of this folder when sharing the project.

## Team integration

This package contains the Video Performance section. Teammates can add their
own templates, CSVs and Flask routes to the same Flask application. Agree on
route names and CSS naming before merging; do not start three separate apps
on the same port. No teammate results have been invented in this package.

## Interpretation

Views means median average daily views since publication, not daily growth.
Engagement is interaction, not sales conversion. Missing values are not zero.
Comparison charts show observed percentage-point gaps, not causal effects or
probabilities of trending. Topic comparisons omit unclassified videos and use
matched eligible samples. Time zones are reference market zones, not the
individual creator's verified local zone. Small samples require caution.
