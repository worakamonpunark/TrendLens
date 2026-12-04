"""
TrendLens - one place for every path and connection setting.

Every notebook and script imports this file, so nothing else contains a path that only works on
one computer.  Folders are found relative to THIS file, so the project runs wherever it is cloned.

Folder layout (created automatically where needed)
    data/                 trending extraction output   (youtube_*.csv, comments/, raw/)
    data/control/         control (non-trending) videos (control_*.csv)
    outputs/              everything the notebooks generate (can be deleted and regenerated;
                          another place can be set with TRENDLENS_OUTPUT_DIR)
        exploration_reports/   notebook 01
        validation_reports/    notebooks 03 to 08
        validated_data/        notebook 03  (first design)
        validated_data_final/  notebook 05  (final design) -> loaded into PostgreSQL by notebook 06
        cleaned_data_final/    notebook 05
        sql_scripts/           notebooks 04 and 05
        database_backup/       notebook 08  (PostgreSQL dump)
        final_handoff/         notebook 08

Settings you may want to change live in the file  inf.env  (copy inf.env.example to inf.env).
Optional: set TRENDLENS_DATA_DIR in inf.env to read the data from another folder
(for example a shared OneDrive / Google Drive folder, or the small sample data).
"""
import os
import re
try:
    from numpy import bool_ as np_bool
except ImportError:     # numpy is installed with requirements.txt
    np_bool = bool
from pathlib import Path

ROOT = Path(__file__).resolve().parent

try:                                    # inf.env is optional; real environment variables also work
    from dotenv import load_dotenv
    load_dotenv(ROOT / "inf.env")
except ImportError:
    pass

# ----------------------------------------------------------------------------- data folders
DATA_DIR = Path(os.getenv("TRENDLENS_DATA_DIR") or ROOT / "data")
COMMENTS_DIR = DATA_DIR / "comments"          # one comment file per collection day
RAW_DIR = DATA_DIR / "raw"                    # raw API responses (JSON), one per day and country
CONTROL_DIR = DATA_DIR / "control"            # control_videos / channels / comments / matches

# ----------------------------------------------------------------------------- generated folders
OUTPUT_DIR = Path(os.getenv("TRENDLENS_OUTPUT_DIR") or ROOT / "outputs")
EXPLORATION_DIR = OUTPUT_DIR / "exploration_reports"
REPORTS_DIR = OUTPUT_DIR / "validation_reports"
VALIDATED_DIR = OUTPUT_DIR / "validated_data"
SQL_DIR = OUTPUT_DIR / "sql_scripts"

# Windows cannot open a path longer than 260 characters. The longest file the notebooks write is
# about 170 characters below the output folder, so a long output folder makes notebook 05 fail with
# "FileNotFoundError ... .csv.tmp". Point TRENDLENS_OUTPUT_DIR (inf.env) to a short folder instead.
_LONGEST_OUTPUT_FILE = 175
if os.name == "nt" and len(str(OUTPUT_DIR)) + _LONGEST_OUTPUT_FILE > 259:
    import warnings
    warnings.warn(
        f"The output folder path is {len(str(OUTPUT_DIR))} characters long; Windows stops at 260 for a file path. "
        "Set TRENDLENS_OUTPUT_DIR in inf.env to a short folder, for example C:\\TrendLensOutput.",
        stacklevel=2,
    )

# ----------------------------------------------------------------------------- PostgreSQL
PG_HOST = os.getenv("PGHOST", "localhost")
PG_PORT = int(os.getenv("PGPORT", "5432"))
PG_USER = os.getenv("PGUSER") or ("postgres" if os.name == "nt" else os.getenv("USER")) or "postgres"
PG_PASSWORD = os.getenv("PGPASSWORD", "")      # psql / pg_dump / psycopg all read PGPASSWORD from the environment
PG_DATABASE = os.getenv("PGDATABASE", "youtube_research")   # the project database (notebook 04 creates it)
PG_SCHEMA = os.getenv("PGSCHEMA", "youtube")
# Notebook 04 refuses to run on a database that already holds tables. TRENDLENS_RESET_DB=yes lets it delete and rebuild it.
RESET_DB = os.getenv("TRENDLENS_RESET_DB", "").strip().lower() in ("yes", "true", "1")


def pg_connection_config(dbname="postgres"):
    """Keyword arguments for psycopg.connect().  The password is only added when one is set."""
    cfg = {"host": PG_HOST, "port": PG_PORT, "user": PG_USER, "dbname": dbname, "connect_timeout": 10}
    if PG_PASSWORD:
        cfg["password"] = PG_PASSWORD
    return cfg


# ----------------------------------------------------------------------------- data snapshot
# The database notebooks (05 to 08) compare their results with the numbers of the first validated
# collection (the baseline). By default the data is read up to the latest collected day and a
# difference from the baseline is reported as a note, not as an error. Set TRENDLENS_SNAPSHOT_END
# (inf.env) to a date to stop the data at that day; when it equals the baseline end date, the
# baseline numbers are enforced exactly.
BASELINE_END_DEFAULT = "2026-11-25"      # last day of the first validated collection (the baseline)
_DATED_NAME = re.compile(r"(?:^|_)(\d{4}-\d{2}-\d{2})(?:_|\.|$)")


def _dates_in(folder):
    found = set()
    if folder.exists():
        for f in folder.iterdir():
            m = _DATED_NAME.search(f.name)
            if m:
                found.add(m.group(1))
    return found


def latest_data_date():
    """Newest COMPLETE collection day: the newest date present in both the daily comment files and the raw JSON files
    (if one of the two folders is missing, the other one decides). None if there is no dated file at all."""
    per_folder = [max(d) for d in (_dates_in(COMMENTS_DIR), _dates_in(RAW_DIR)) if d]
    return min(per_folder) if per_folder else None


# Default: use every complete day found in data/, so the pipeline grows with the data.
# TRENDLENS_SNAPSHOT_END=2026-11-25 (any date) pins the run to that day, e.g. to reproduce the validated baseline exactly.
_requested = os.getenv("TRENDLENS_SNAPSHOT_END") or "latest"
SNAPSHOT_END_DATE = (latest_data_date() or BASELINE_END_DEFAULT) if _requested.lower() == "latest" else _requested


def in_snapshot(file_name):
    """True when a dated source file (a daily comment file or a raw JSON file) belongs to the snapshot."""
    match = _DATED_NAME.search(Path(file_name).name)
    return match is None or match.group(1) <= SNAPSHOT_END_DATE


def apply_snapshot_cut(df):
    """Drop rows collected after the snapshot date (tables that carry an extraction_date column)."""
    if "extraction_date" in df.columns:
        return df[df["extraction_date"].astype("string") <= SNAPSHOT_END_DATE].reset_index(drop=True)
    return df


# ----------------------------------------------------------------------------- PostgreSQL command-line tools
EXE_SUFFIX = ".exe" if os.name == "nt" else ""
PG_BIN_DIR = os.getenv("PGBIN", "")            # folder with pg_dump, pg_restore, psql (notebook 08)


def pg_bin_candidates(major_version):
    """Folders to search for pg_dump / pg_restore / psql, most specific first (any operating system)."""
    folders = []
    if PG_BIN_DIR:
        folders.append(Path(PG_BIN_DIR))
    v = major_version
    folders += [
        Path(f"C:/Program Files/PostgreSQL/{v}/bin"),                       # Windows installer
        Path(f"/Applications/Postgres.app/Contents/Versions/{v}/bin"),     # macOS Postgres.app
        Path("/Applications/Postgres.app/Contents/Versions/latest/bin"),
        Path(f"/opt/homebrew/opt/postgresql@{v}/bin"),                      # macOS Homebrew
        Path(f"/usr/local/opt/postgresql@{v}/bin"),
        Path(f"/usr/lib/postgresql/{v}/bin"),                               # Debian / Ubuntu
        Path("/opt/homebrew/bin"),
        Path("/usr/local/bin"),
    ]
    return folders


def make_dirs():
    """Create the output folders the notebooks expect (safe to call repeatedly)."""
    for folder in [OUTPUT_DIR, EXPLORATION_DIR, REPORTS_DIR, VALIDATED_DIR, SQL_DIR]:
        folder.mkdir(parents=True, exist_ok=True)


# ----------------------------------------------------------------------------- MongoDB (serving layer, planned)
MONGO_URI = os.getenv("MONGO_URI", "")        # keep the real value in inf.env, never in the code


# ----------------------------------------------------------------------------- Gemini API (optional, analysis/insight.ipynb section 7)
# Used only to label a SAMPLE of comments as a second opinion next to the VADER score. It uses the OpenAI-compatible
# endpoint of Gemini (the same setup as Assignment 4: the `openai` package with another base_url). Without a key the
# Gemini cell skips itself and everything else still runs. Keep the real key in inf.env, never in the code.
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_BASE_URL = os.getenv("GEMINI_BASE_URL", "https://generativelanguage.googleapis.com/v1beta/openai/")
# Model names to try in order (a failing one is skipped). Same two names as Assignment 4; change them in inf.env if they stop working.
GEMINI_MODELS = [m.strip() for m in (os.getenv("GEMINI_MODELS") or os.getenv("GEMINI_MODEL")
                                      or "gemini-3.1-flash-lite,gemini-3.5-flash-lite").split(",") if m.strip()]
GEMINI_REQUESTS_PER_MINUTE = int(os.getenv("GEMINI_REQUESTS_PER_MINUTE", "10"))   # stay under the free-tier limit

# Multilingual sentiment model (optional; section 7 of analysis/insight.ipynb). It runs on your computer through the
# `transformers` package (with `torch` and `sentencepiece`) and is downloaded once from Hugging Face the first time (about 1 GB). Without the packages
# that cell skips itself. Any model with positive / neutral / negative labels works; the default knows about 8 languages.
SENTIMENT_MODEL = os.getenv("SENTIMENT_MODEL", "cardiffnlp/twitter-xlm-roberta-base-sentiment")


def show():
    """Print the resolved folders - handy as the first cell of a notebook."""
    for name in ["ROOT", "DATA_DIR", "COMMENTS_DIR", "CONTROL_DIR", "OUTPUT_DIR"]:
        path = globals()[name]
        print(f"{name:13s} {path}   exists={path.exists()}")
    mode = "baseline: all fixed-count checks enforced" if IS_BASELINE else "NOT the baseline: fixed-count checks only report differences"
    print(f"{'SNAPSHOT_END':13s} {SNAPSHOT_END_DATE}   ({mode}; baseline = {BASELINE_END})")

# ----------------------------------------------------------------------------- baseline-aware checks
# Notebooks 05-07 were written against the data of one day (BASELINE_END). Their fixed numbers are kept for
# that baseline and checked exactly. For any other snapshot the same checks only REPORT the difference
# and let the run continue, and fixed numbers in report text are replaced by "[computed]".
BASELINE_END = BASELINE_END_DEFAULT
IS_BASELINE = SNAPSHOT_END_DATE == BASELINE_END
_NOTED = set()


def _note(message):
    if message not in _NOTED:
        _NOTED.add(message)
        print(f"NOTE (snapshot {SNAPSHOT_END_DATE}, baseline {BASELINE_END}): {message}")
        try:
            REPORTS_DIR.mkdir(parents=True, exist_ok=True)
            with open(REPORTS_DIR / "baseline_differences.log", "a", encoding="utf-8") as log:
                log.write(f"{SNAPSHOT_END_DATE}\t{message}\n")
        except OSError:
            pass


def same(actual, expected):
    """actual == expected. On the baseline snapshot: exact. On another snapshot: a difference is reported, not enforced."""
    result = actual == expected
    if IS_BASELINE:
        return result
    if isinstance(result, (bool, np_bool)):
        if not result:
            _note(f"value {actual!r} differs from the baseline value {expected!r}")
        return True
    return result


def cmp(actual, op, expected):
    """actual <op> expected with the same rule as same(). op is one of  <=  >=  <  >  !=."""
    import operator
    result = {"<=": operator.le, ">=": operator.ge, "<": operator.lt, ">": operator.gt, "!=": operator.ne}[op](actual, expected)
    if IS_BASELINE:
        return result
    if isinstance(result, (bool, np_bool)):
        if not result:
            _note(f"value {actual!r} is outside the baseline limit {op} {expected!r}")
        return True
    return result


class _SoftInt(int):
    """A baseline number used as an expected value. Equal to anything when the snapshot is not the baseline."""
    def __eq__(self, other):
        if int.__eq__(self, other) is True:
            return True
        _note(f"value {other!r} differs from the baseline value {int(self)!r}")
        return True

    def __ne__(self, other):
        return not self.__eq__(other)

    __hash__ = int.__hash__


_SOFT_NUMBERS = set()


def exp(number):
    """An expected number from the baseline snapshot (plain int on the baseline, tolerant otherwise)."""
    if IS_BASELINE:
        return number
    _SOFT_NUMBERS.add(int(number))
    return _SoftInt(number)


def match(expected, actual):
    """Row-wise 'expected equals actual' for two table columns.
    On another snapshot, rows whose expected value is a baseline number (see exp) are not enforced."""
    result = expected.eq(actual)
    if IS_BASELINE:
        return result
    return result | expected.isin(_SOFT_NUMBERS)


_COMMA_NUMBER = re.compile(r"(?<![\w.])\d{1,3}(?:,\d{3})+(?:\.\d+)?(?![\w.])")


def txt(text):
    """Report text. Numbers that describe the baseline data are shown only on the baseline snapshot."""
    if IS_BASELINE:
        return text
    return _COMMA_NUMBER.sub(lambda m: m.group(0) if m.group(0) in ("100,000", "1,000,000") else "[computed]", text)


# ----------------------------------------------------------------------------- backups
def find_latest_dump(folder=None):
    """Newest backup (.dump) in a folder (default: outputs/database_backup), or None.
    Backups are named youtube_research_YYYYMMDD_HHMMSS_xxxxxx.dump, so the newest is found by the date and
    time in the name (a copied file keeps it); a file without them is ranked by its modified time."""
    import re
    folder = Path(folder) if folder else OUTPUT_DIR / "database_backup"
    if not folder.is_dir():
        return None

    def key(path):
        found = re.search(r"(\d{8})_(\d{6})", path.name)
        return (1, found.group(1) + found.group(2), path.stat().st_mtime) if found else (0, "", path.stat().st_mtime)

    dumps = [path for path in folder.glob("*.dump") if path.is_file()]
    return max(dumps, key=key) if dumps else None

