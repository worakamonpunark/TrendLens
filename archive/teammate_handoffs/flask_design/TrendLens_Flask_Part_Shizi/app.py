"""TrendLens: Flask dashboard serving six research CSVs. No API key required."""
from pathlib import Path
import csv
from flask import Flask, jsonify, render_template, send_from_directory, abort

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / 'data'
FILES = {
    'length': 'performance_by_category_length_all_countries.csv',
    'lengthCompare': 'performance_length_trending_vs_controls.csv',
    'timeAll': 'performance_upload_time_all_countries.csv',
    'timeCountry': 'performance_upload_time_by_country.csv',
    'topics': 'performance_gemini_topic_performance_core4.csv',
    'topicCompare': 'performance_topics_trending_vs_controls_core4.csv',
}
app = Flask(__name__)

@app.get('/')
def index():
    return render_template('index.html')

@app.get('/api/data')
def research_data():
    """Read CSVs on each request so replacing files updates the next page load."""
    result = {}
    try:
        for key, filename in FILES.items():
            with (DATA_DIR / filename).open(encoding='utf-8-sig', newline='') as f:
                result[key] = {'file': filename, 'rows': list(csv.DictReader(f))}
    except (OSError, UnicodeError, csv.Error):
        app.logger.exception('Could not read the research CSV files')
        return jsonify(error='Unable to read research data. Check the data folder.'), 500
    response = jsonify(result)
    response.headers['Cache-Control'] = 'no-store'
    return response

@app.get('/download/<filename>')
def download(filename):
    if filename not in FILES.values():
        abort(404)
    return send_from_directory(DATA_DIR, filename, as_attachment=True)

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=False)
