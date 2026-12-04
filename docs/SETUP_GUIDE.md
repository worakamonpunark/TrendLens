# TrendLens setup guide (Windows and Mac)

Follow the steps in order. Each step says how to check that it worked. About 30 minutes for steps 1-6; the notebooks themselves take longer.

## What you need
- **Python 3.10 or newer** (check: `python --version`).
- **PostgreSQL 18** installed and running (needed from notebook 04 on). Windows: postgresql.org installer; Mac: Postgres.app. Remember the password you set for the `postgres` user.
- **16 GB RAM** recommended and about **10 GB free disk** (the database and its backup are over 1 GB each).
- A **Columbia LionMail** account to open the shared Drive link.

## 1. Get the project
Download the **TrendLens** folder from the shared Drive (right-click > Download, then unzip; keep the path short, for example `C:\TrendLens`).

- TrendLens folder (the `data/` folder is inside it): https://drive.google.com/drive/folders/1VP2qL3EVkdMydUO9mVvFowicv7FIpEGm?usp=sharing

## 2. Check the data folder
Inside `TrendLens`, the `data` folder must look like this:

```
data/
  youtube_videos.csv   youtube_channels.csv   youtube_categories.csv   youtube_comment_state.csv
  comments/   youtube_comments_2026-11-12.csv ... (one file per day; the 11-23 file ends in _backfill)
  raw/        2026-11-12_US_videos.json ...       (raw API files, needed by notebook 05)
  control/    control_videos.csv  control_channels.csv  control_comments.csv  control_matches.csv
```
If the control files are in a folder called `comparing videos`, rename that folder to `control`.
Check: `data\youtube_videos.csv` and `data\control\control_videos.csv` exist.

## 3. Open a terminal inside TrendLens
- **Windows:** open the `TrendLens` folder in File Explorer, click the address bar, type `cmd`, press Enter. (PowerShell or Anaconda Prompt also work.)
- **Mac:** right-click the folder > New Terminal at Folder, or `cd` to it.

Check: `dir` (Windows) or `ls` (Mac) lists `config.py`, `README.md` and `notebooks`.

## 4. Install the Python packages
```
python -m venv .venv
.venv\Scripts\activate          (Mac/Linux:  source .venv/bin/activate)
pip install -r requirements.txt
```
PowerShell may block the activate script: use `cmd` or Anaconda Prompt, or skip the venv and run only the last line.

## 5. Create `inf.env` (your private settings)
1. In the `TrendLens` folder copy `inf.env.example` and rename the copy to exactly `inf.env` (Windows: turn on View > Show > File name extensions so it does not become `inf.env.txt`; or run `copy inf.env.example inf.env`).
2. Open it in Notepad and set your PostgreSQL password: `PGPASSWORD=your_password` (no spaces, no quotes). Leave the other lines as they are.
3. If notebook 08 later cannot find `pg_dump`, remove the `#` from the `PGBIN=` line and set it to your PostgreSQL `bin` folder (Windows: `C:\Program Files\PostgreSQL\18\bin`).

`inf.env` is private: never upload it to Drive or GitHub and never paste it into a chat. It is already in `.gitignore`.

## 6. Check that everything is connected
```
python -c "import config as c; print('file exists:', (c.ROOT/'inf.env').exists()); print('host/port/user:', c.PG_HOST, c.PG_PORT, c.PG_USER); print('password set:', bool(c.PG_PASSWORD))"
python -c "import config as c, psycopg; con=psycopg.connect(**c.pg_connection_config('postgres')); print(con.execute('select version()').fetchone()[0])"
```
- First command: `file exists: True` and `password set: True`. If the password shows False, run `pip install -r requirements.txt` again.
- Second command: must print `PostgreSQL 18...`. An older version, a password error or a connection error means PostgreSQL is not ready yet (wrong version, wrong password, not running, or another port: set `PGPORT` in `inf.env`).

## 7. Run the notebooks (Way 1: build the database with the newest data)
**Option A, one command (runs 01 to 08 in order and stops at the first error):**
```
python scripts\run_all_notebooks.py
```
Options: `--from 05`, `--to 04`, `--list`, `--include-optional`. Executed copies with outputs are saved in `outputs\executed_notebooks\`; your notebooks are not changed. After a failure, fix the cause and continue with `--from <number>`.

**Option B, by hand:**
```
jupyter lab
```
Open the notebooks in `notebooks\` **in this order** and use Run > Run All Cells. Do not skip a notebook.

| # | Notebook | Needs | Notes |
|---|---|---|---|
| 1 | 01_Data_Exploration | `data/` | Python only |
| 2 | 02_Relational_Database_Design | nothing | documentation |
| 3 | 03_Schema_Validation | `data/` | about 4 million comments in memory |
| 4 | 04_PostgreSQL_Implementation | 03, PostgreSQL 18 | creates database `youtube_research` |
| 5 | 05_Final_Data_Cleaning | 03, 04, `data/raw`, PostgreSQL 18 | very long |
| 6 | 06_Data_Loading | 05 | loads the final tables |
| 7 | 07_Database_Validation | 06 | checks keys, constraints, counts |
| 8 | 08_Database_Backup_and_Handoff | 07, `pg_dump` | backup over 1 GB |

The first cell of every notebook prints the folders and settings it uses: check that each shows `exists=True` and read the `SNAPSHOT_END` line.
Optional: `notebooks/optional/TrendLens_Final_Cleaning_Pipeline.ipynb` is Aleksandra's separate cleaning notebook.

## Data period and fixed numbers
By default the notebooks use **every complete day** in `data/`. The validated baseline is 2026-11-12 to 2026-11-25; its exact counts are enforced only when you set `TRENDLENS_SNAPSHOT_END=2026-11-25` in `inf.env`. On other dates, differences are printed as `NOTE` lines and saved in `outputs\validation_reports\baseline_differences.log`: read that file after a run.

## Way 2: only need the database for analysis (about 10 minutes)
Skip steps 7 (the notebooks). Get the backup file `youtube_research_....dump` from Yiting / the shared Drive, make sure PostgreSQL 18 is running (steps 4-6 done), then:
```
python scripts\restore_db.py --dump "path\to\youtube_research_XXXX.dump"
```
It creates the database `youtube_research` and restores it with `pg_restore`. Add `--drop` to replace an existing one, or `--database <name>` for another name (then set `PGDATABASE=<name>` in `inf.env`). The data is frozen at the backup day (2026-11-26). Then connect with `analysis\insight.ipynb` or `sql\user_guide\STARTER_ANALYTICAL_QUERIES.sql` in pgAdmin. No data folder or dump is needed to connect afterwards.

Advanced: `scripts\deploy_final_db.py --csv-dir <folder with the 9 validated CSVs>` builds the same database from CSVs; it needs `comments.csv`, which only notebook 05 produces.

## If something fails
| Message | Cause and fix |
|---|---|
| `config.py not found` | Jupyter was started outside the project. Run `jupyter lab` from the `TrendLens` folder |
| `ModuleNotFoundError` | `pip install -r requirements.txt` |
| password set: False | inf.env not read: check the file name, the `PGPASSWORD=` line, and reinstall packages |
| password authentication failed | wrong password in `inf.env` |
| connection refused | PostgreSQL not running, or another port |
| `Notebook 05 needs the output of notebooks 03 and 04` | run 03 and 04 first |
| `pg_dump not found` (notebook 08) | set `PGBIN` in `inf.env` |
| out of memory in 03 or 05 | close other programs; 16 GB RAM recommended |
| Notebook 04: `DataFrame are different ... shape mismatch [left]: (36, 4) [right]: (46, 4)` (Domain CHECK) | The database `youtube_research` already holds constraints from an earlier run (36 domain + 10 cross-field CHECKs), and notebook 04 expects a fresh database. Notebook 04 now stops with a clear message in this case. Start clean: set `TRENDLENS_RESET_DB=yes` in `inf.env` and run 04 again (it deletes and rebuilds the database; remove the line afterwards), or use `python scripts\run_all_notebooks.py --reset-db`, or drop the database in pgAdmin. Do not re-run 04 on a database that notebook 04 or 05 already changed |
| an assertion or a `NOTE` about a count | read the message; do not skip cells; on non-baseline dates `NOTE` lines are expected |

## Status
Notebooks 01-04 and the first stage of 05 were run end to end. Notebooks 05 (later stages) to 08 were checked for syntax but not yet executed on a clean computer, and the backup restore on Windows is not verified. Report any failure to the team with the last lines of the error message.
