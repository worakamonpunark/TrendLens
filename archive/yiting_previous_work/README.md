# Yiting's previous work: data cleaning and database creation

**This folder is a reference only.** It keeps the earlier work on data cleaning and on creating the final database (Yiting Lu), so the team can see where the final design came from.

- It is **not run** by the pipeline. `scripts/run_all_notebooks.py` and notebook 08 read only `notebooks/`, never this folder.
- To build or restore the database, use `notebooks/` 01 to 08 or `scripts/restore_db.py` (see the main `README.md`).
- Files here use fixed paths (for example `/Users/1t/...`) and counts, and may not run on another computer. Do not copy them into `notebooks/`.
- The changes made to the working copies are listed in `docs/CHANGELOG.md` and `docs/CELLS_FOR_YITING.md`.

## Rules for this folder
- No passwords, API keys or `inf.env` files. (Checked on 2026-11-29 in the notebooks, the Markdown files and the JSON files: none found. Only the local path `/Users/1t` appears in the notebooks.)
- Do not edit the files; if something is reused, copy it out and adapt it to `config.py`.
- Large files: `final_handoff/04_Validated_Datasets/` (about 850 MB, `comments.csv` alone is about 810 MB) and `final_handoff/01_Database_Backup/` (the 283 MB `.dump`) duplicate data that is already in `data/` and `outputs/database_backup/`. Keep them out of the folder that is shared with the team if the size matters.

## What is here
| File or folder | What it is |
|---|---|
| `Database Engineering – Implementation Notebooks/` | Yiting's original notebooks 01 to 09 (some saved with a doubled `.ipynb.ipynb` name) and a Word note |
| `final_handoff/01_Database_Backup/` | The backup written by notebook 08 on 2026-11-26 (`.dump`, `.sha256`, manifests) |
| `final_handoff/02_Database_Design/` | Design report, data dictionaries, table schemas, keys, relationships and ERDs |
| `final_handoff/03_SQL_Scripts/` | Create tables, constraints, indexes, the temporal check and the deployment guide |
| `final_handoff/04_Validated_Datasets/` | The 9 validated CSV files, one per table |
| `final_handoff/05_Validation_Reports/` | Reports for schema validation, loading, database validation, restoration, documented exceptions and final completion |
| `final_handoff/06_Implementation_Notebooks/` | The final copies of notebooks 01 to 08 |
| `final_handoff/07_User_Guide/` | Analytical handoff, restoration guide, table guide, user guide and starter queries |
| `final_handoff/deliverable_manifest.csv`, `handoff_organization_config.json`, `README.md` | Manifest of the handoff package, its configuration and its own README |
