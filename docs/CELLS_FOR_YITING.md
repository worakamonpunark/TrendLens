# Exact cells for Yiting to fix
Cell numbers are 0-based positions in the ORIGINAL notebooks (Jupyter shows them 1-based: add 1 if you count that way).
Pseudo-markdown = a code cell whose text is a heading/prose and raises SyntaxError on Run All; change cell type to Markdown.

## 05_Final_Data_Cleaning.ipynb
- Pseudo-markdown code cells to convert to Markdown (101): 0, 1, 4, 9, 15, 19, 24, 33, 41, 61, 68, 69, 70, 82, 83, 100, 101, 105, 106, 110, 111, 119, 120, 129, 136, 137, 138, 150, 151, 164, 165, 183, 184, 196, 204, 205, 208, 209, 216, 217, 219, 221, 223, 225, 227, 230, 231, 237, 239, 243, 247, 252, 253, 257, 263, 272, 280, 285, 292, 300, 311, 314, 318, 323, 330, 335, 340, 346, 352, 359, 365, 372, 379, 389, 398, 404, 414, 421, 428, 435, 442, 444, 446, 448, 452, 454, 456, 458, 460, 462, 464, 470, 472, 474, 476, 478, 480, 482, 484, 486, 488
- Unfinished/unparsable draft cells to delete (1): cell 465 ('# ==========================================================')
- Mac/path-specific lines:
  - cell 3: `PROJECT_DIR = Path("/Users/1t/Desktop/2")`
  - cell 7: `PROJECT_DIR = Path("/Users/1t/Desktop/2")`
  - cell 7: `RAW_DATA_DIR = Path("/Users/1t/Desktop/data")`
  - cell 301: `PROJECT_DIR = Path("/Users/1t/Desktop/2")`
  - cell 455: `PROJECT_DIR = Path("/Users/1t/Desktop/2")`
  - cell 455: `DB_HOST = "localhost"`
  - cell 455: `DB_USER = getpass.getuser()`

## 06_Data_Loading.ipynb
- Pseudo-markdown code cells to convert to Markdown (22): 0, 1, 2, 4, 6, 8, 11, 16, 18, 20, 22, 24, 26, 28, 30, 32, 34, 36, 38, 40, 42, 44
- Unfinished/unparsable draft cells to delete (0): none
- Mac/path-specific lines:
  - cell 3: `PROJECT_DIR = Path("/Users/1t/Desktop/2")`
  - cell 3: `["Current User", getpass.getuser()]`
  - cell 9: `DB_HOST = "localhost"`
  - cell 9: `DB_USER = getpass.getuser()`
  - cell 10: `DB_HOST = "localhost"`
  - cell 10: `DB_USER = getpass.getuser()`
  - cell 15: `DB_HOST = "localhost"`
  - cell 15: `DB_USER = getpass.getuser()`

## 07_Database_Validation.ipynb
- Pseudo-markdown code cells to convert to Markdown (12): 0, 1, 3, 5, 7, 9, 11, 13, 15, 17, 20, 22
- Unfinished/unparsable draft cells to delete (0): none
- Mac/path-specific lines:
  - cell 2: `PROJECT_DIR = Path("/Users/1t/Desktop/2")`
  - cell 2: `DB_HOST = "localhost"`
  - cell 2: `DB_USER = getpass.getuser()`

## 08_Database_Backup_and_Handoff.ipynb
- Pseudo-markdown code cells to convert to Markdown (8): 0, 1, 3, 5, 7, 10, 14, 17
- Unfinished/unparsable draft cells to delete (1): cell 15 ('# ==========================================================')
- Mac/path-specific lines:
  - cell 2: `PROJECT_DIR = Path("/Users/1t/Desktop/2")`
  - cell 2: `DB_HOST = "localhost"`
  - cell 2: `DB_USER = getpass.getuser()`
  - cell 2: `f"/Applications/Postgres.app/Contents/Versions/"`
  - cell 2: `"/Applications/Postgres.app/Contents/"`
  - cell 2: `f"/opt/homebrew/opt/"`
  - cell 2: `Path("/opt/homebrew/bin"),`
  - cell 12: `Path.home() / "Desktop",`
  - cell 12: `Path.home() / "Documents",`
  - cell 12: `Path.home() / "Downloads"`
  - cell 13: `NOTEBOOK_SOURCE_DIR = Path.home() / "Desktop"`
  - cell 13: `r"/Users/[^/\s]+/"`
  - cell 16: `"user": getpass.getuser(),`

## Errors saved inside the original notebooks (cell numbers are 0-based, original files)
These are error outputs that Yiting's own saved notebooks still contain. Some may have been fixed later by editing a cell and re-running only that one, but a clean Run All can stop at any of them. Please re-run each notebook from the top (Restart Kernel and Run All) on a clean database and fix what still fails.

| Notebook | Cell | Error recorded |
|---|---:|---|
| 05 | 54 | AssertionError: Duplicate observation keys require review. (the raw JSON has one known duplicate, 2026-11-20 MX; resolved only in cells 55-67. **Fixed in our copy**: the assertion now applies to the trending CSV only and the one-to-one merge is skipped until the adjusted inventory) |
| 05 | 192, 193 | NameError: fk_assessment_findings is not defined (a cell was run out of order) |
| 05 | 324, 392 | AssertionError (no message) |
| 05 | 406 | TypeError: Invalid value '<StringArray> [] Length: 0' for dtype 'bool' |
| 05 | 467 | NameError: final_migration_passed is not defined |
| 06 | 9 | ProgrammingError: only '%s', '%b', '%t' are allowed as placeholders, got '%I' (SQL identifier placeholder in a plain query) |
| 06 | 12, 14 | AssertionError: One or more environment setup milestones are incomplete. |
| 08 | 8 | ReadOnlySqlTransaction: cannot execute CREATE TABLE AS in a read-only transaction |
(Syntax errors in cells 285, 335, 446, 462, 465, 488 of 05 and 15 of 08 are the pseudo-markdown and draft cells listed above, already fixed in our copy.)

**Status in our copy:** all errors in the table above are fixed or removed (see CHANGELOG step 22). In your own notebooks, delete the first draft of each pair above (the cell that failed) and move the `source_quality_key_registry` cell before the missing-value cell, and the `final_migration_passed` assert after its definition.
