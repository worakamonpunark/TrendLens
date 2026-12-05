# TrendLens: YouTube Analytics for Brands

APAN 5400 Fundamentals of Data Engineering, Columbia University (MS Applied Analytics), Fall 2026.

**Question.** Among the most-viewed YouTube videos, which characteristics (category, length, posting time, tags, country) are
associated with popularity and with positive audience reception, and how can brands and creators use that? Findings are
associations, not causes.

**Data.** Daily from 2026-11-12: YouTube's "most popular" list (up to 200 videos) for **24 countries**, up to 2,000 comments per
video with a VADER sentiment score, plus **control videos** (not trending, same category, similar date and channel size).
The code uses every complete day in `data/`; the validated baseline is 2026-11-12 to 2026-11-25 (section 4).

**Links.** Web dashboard: **https://worakamonpunark.github.io/TrendLens/** · Code on GitHub: **https://github.com/worakamonpunark/TrendLens**

**Main findings so far.** All are associations, not causes, from a short window around the GTA 6 launch. Sentiment numbers: `docs/SENTIMENT_FINDINGS.md`; content numbers: the Content page of the dashboard.
1. **Gaming fills the trending lists:** it is the most common category in all 24 countries, from 44.6% of the list in Mexico to 81.5% in South Korea.
2. **Popularity is not performance:** Entertainment has the highest reach in 17 of 24 countries and Music in 7, while Music leads engagement in 11 countries and Entertainment in 8.
3. Trending videos are **not more negative** than matched control videos, and are slightly more positive (4,540 matched pairs: Trending more positive in 66% of pairs).
4. **Category matters more than trending status for sentiment:** Music is the most positive (about 21% negative comments), Gaming the most negative (about 38%).
5. About a quarter of the trending videos in the window are about **GTA 6**; most of the "negative" popular videos are GTA 6 hype and slang, which Gemini reads as positive or mixed.

**Quick start** (after the one-time install in section 2: Python packages, PostgreSQL 18, your own `inf.env`)

```bash
python scripts/restore_db.py                                                  # database from the newest .dump in outputs\database_backup\ (or: python scripts/run_all_notebooks.py to build it)
jupyter nbconvert --to notebook --execute --inplace analysis/insight.ipynb    # analysis: saves the tables to outputs/analysis/
python dashboard/app.py                                                       # dashboard: open http://127.0.0.1:5000
```

Only want to look at the dashboard? It needs just the saved tables in `outputs/analysis/`, not PostgreSQL (section 12).

**Contents:** 1 Overview and pipeline · 2 Install and run · 3 The pipeline · 4 Growing data · 5 Repository layout · 6 Final database · 7 Collecting data · 8 Data governance and AI use · 9 Known limitations · 10 Analysis questions and owners · 11 Team layers · 12 Flask dashboard, merge, GitHub

---

## 1. Overview: the pipeline, who does what, and two ways to get the database

```
  1. DATA EXTRACTION  (YouTube API)
┌──────────────────────────────────────────────┐  ┌──────────────────────────────────────────────┐
│ Top 200 trending, 24 countries, comments     │  │ Control videos (not trending)                │
│ youtube_extract.py, automated daily 9 PM ET  │  │ extraction/collect_controls.py               │
│ Roni, Worakamon Punark                       │  │ Shizi Wang                                   │
└──────────────────────────────────────────────┘  └──────────────────────────────────────────────┘
                        │                                                 │
                        └────────────────────────┬────────────────────────┘
                                                 │
                                                 ▼
┌────────────────────────────────────────────────────────────────────────────────────────────────┐
│ 2. DATA CLEANING + DATABASE DESIGN                                                             │
│ notebooks 01-08: clean, design, load, back up -> PostgreSQL `youtube_research` (9 tables)      │
│ Aleksandra Evdokimova + Candy (Yiting Lu)                                                      │
└────────────────────────────────────────────────────────────────────────────────────────────────┘
                                                 │
                                                 ▼
┌────────────────────────────────────────────────────────────────────────────────────────────────┐
│ 3. CONSOLE · AUTOMATE · REVISE   (Roni, Worakamon Punark)                                      │
│ Project foundation: config.py (all paths, dates, settings), inf.env from inf.env.example,      │
│ relative paths only, secrets and raw data kept out of GitHub (.gitignore)                      │
│ One command per stage: run_all_notebooks.py or restore_db.py (database), insight.ipynb         │
│ (checks and sets up the database, saves outputs/analysis/*.csv), dashboard (Flask)             │
│ Review of every teammate's code and re-runs after each fix                                     │
│ ▲ loops back to steps 1-2 (fix, re-run, re-load)       ▼ forward to step 4 (read-only queries) │
└────────────────────────────────────────────────────────────────────────────────────────────────┘
                                                 │
                                                 ▼
  4. INSIGHT  (analysis/insight.ipynb, sections 7-10)
┌─────────────────────┐  ┌─────────────────────┐  ┌─────────────────────┐  ┌─────────────────────┐
│ Sentiment           │  │ Content             │  │ Video performance   │  │ Trends + comparison │
│ Roni, Worakamon     │  │ Shizi + Aleksandra  │  │ Shizi               │  │ Aleksandra          │
│ Punark (section 7)  │  │ (section 8)         │  │ (section 9)         │  │ (section 10)        │
└─────────────────────┘  └─────────────────────┘  └─────────────────────┘  └─────────────────────┘
                                                 │
                                                 ▼
┌────────────────────────────────────────────────────────────────────────────────────────────────┐
│ 5. FLASK PAGES   (each person designs their own page from their insight area)                  │
│ Sentiment: Roni, Worakamon Punark · Content: Shizi + Aleksandra                                │
│ Video performance: Shizi · Trends: Aleksandra                                                  │
└────────────────────────────────────────────────────────────────────────────────────────────────┘
                                                 │
                                                 ▼
┌────────────────────────────────────────────────────────────────────────────────────────────────┐
│ 6. MERGE + STORYTELLING GUIDELINE   (Roni, Worakamon Punark)                                   │
│ One Flask dashboard (dashboard/) with the same look and rules on every page, following the     │
│ storytelling-with-data guideline of APAN 5800: claim titles, one emphasis, grey context,       │
│ one colour per meaning                                                                         │
└────────────────────────────────────────────────────────────────────────────────────────────────┘
                                                 │
                                                 ▼
┌────────────────────────────────────────────────────────────────────────────────────────────────┐
│ 7. PUBLISH ON GITHUB + FLASK DASHBOARD AS A WEB PAGE   (Roni, Worakamon Punark)                │
│ Code and result tables on GitHub; the dashboard saved as HTML and shown on GitHub Pages        │
└────────────────────────────────────────────────────────────────────────────────────────────────┘
```

Steps 1 and 2 produce the database, step 3 keeps the whole chain runnable on any computer and is where problems are
revised (an error found in the insight step goes back to step 1 or 2, is fixed, and the data is re-run and re-loaded), and
step 4 reads the database to answer the questions of section 10. In step 5 each person designs their own Flask page for their area, and in step 6 the four pages are merged into one dashboard and brought in line with the storytelling-with-data guideline (see section 12). In step 7 the project goes on GitHub and the dashboard is shown there as a web page (GitHub Pages). Details of the layers are in section 11.

Both give the same database: `youtube_research`, schema `youtube`, 9 tables. Pick one now, but **install first**: do Steps 1-7 of section 2 (programs, data, packages, `inf.env`, connection check), then run your chosen way in Step 8.

| | **Way 1. Build it with the notebooks** | **Way 2. Restore the team backup** |
|---|---|---|
| Who | The data owner; anyone who wants the newest data | Teammates who only want to analyze |
| Command | `python scripts/run_all_notebooks.py` | `python scripts/restore_db.py --dump <file.dump>` |
| You need | PostgreSQL 18, the `data/` folder (with `raw/` and `control/`), 16 GB RAM | PostgreSQL 18 and the `.dump` file from Yiting (on the Drive, not in git), put in `outputs\database_backup\` |
| Data | Every complete day in `data/` (default `TRENDLENS_SNAPSHOT_END=latest`) | Frozen at the day of the backup (2026-11-26) |
| Time | Hours (notebooks 05 and 06 are long) | About 10 minutes |

The commands above are run in Step 8 of section 2, after the install steps. Notebooks 01-03 alone (exploration and validated tables, no database) take about 30 minutes.
After either way, connecting needs no data or dump file: see Step 9.

## 2. Install and run, step by step (Windows or Mac)

Do the steps in order. After each step there is a check. About 30 minutes for steps 1-7; the notebooks take longer. Step 10 (the web page) is only for the person who publishes.
More detail and troubleshooting: **[docs/SETUP_GUIDE.md](docs/SETUP_GUIDE.md)**.

**Step 1. Install the programs**
- **Python 3.10 or newer** from python.org (Windows: tick "Add python.exe to PATH"). Check: `python --version`.
- **PostgreSQL 18** from postgresql.org (Windows installer; Mac: Postgres.app). Remember the password you set for the `postgres` user and keep port `5432`.
- 16 GB RAM and about 10 GB free disk are recommended.

**Step 2. Get the project** (choose one way)
- **Way A, GitHub (code, notebooks, result tables, dashboard):** repository [worakamonpunark/TrendLens](https://github.com/worakamonpunark/TrendLens). With git: `git clone https://github.com/worakamonpunark/TrendLens.git C:\TrendLens`. Without git: open the page, click the green **Code** button > **Download ZIP**, then unzip (keep the path short, for example `C:\TrendLens`). The raw data is not on GitHub: add it in Step 3.
- **Way B, Google Drive:** open the shared Drive with your Columbia **LionMail** account and download the project folder (right-click > Download, then unzip): [TrendLens](https://drive.google.com/drive/folders/1K6rJNVrAmP7RacUonx75LoxtKrEs-ene?usp=drive_link)

**Step 3. Put the data in place**
The data is not on GitHub (file size limits and the comment text). Download the whole data folder from the Drive: [data](https://drive.google.com/drive/folders/15pk1wCkiDO79PWBLgFcfEd4RxtmNziCL?usp=drive_link), and put it in the project folder as `TrendLens/data/`.
`TrendLens/data/` must contain `comments/`, `raw/` and `control/` plus the four `youtube_*.csv` files. If the control files are in a folder
called `comparing videos`, rename it to `control`. Check: `data\youtube_videos.csv` and `data\control\control_videos.csv` exist.
The folder layout and the columns of every file are described in **[docs/DATA_FORMAT.md](docs/DATA_FORMAT.md)**. Do not add other files (for example a README) to `data/`: notebook 05 lists every file in it.

**Step 4. Open a terminal inside the TrendLens folder**
Windows: open the folder in File Explorer, click the address bar, type `cmd`, press Enter. Mac: right-click the folder > New Terminal at Folder.
Check: `dir` (Windows) or `ls` (Mac) shows `config.py` and `notebooks`.

**Step 5. Install the Python packages**
```bash
python -m venv .venv
.venv\Scripts\activate          # Mac/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

**Step 6. Create your private settings file `inf.env`**
Copy `inf.env.example` to `inf.env` (Windows: `copy inf.env.example inf.env`), open it in Notepad and set `PGPASSWORD=your_password`
(no spaces, no quotes). Never share or commit this file.
Optional: `GEMINI_API_KEY` (free key from Google AI Studio; the same key as Assignment 4 works) is used only by the Gemini cell in section 7 of `analysis/insight.ipynb`. It calls Gemini through the `openai` package and tries the models in `GEMINI_MODELS` in order (default `gemini-3.1-flash-lite,gemini-3.5-flash-lite`). Without a key that cell skips itself. Also optional: `pip install transformers torch sentencepiece` enables the multilingual model cells (XLM-RoBERTa, `SENTIMENT_MODEL` in `inf.env`, about 1 GB downloaded the first time); without those packages that cell skips itself.

**Step 7. Check that everything is connected**
```bash
python -c "import config as c; print('file exists:', (c.ROOT/'inf.env').exists()); print('password set:', bool(c.PG_PASSWORD))"
python -c "import config as c, psycopg; con=psycopg.connect(**c.pg_connection_config('postgres')); print(con.execute('select version()').fetchone()[0])"
```
Expected: `file exists: True`, `password set: True`, and `PostgreSQL 18...`.

**Step 8. Create the database (choose Way 1 or Way 2)**

*Way 1. Build it with the notebooks.* One command runs notebooks 01 to 08 in order and stops at the first error:
```bash
python scripts/run_all_notebooks.py
```
Useful options: `--from 05` (start at notebook 05), `--to 04`, `--list` (show what would run), `--include-optional`, `--reset-db` (delete the `youtube_research` database first for a clean start; asks to confirm). Notebooks 04 and 05 change the database, so if the database already has tables, notebook 04 stops with a message. To start clean set `TRENDLENS_RESET_DB=yes` in `inf.env` (04 then deletes and rebuilds the database; remove the line afterwards) or use `--reset-db`.
Your notebooks are not changed; each executed copy with its outputs is saved in `outputs/executed_notebooks/`. If a notebook fails,
the message names the notebook and cell; open the saved copy to see the red cell, fix the cause and continue with `--from <number>`.
Leave the computer on: notebooks 05 and 06 take hours. By hand instead: `jupyter lab`, open each notebook in `notebooks/` in
numerical order and choose **Kernel > Restart Kernel and Run All Cells**.

*Way 2. Restore the team backup* (Yiting's method). Download the `.dump` file from the [Drive folder with the database backup](https://drive.google.com/drive/folders/1zuVDb01f_YA18fRUa5xM3zmzkM5UcGoF?usp=drive_link) (`youtube_research_....dump`) and put it in `outputs\database_backup\` (create the folder if it is missing; keep the `.sha256` file next to it),
make sure PostgreSQL 18 is running, then:
```bash
python scripts/restore_db.py --dump "path\to\youtube_research_XXXX.dump"
```
It creates an empty database `youtube_research`, restores the backup with `pg_restore` and prints the tables. Options: `--database <name>`
(another name; then set `PGDATABASE=<name>` in `inf.env`) and `--drop` (replace an existing database).

**How to read the `.dump` file (Way 2 in detail)**

A `.dump` is a PostgreSQL backup, not a text file: do not open it in Excel or a text editor. You *restore* it into PostgreSQL and then read the data from the database.

1. **Find the file.** Notebook 08 writes backups to `outputs/database_backup/`; the team copy is in the Drive folder `01_Database_Backup`. The name shows when it was made, `youtube_research_YYYYMMDD_HHMMSS_xxxxxx.dump` (date and time in UTC, so the last name in a sorted list is the newest). The matching `.sha256` file and the backup manifest sit beside it.
2. **Check the file is complete (optional).** Windows PowerShell: `Get-FileHash "path\to\file.dump" -Algorithm SHA256` (Mac or Linux: `shasum -a 256 file.dump`). The value must equal the one inside the `.sha256` file.
3. **Start PostgreSQL 18** and fill in `inf.env` (host, port, user, password).
4. **Restore it:** `python scripts/restore_db.py` restores the **newest** `.dump` in `outputs/database_backup` (about 10 minutes; the script prints which file it uses). To use another file or folder: `python scripts/restore_db.py --dump "path\to\file.dump"`. Add `--drop` if a database with that name exists and should be replaced. `analysis/insight.ipynb` does the same by itself (see Step 9).
5. **Read the data:** open `analysis/insight.ipynb` (section 2 shows the row count of every table, section 3 explains each table) or open `sql/user_guide/STARTER_ANALYTICAL_QUERIES.sql` in pgAdmin.

Without the script, the same restore by hand (replace the names in capitals):
```bash
createdb -U USER -h HOST -T template0 youtube_research
pg_restore -U USER -h HOST -d youtube_research --no-owner --no-privileges --single-transaction "path/to/file.dump"
```
The dump contains only the `youtube` schema with its 9 tables, keys, constraints and indexes. It needs `pg_restore` of version 18 or newer; an older version stops with `unsupported version in file header`.

**Step 9. Use the database**
`analysis/insight.ipynb` sets the database up by itself. Run section 1 (one cell, nothing to edit); it checks the database and decides:

| It finds | It does |
|---|---|
| Database ready (restored from the newest `.dump`) | nothing; go on to section 2 |
| Database missing and a `.dump` in `outputs/database_backup` | restores the **newest** `.dump` (about 10 minutes) |
| Database ready, but not restored from the newest `.dump` (for example a database built from earlier data that stops on an earlier day) | shows the last day of data in it and asks whether to replace it with the newest `.dump` (deletes the current database first; answer `no` to keep it). A database restored by `scripts/restore_db.py` remembers which `.dump` it came from, so you are not asked again until a newer file appears |
| Database missing and no `.dump` | asks `yes`/`no` before building with notebooks 01 to 08 (about an hour, needs `data/`) |
| Database half-built (fewer than 9 tables) | asks `yes`/`no` before deleting and setting it up again |

Nothing is deleted or built without a typed `yes`, and an unattended run changes nothing. The optional line `DUMP_FILE` in that cell points to a specific `.dump` file or folder.

To understand the tables, section 3 of `analysis/insight.ipynb` lists for each of the 9 tables what one row means, every column (type, key role, business definition) and 3 example rows. The text comes from `docs/handoff/DATABASE_TABLE_GUIDE.csv` and `final_data_dictionary.csv`; the columns and rows come from the live database.
Whichever way built it, the database is the same: `youtube_research`, schema `youtube`. To connect you need **no data or dump file**, only PostgreSQL running, `inf.env` and `config.py`. Open `sql/user_guide/STARTER_ANALYTICAL_QUERIES.sql` in pgAdmin, or connect from Python
with `config.py` (no password in code).

`config.py` is the only place where paths and connection settings are defined. Nothing is hard-coded to one person's computer.

**Step 10. Put the dashboard on the web (for the person who publishes; optional for everyone else)**
You need a GitHub account and the repository [worakamonpunark/TrendLens](https://github.com/worakamonpunark/TrendLens). The result is a web page that opens without Python: https://worakamonpunark.github.io/TrendLens/
1. **One time only:** on GitHub open Settings > Pages > Source and choose **GitHub Actions**. The workflow `.github/workflows/pages.yml` ("Publish dashboard") is already in the repository.
2. **Save the pages:** run `python dashboard/export_static.py` (or Task 4 of `dashboard/run_dashboard.ipynb`). It writes `outputs/dashboard_site/` (20 pages) and `outputs/TrendLens_dashboard.zip` from the tables in `outputs/analysis/`.
3. **Send them to GitHub:** in GitHub Desktop write a Summary, press **Commit to main**, then **Push origin** (or `git add outputs/dashboard_site` then `git commit -m "Update dashboard"` then `git push`).
4. **Check:** open the **Actions** tab; "Publish dashboard" turns green after 1 to 2 minutes (if it failed, press **Re-run all jobs**). Then open the web link above.
Check: the page shows the four areas and the tables of the day you saved. After a new data run repeat steps 2 to 4. The download buttons of Video performance need the live dashboard (`python dashboard/app.py`).

### Common problems

| Message or symptom | Cause and fix |
|---|---|
| Notebook 04, Domain CHECK cell: `AssertionError: DataFrame are different ... shape mismatch [left]: (36, 4) [right]: (46, 4)` | The database `youtube_research` already has constraints from an earlier run (36 domain plus 10 cross-field CHECKs), and notebook 04 can only build it from scratch. Notebooks 04 and 05 change the database, so **never re-run 04 on a database that 04 or 05 already changed**. Start clean: set `TRENDLENS_RESET_DB=yes` in `inf.env` and run 04 again (it deletes and rebuilds the database; remove the line afterwards), or run `python scripts/run_all_notebooks.py --reset-db`, or drop the database in pgAdmin (right-click > Delete (Force)). Then restart the kernel and run 04 from the top with the current notebook. |
| `RuntimeError: Database ... already contains N tables` (notebook 04) | Same cause; this is the early warning of the problem above. Same fix. |
| `password set: False` | `pip install -r requirements.txt` again (it installs `python-dotenv`) and check the `PGPASSWORD=` line in `inf.env`. |
| `Notebook 05 needs the output of notebooks 03 and 04` / `Notebook 06 needs the output of notebook 05` | Run the earlier notebooks first, in order. |
| `pg_restore: error: unsupported version` or `database already exists` (restore) | Install PostgreSQL 18 client tools and set `PGBIN` in `inf.env` to its `bin` folder; for an existing database add `--drop` or use `--database <new name>`. |
| `FileNotFoundError: ... .csv.tmp` (notebook 05, long path ending in `...\\outputs\\validation_reports\\...`) | The file path is longer than the 260 characters Windows allows; a project inside a deep OneDrive folder is the usual cause. Set `TRENDLENS_OUTPUT_DIR=C:\\TrendLensOutput` in `inf.env` (any short folder), copy the existing `outputs` folder there once (notebooks 05 to 08 need the output of 03 and 04), restart the kernel or terminal and run again. The notebooks print a warning when the path is too long. |
| `pg_dump not found` (notebook 08) | Set `PGBIN` in `inf.env` to your PostgreSQL `bin` folder. |
| `Comment coverage verification contains failed checks` (notebook 05, final comment coverage check) or another failed count after the data grew | A check compared a count with its baseline value. The current notebooks report this as a `NOTE` for any snapshot other than the baseline; if it still stops, send the failing row of the table printed above the error. |
| An assertion or a `NOTE` about a count | Read the message; do not skip cells. On a snapshot date other than the baseline, `NOTE` lines are expected (see section 4). |

More cases: [docs/SETUP_GUIDE.md](docs/SETUP_GUIDE.md), section "If something fails".

## 3. The pipeline

```
extraction/youtube_extract.py  (Roni, Worakamon Punark)     extraction/collect_controls.py  (Shizi)
        |                                                        |
   data/ (CSV + raw JSON)                                 data/control/ (CSV)
        |________________________________________________________|
                                   |
 01 explore -> 02 design -> 03 validate (old 9-table design) -> 04 create PostgreSQL schema (old)
                               |
 05 final cleaning + transformation + migration to the FINAL schema   (needs 03, 04 and PostgreSQL 18)
 06 load into PostgreSQL -> 07 validate the database -> 08 backup (pg_dump) and handoff
                               |
          PostgreSQL youtube_research (schema youtube, 9 tables, 4.38 M rows)
                               |
          analysis (section 10) -> one Flask page per person -> one merged dashboard that follows the storytelling guideline (section 12)
```

Run them with `python scripts/run_all_notebooks.py` (step 8 in section 2). Notebooks 05 to 08 are very long (hundreds of cells, many checks that assert exact numbers). If one stops on an assertion, read the message, fix the cause, and
re-run from the top of that notebook. Do not skip cells.

## 4. Growing data and the baseline

The pipeline **grows with the data**. By default (`TRENDLENS_SNAPSHOT_END=latest`) it uses every complete collection day found in `data/`
(a day counts when both its comment file and its raw JSON exist). Run it again after new files arrive and the new days are included.
Set `TRENDLENS_SNAPSHOT_END=2026-11-25` (any date) to pin a run to one day.

The first validated collection is the **baseline**: 14 days, 2026-11-12 to 2026-11-25. Notebooks 05-07 contain the exact counts of that baseline.

| Snapshot | Fixed-count checks in 05-07 |
|---|---|
| 2026-11-25 (baseline) | enforced exactly, as Yiting wrote them |
| any other date | **report** the difference (`NOTE ...` in the output and in `outputs/validation_reports/baseline_differences.log`) and continue; report text shows `[computed]` instead of baseline numbers |

The independent checks (keys, constraints, foreign keys, source-to-target totals) always run. Review `baseline_differences.log` after a run on new data.
Baseline table counts (2026-11-25): categories 32, channels 10,086, videos 19,720, channel_snapshots 10,153, trending_snapshots 53,739,
control_snapshots 3,182, comments 4,237,654 (4,376,893 rows in total), comment_states 29,691, control_matches 12,636.

## 5. Repository layout

This is the folder layout of the original project, `C:\TrendLens` (the same on the Drive and on GitHub, except the items marked "Drive only"). If your copy looks the same, every command in this README works from the project folder.

```
TrendLens/
├── README.md                       this file
├── config.py                       the only place for paths and settings (reads inf.env)
├── inf.env.example                 template for your private settings; copy it to inf.env (inf.env is never on GitHub)
├── requirements.txt                Python packages (pip install -r requirements.txt)
├── .gitignore, .gitattributes      what stays out of GitHub
├── .github/workflows/pages.yml     publishes the dashboard web page (Step 10 of section 2)
├── data/                           raw data (Drive only, not on GitHub; what to put here and the columns of every file: docs/DATA_FORMAT.md)
│   ├── youtube_videos.csv, youtube_channels.csv, youtube_categories.csv, youtube_comment_state.csv
│   ├── comments/                   youtube_comments_<date>.csv
│   ├── raw/                        <date>_<country>_videos.json   (needed by notebook 05)
│   └── control/                    control_videos.csv, control_channels.csv, control_comments.csv, control_matches.csv
├── extraction/                     youtube_extract.py (trending, daily 9 PM ET), collect_controls.py/.ipynb, youtube_extract_walkthrough.ipynb
├── notebooks/                      01 Data Exploration ... 08 Database Backup and Handoff, optional/ (final cleaning pipeline)
├── scripts/
│   ├── run_all_notebooks.py        Way 1: run notebooks 01-08 in order (one command)
│   ├── restore_db.py               Way 2: restore a finished .dump backup (the file goes in outputs\database_backup\)
│   └── deploy_final_db.py          advanced: build from the 9 validated CSVs
├── sql/
│   ├── final_schema/               01_create_tables, 02_create_constraints, 03_create_indexes, 04_temporal_diagnostic_validation
│   └── user_guide/                 STARTER_ANALYTICAL_QUERIES.sql
├── analysis/
│   ├── insight.ipynb               starter notebook: sets up the database by itself, explains the tables, one part per analysis area
│   └── gemini_topics.py, gemini_topic_comparison.py, gemini_topic_recovery.py   Gemini topic labelling used by the Sentiment part
├── dashboard/                      the merged Flask dashboard (steps 5 to 7, section 12)
│   ├── app.py, common.py, navigation.py, palette.py, export_static.py, run_dashboard.ipynb
│   ├── sentiment/, areas/          pages of Sentiment (Roni, Worakamon Punark), Content and Trends (charts.py, templates/)
│   ├── performance/                Video performance page of Shizi (its own data/, static/, templates/)
│   └── static/, templates/         shared style and page frame
├── docs/
│   ├── handoff/                    design report, ERDs, data dictionary, deployment/restoration/user guides, validation reports
│   ├── DATA_FORMAT.md              the data/ folder layout and the columns of every data file
│   ├── SETUP_GUIDE.md, CHANGELOG.md, SENTIMENT_FINDINGS.md, SENTIMENT_FLASK_NOTES.md, CELLS_FOR_YITING.md
│   └── DATABASE_REVIEW.md          history: review of the FIRST design (superseded by docs/handoff)
├── archive/                        reference only, not run by the pipeline: yiting_previous_work/, teammate_handoffs/
├── outputs/                        generated by the notebooks and scripts (safe to regenerate)
│   ├── analysis/                   result tables and figures that the dashboard reads (on GitHub)
│   ├── dashboard_site/             the dashboard saved as static HTML (on GitHub; published as the web page)
│   ├── TrendLens_dashboard.zip     the same pages in one zip
│   ├── database_backup/            the .dump backup files and .sha256 (Drive only; README.md with the link is on GitHub)
│   ├── classification_state/       saved state of the comment classification
│   ├── cleaned_data_final/, transformed_data_final/, validated_data/, validated_data_final/, data_quality_work/
│   ├── validation_reports/, exploration_reports/, final_handoff/, sql_scripts/
│   └── executed_notebooks/         copies of notebooks 01-08 after a run
└── TrendLens_final_presentation_draft.pptx
```

`data/` in detail: `youtube_videos.csv`, `youtube_channels.csv`, `youtube_categories.csv`, `youtube_comment_state.csv`, `comments/youtube_comments_<date>.csv`,
`raw/<date>_<country>_videos.json` (**needed by notebook 05**), `control/control_videos.csv`, `control_channels.csv`, `control_comments.csv`, `control_matches.csv`.

## 6. Final database (authoritative)

Database `youtube_research`, schema `youtube`: **9 tables, 101 columns, 9 primary keys, 16 foreign keys, 147 constraints (77 NOT NULL, 45 CHECK), 27 indexes**.
Tables: `categories`, `channels`, `videos`, `channel_snapshots`, `trending_snapshots`, `control_snapshots`, `comments`, `comment_states`, `control_matches`.
`comments` has the composite key `(comment_id, source, extraction_date)`; both snapshot tables carry `observed_category_id`. 160 timing inconsistencies in the source data are
kept and documented as diagnostics (`docs/handoff/validation_reports/03_Database_Validation/final_documented_exceptions.csv`).
Details: `docs/handoff/FINAL_RELATIONAL_DATABASE_DESIGN_REPORT.md`, ERDs in `docs/handoff/erd/`, table guide `docs/handoff/DATABASE_TABLE_GUIDE.csv`.

**Size:** the loaded database is over 1 GB (not 256 MB as in the original proposal); the backup file is also over 1 GB. Keep about 10 GB of free disk for notebooks 05-08.

Tested on PostgreSQL 18.6 (Mac, Postgres.app). The handoff reports state that restore on other operating systems and a fresh SQL deploy were not yet verified there;
`scripts/deploy_final_db.py` (advanced, not part of the two main ways: it needs the 9 validated CSVs, and `comments.csv` only comes from notebook 05) was tested on PostgreSQL 16 only (all tables except `comments`).

## 7. Collecting data (optional, needs a YouTube API key)

Put `YOUTUBE_KEY=...` in `inf.env` (free key from Google Cloud Console, YouTube Data API v3; quota 10,000 units per day).

```bash
python extraction/youtube_extract.py       # trending lists + comments for the 24 countries -> data/
python extraction/collect_controls.py      # control videos -> data/control/
```

`youtube_extract.py` is meant to run once a day at the same time (we use Windows Task Scheduler at 9 PM ET). A full run
takes 40 to 120 minutes. Settings (countries, comments per video, quota cap) are at the top of the script and explained in
`extraction/youtube_extract_walkthrough.ipynb`. `collect_controls.py` reads the cumulative trending files for US, CA,
GB and AU from the data folder (`data/youtube_videos.csv` and `youtube_channels.csv`), keeps its own state in `control_collection/_state/`
(not shared; it is the progress database) and writes the four `control_*.csv` files straight to `data/control/`, where the notebooks read them
(they are the files our team called "comparing videos"). No copying is needed.

**Criteria used when collecting** (settings at the top of each script; change them there, not in the notebooks)

| | Trending videos (`youtube_extract.py`) | Control videos (`collect_controls.py`) |
|---|---|---|
| Which videos | YouTube's "most popular" list, top **200** per country (`TOP_N`), for **24 countries**, once a day at about the same time | Up to **5** control videos for each trending video of **US, CA, GB, AU** (`CONTROLS_PER_VIDEO`), collected from 2026-11-15 |
| Match rule | not applicable | Same category as the trending video; published within **3 days** of it (widened to **7** if too few are found); a channel with **0.5 to 2 times** its subscribers; not on a trending list; not the same channel |
| Left out | Age-restricted videos (`EXCLUDE_AGE_RESTRICTED`) and videos whose title or tags contain `nsfw`, `porn`, `xxx`, `gore` or `18+` (`BLOCKED_WORDS`); made-for-kids videos are kept | Non-public and age-restricted videos and the same blocked words |
| Comments | Top-level comments only, up to **2,000** per video on the first pull in YouTube's "relevance" order, then only the new comments of each day; every language is kept; replies are not collected | Same: up to 2,000 top-level comments per video |
| Sentiment score | VADER, only for comments that may be English; other comments are kept without a score | Same |
| Quota | Stops pulling comments at **9,500** of the 10,000 daily units (`MAX_DAILY_QUOTA`); videos left over are caught up on the next run | Search and quota limits per day (`DAILY_SEARCH_REQUEST_LIMIT`, `DAILY_GENERAL_UNIT_LIMIT`) |
| Clock | All dates and times in New York time, plus each country's local time for posting hours | Same |

**One data folder for everything:** both scripts take the data folder from `config.py`, so `TRENDLENS_DATA_DIR` in `inf.env` moves the
extraction output and the notebooks' input together. Options of `collect_controls.py`: `--input-dir` (cumulative files; if `data/` has none, `control_collection/input/` is used as before)
and `--output-dir` (default `data/control`). If `data/control/` already holds `control_*.csv` but `control_collection/_state/` is missing, the script stops instead of overwriting them.

## 8. Data governance and AI use

* Only the official API is used, within the YouTube API Services Terms and Developer Policies.
* No commenter names or author IDs are collected or stored. Comment text is kept only for sentiment analysis; the planned
  dashboard shows aggregated results only.
* API keys and database logins live in `inf.env` (git-ignored). They are never placed in notebooks or code.

**AI and models used** (every result is a saved answer; the dashboard never calls an AI model itself)

| Tool | Used for | Where | How to read it |
|---|---|---|---|
| VADER | Quick first sentiment score of every English-looking comment, made when the comments are collected | `extraction/youtube_extract.py` | Only available score for all comments; 56% right against 73 hand labels |
| XLM-RoBERTa (`cardiffnlp/twitter-xlm-roberta-base-sentiment`, `SENTIMENT_MODEL` in `inf.env`) | The sentiment numbers we report, in many languages | `analysis/insight.ipynb`, section 7 | Leans negative: read it as a comparison between groups (trending vs control), not as the real share of negative comments |
| Gemini API (models in `GEMINI_MODELS`) | Reference labels for 500 random comments (to check the two models), summaries of the most liked comments of top videos, the kind and origin of the content of every trending video, the Gaming deep dive, and Shizi's content-format topics | `analysis/insight.ipynb` sections 7 and 9, `analysis/gemini_topics*.py` | Saved after every batch; shown on the dashboard with the label "Gemini API result". An AI summary describes the comments it read, not all viewers |

## 9. Known limitations

* Trending lists are a sample of popular videos, not all of YouTube; control videos are matched on category,
  publication date and channel size only. Differences between the groups are associations, not causes.
* View, like and comment counts of a video are global, so the same video shows the same numbers in every country list.
  Do not add them across countries (see the review document for the recommended view).
* VADER scores English comments only (plus very short Latin-script ones). About 44% of trending comments and 28% of control
  comments have no sentiment score; compare sentiment only among scored comments and report the coverage.
* `channel_snapshots` currently holds one observation per channel; the weekly channel refresh is not implemented.

## 10. Analysis questions and who owns them

Once the data is loaded into PostgreSQL (and the summaries into MongoDB), each team member answers their own set of
questions and designs **their own Flask page** (step 5). The four pages are then merged into one dashboard and made consistent with the storytelling guideline (step 6, section 12).
Findings are reported as associations, not causes (section 9).

| Area | Owner | Questions |
|---|---|---|
| **Sentiment analysis** | Roni, Worakamon Punark | Which characteristics relate to more positive comment sentiment, and does this differ by category, length or country? What do audiences in different categories talk about most? Which popular videos have high views but negative sentiment? |
| **Content analysis** | Shizi and Aleksandra | Which kinds of content are the most popular, and which products or brands mentioned in titles, tags or descriptions appear in high-engagement videos? Which category has the highest average views, and which has the highest engagement rate (likes plus comments, divided by views)? |
| **Video performance** | Shizi | Which video length performs best (under 1 minute, 1-5, 5-20, 20+ minutes), and is the answer the same across categories? On which day of the week and hour of the day (local time) were the best-performing videos uploaded? Which tags and keywords appear most often in high-performing videos? |
| **Trends and comparison** | Aleksandra | How long do videos stay on the popular list, and which categories, lengths or creators stay longest? Which videos or categories rise or fall in rank from day to day, and which are new entrants? Which keywords and topics newly appear or grow during the collection period? How do the US, Canada, the UK and Australia differ in popular categories, video length and engagement? Which videos and creators appear in more than one country, and which in only one? |

**Working rules so the pages can be merged**

* Read data only from the shared PostgreSQL database (`youtube` schema); use `config.py` for the connection and never write a
  password in code.
* **Start in `analysis/insight.ipynb`: section 6 is the analysis overview** (live numbers on what the data covers, a map of the four areas and the shared rules), then **sections 7 to 10 are one part per area** (7 Sentiment: Roni, Worakamon Punark; 8 Content: Shizi and Aleksandra; 9 Video performance: Shizi; 10 Trends and comparison: Aleksandra). Each part has its questions, the tables to use, runnable starter queries and an empty cell for your own work. Work only in your own part; save results with `save_table(df, "topic", area="sentiment")`, which writes `outputs/analysis/<area>_<topic>.csv` (area = `overview`, `sentiment`, `content`, `performance` or `trends`, e.g. `sentiment_by_comment_length.csv`); saving the same name again replaces the file, and the previous version is first kept in `outputs/analysis/old/` with the date and time. The overview table is saved automatically as `overview_data_coverage.csv`. Move your part into your own notebook under `analysis/<area>/` when it grows.
* Keep each person's work in its own part so nothing overlaps when the pages are merged: queries and notebooks in `analysis/insight.ipynb` (sections 7 to 10), and the page in `dashboard/<area>/` (`dashboard/sentiment/`, `dashboard/areas/` for Content and Trends, `dashboard/performance/`).
* Views, likes and comments are global per video: do not add them across countries (see section 9).
* Trending vs. control comparisons are valid only for the matched videos **and for the same days in both groups** (trending has more days of data than control, so check the number of days of each group first and keep only the days present in both; then choose the method that fits the question: one number per video with mean and median, matched pairs, same video age, or a per-day trend; see section 5 of `analysis/insight.ipynb`); report sentiment coverage next to any sentiment result.
* **Scope: focus on the 4 main countries (US, CA, GB, AU) in every topic** (they have the control videos). If adding the other
  countries makes a point clearer, add it as an extension (for example popular video types per country, videos in more than
  one country, days on the popular list), but not where control or language gets in the way (comment sentiment: VADER scores
  English only; use one method for all countries and show the share of English comments). All-country tables compare only the days
  all countries have, show days and counts per country, and are saved with `_all_countries` at the end of the topic
  (`performance_by_category_all_countries.csv`).
* The listed questions are a starting point: any other insight that helps the story can be added in your part, with the same rules.
* Code format: no fixed numbers, dates or paths (take them from the data or `config.py`), one value per video before comparing
  groups, and note the days and counts behind every result.

## 11. Team and process layers

The project runs in seven layers. Each layer takes the output of the one before it.

| Layer | What it does | Where it lives | Owners |
|---|---|---|---|
| **1. Data extraction** | Collects the top 200 trending videos of 24 countries, their channels and comments (trending data), run automatically every day at 9 PM ET by Windows Task Scheduler, and the control videos (control data) from the YouTube API | `extraction/` | Roni, Worakamon Punark (trending data) · Shizi Wang (control videos) |
| **2. Data cleaning and database design** | Cleans the collected data and designs the final PostgreSQL database: nine tables, keys, constraints and the loading rules | notebooks 01 to 08 (design, schema validation, cleaning, loading, backup); earlier work of Yiting for reference only: `archive/yiting_previous_work/` | Yiting Lu (final database design, final cleaning) · Aleksandra Evdokimova (cleaning pipeline) |
| **3. Streamlined process** | Makes the whole chain run on any computer and prepares the project for GitHub: one settings file (`config.py`) for every path, date and count (no hard-coded paths), `inf.env` made from `inf.env.example` (each person's own database login and keys; never uploaded), `.gitignore` that keeps raw data, comments, backups and secrets out of the repository; one command to run all notebooks, two ways to get the database (build or restore); the starter notebook `insight.ipynb`, which checks the database and sets it up by itself and saves every result table to `outputs/analysis/`; the Flask dashboard, which reads those same tables through the same `config.py` path (`OUTPUT_DIR`); and a review of the code written by everyone | `config.py`, `inf.env.example`, `.gitignore`, `scripts/`, `analysis/insight.ipynb`, `dashboard/common.py`, this README, `docs/` | Roni, Worakamon Punark, with the code of every team member reviewed |
| **4. Insight** | Connects to the database and answers the analysis questions of section 10 | `analysis/insight.ipynb`, `sql/user_guide/` | Roni, Worakamon Punark · Shizi Wang · Aleksandra Evdokimova (analysis) |
| **5. Flask pages** | Each person designs their own Flask page for their insight area, reading the tables saved in `outputs/analysis/` (Shizi's page is his own app, the others are built from the saved tables) | `dashboard/sentiment/`, `dashboard/areas/` (Content and Trends), `dashboard/performance/` (Shizi) | Roni, Worakamon Punark (Sentiment) · Shizi Wang (Video performance, Content) · Aleksandra Evdokimova (Content, Trends) |
| **6. Merge and storytelling guideline** | Puts the four pages in one Flask dashboard and makes them follow the storytelling-with-data guideline of APAN 5800 (section 12) | `dashboard/` (`app.py`, `palette.py`, `navigation.py`, `static/`, `run_dashboard.ipynb`), `docs/CHANGELOG.md` | Roni, Worakamon Punark, with the owners of each page |
| **7. GitHub and web page** | Puts the code and the result tables on GitHub and shows the dashboard there as a web page: `dashboard/export_static.py` saves the dashboard as HTML and a GitHub Actions workflow publishes it with GitHub Pages (section 12) | `.github/workflows/pages.yml`, `dashboard/export_static.py` | Roni, Worakamon Punark |

**How `insight.ipynb` is set up for the rest of the team (layer 3 work for layer 4):**
1. **One folder, no GitHub needed.** Share the `TrendLens` folder (without `inf.env` and `outputs/`) and put the newest `.dump` (and its `.sha256`) in `outputs/database_backup`. Keep the path short, for example `C:\TrendLens`.
2. **Each person makes their own `inf.env`** by copying `inf.env.example` and typing their own PostgreSQL password. The password is never in the notebook or in the shared folder.
3. **Open `analysis/insight.ipynb`** (Jupyter Lab from the project folder, or PyCharm with the project's Python interpreter) and run section 1. It finds the database, restores the newest `.dump` if the database is missing, and asks before anything slow or destructive.
4. **No hard-coded values.** Connection, database name, schema and paths come from `config.py`; the notebook finds `config.py` itself, so it runs from any folder on any computer.
5. **Read-only queries.** The `query()` helper opens a read-only connection, so analysis cannot change the data.
6. **Results are saved with one naming rule.** `save_table(df, "topic", area="sentiment")` writes `outputs/analysis/<area>_<topic>.csv` (area = `overview`, `sentiment`, `content`, `performance`, `trends`). Saving the same name again keeps the previous file in `outputs/analysis/old/` with the date and time, so a wrong run never destroys a good result.
7. **Trending vs control is compared fairly.** Trending has more days of data than control, so the notebook shows the number of days of each group first, compares on the days both have (one value per video, mean and median), and lists the other methods (matched pairs, same video age, per-day trend) to choose from by question.
8. **Extraction uses the same folders** (layer 1 to layer 2 without copying): `extraction/youtube_extract.py` writes to the data folder of `config.py` (`data/`), and `extraction/collect_controls.py` reads from it and writes the control files to `data/control/`. `TRENDLENS_DATA_DIR` in `inf.env` moves them all together.

**What is in `analysis/insight.ipynb`, section by section**

| Section | What it does |
|---|---|
| (top) | connects to the database with `config.py`; helper cell with `save_table` and `LATEST_TRENDING` (run once) |
| 1. Is the database ready? | one cell checks the database and sets it up if needed (restore the newest `.dump`, or ask before building), and offers to replace a database that is not from the newest `.dump` |
| 2. Tables and row counts | row count of every table |
| 3. What is in each table? | overview of the 9 tables, then every column with type, key role and meaning, plus 3 example rows |
| 4. Example queries | starter queries, including trending vs control on the common days |
| 5. Reminders | rules for correct analysis (global views per video, associations not causes, same days for control vs trending, and the methods to choose from) |
| 6. Analysis overview | live numbers on what the data covers (saved as `overview_data_coverage.csv`), a map of the four areas, shared rules |
| 7. Sentiment (Roni, Worakamon Punark) | questions and six groups of cells, each with its own heading and a comment block in every cell: 7.1 settings and scope (4 countries, languages), 7.2 trending vs control overview (per day, common days), 7.3 method check (VADER vs a multilingual model vs Gemini on a sample, plus hand labels), 7.4 trending vs control (VADER, then again with XLM-RoBERTa on 10 random comments per video, with a 95% interval for the difference), 7.5 Top 1 YouTuber and the longest-lasting and most viewed videos with an AI summary of what people talk about, 7.6 your own analysis (top 5 categories and video length, trending vs control, comment length, popular videos with negative sentiment, themes per category) |
| 8. Content (Shizi and Aleksandra) | questions, starter queries, space to work |
| 9. Video performance (Shizi) | questions, starter queries, space to work |
| 10. Trends and comparison (Aleksandra) | questions, starter queries, space to work |

Each person works only in their own part (7 to 10), so changes do not overlap.

Flow: **1 Extraction** -> **2 Cleaning and database design** -> **3 Streamlined process (build or restore the database)** -> **4 Insight** -> **5 Flask pages (one per person)** -> **6 Merge and storytelling guideline**.

## 12. The Flask dashboard: steps 5, 6 and 7

**Step 5. Each person designs their own Flask page.** After the insight step, every owner turns their analysis into a page of the dashboard: Sentiment (Roni, Worakamon Punark), Content (Shizi and Aleksandra), Video performance (Shizi) and Trends and comparison (Aleksandra). Every page reads only the tables saved by `insight.ipynb` in `outputs/analysis/` (Video performance also has a copy of its six tables in `dashboard/performance/data/`), so the dashboard never writes to the database.

**Step 6. Merge the pages and follow the storytelling guideline.** The four pages are merged into one dashboard (`dashboard/`, one menu, one palette) and changed to follow the storytelling-with-data guideline of the APAN 5800 class:

| Guideline | What we did |
|---|---|
| A title that says what to see (a claim), not only a topic | Every chart title is a claim written in Python from the saved table, with the measure and scope in a small line under it. The wording is "associated with", never "because". A claim is checked against the CSV it comes from |
| One thing stands out | Only the bars or slices the claim is about are drawn in a strong colour (the darkest TrendLens red, or the category's own colour); the rest are grey. Charts that rank one series colour the top 3 in a red gradient, and a tie across the top-3 line stays grey |
| The same thing keeps the same colour | Trending is TrendLens red and control near-black on every page; each country (US, CA, GB, AU) and each main category keeps its colour on every chart; negative sentiment is brick orange so it is not confused with the red of trending |
| Order helps reading | Groups without a natural order are sorted from largest to smallest; lengths, days and dates keep their natural order |
| Be honest about small samples | A group with fewer than 30 videos is not faded: it stays visible, is drawn with diagonal stripes and shows its n, and a claim never names it as the winner |
| Less clutter, direct labels | Values are written on the bars, legends are short or replaced by names on the chart, grid lines are light |

**Where the design is written**

| What | File |
|---|---|
| All colours (trending, control, sentiment, countries, categories, the red ramp, grey) | `dashboard/palette.py` |
| Claim titles, chart layout, striped small groups, top-3 gradient | `dashboard/sentiment/charts.py` (`claim`, `base_layout`, `hatched`, `rank_colors`) |
| Rules of each Sentiment chart and the numbers in its claim | `dashboard/sentiment/charts.py` |
| Headline findings and cards of the Sentiment pages | `dashboard/sentiment/__init__.py` |
| Fixed text of the Sentiment pages | `dashboard/sentiment/templates/sentiment/*.html` |
| Charts and claims of Content and Trends | `dashboard/areas/charts.py` |
| Lead, scope and notes of the Content and Trends pages | `dashboard/areas/__init__.py` |
| Colours of tags and tick lists on the pages | `dashboard/static/dashboard.css` |
| Menu, owners and status of the four areas | `dashboard/navigation.py` |
| Start the dashboard (run the cells in order) and save the pages as static HTML (`export_static()`) | `dashboard/run_dashboard.ipynb`, `dashboard/export_static.py` |
| History of every change | `docs/CHANGELOG.md` (steps 105 and 111 for the colours and the guideline) |

**Step 7. GitHub and the dashboard as a web page.** The repository keeps the code and the saved result tables (`outputs/analysis/`, about 7 MB); raw data, comments, backups and secrets stay out (`.gitignore`). To show the dashboard as a web page: (1) run `python dashboard/export_static.py` (or Task 4 of `dashboard/run_dashboard.ipynb`), (2) commit and push the folder `outputs/dashboard_site/`, (3) the workflow `.github/workflows/pages.yml` publishes that folder with GitHub Pages, and the dashboard opens at `https://worakamonpunark.github.io/TrendLens/` without Python. One-time setup on GitHub: Settings, Pages, Source = GitHub Actions. The page shows the tables of the day it was saved; the charts and filters work, and the download buttons of Video performance need the live dashboard.

**How to run it (Windows or Mac, from the project folder, after Step 7 of section 2)**

| What | Command | Result |
|---|---|---|
| Insight, all sections, saves every table to `outputs/analysis/` | `jupyter nbconvert --to notebook --execute --inplace analysis/insight.ipynb`, or open `analysis/insight.ipynb` in PyCharm or Jupyter and Run All | The CSV tables and figures the dashboard reads. Needs the database (Step 8 or 9 of section 2) |
| Dashboard, live | `python dashboard/app.py`, then open http://127.0.0.1:5000 (another port: set `DASHBOARD_PORT`) | The four areas with all filters |
| Dashboard, in a notebook | open `dashboard/run_dashboard.ipynb` and run Tasks 1 to 3 in order | Checks every page and chart, then starts the server and gives the link |
| Dashboard, saved as HTML | `python dashboard/export_static.py`, or Task 4 of `dashboard/run_dashboard.ipynb` | `outputs/dashboard_site/index.html` and `outputs/TrendLens_dashboard.zip`, opened without Python |

The dashboard needs only the saved tables, not PostgreSQL, so teammates who did not run the insight can run it as long as `outputs/analysis/` is in the folder. History of every change: `docs/CHANGELOG.md` (steps 72 to 111).

**Where we are.** Steps 1 to 6 are done: Sentiment, Content and Trends follow the guideline and their claims were checked against the CSVs. The Video performance page is still Shizi's own design, shown unchanged inside the common menu; before the final version we agree with Shizi how far to align it (colours from `palette.py`, striped small groups, claim titles) and check its numbers against his six CSVs. Step 7 is done: the code is on GitHub and the dashboard is live as a web page at https://worakamonpunark.github.io/TrendLens/ (it updates when `outputs/dashboard_site/` is pushed).

**After a new data run.** Run `analysis/insight.ipynb` up to the saved tables, restart Flask and run the dashboard notebook again. Titles and claims are built from the tables, so they update by themselves; look at them once to make sure the sentence still matches the chart (for example a tie, or a group that became too small).

