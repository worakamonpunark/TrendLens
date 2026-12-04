"""Run the TrendLens notebooks in order (the same as "Run All" in each notebook).

Usage (from the TrendLens folder, with the virtual environment active):

    python scripts/run_all_notebooks.py               # notebooks 01 to 08
    python scripts/run_all_notebooks.py --from 05      # start at notebook 05
    python scripts/run_all_notebooks.py --from 03 --to 06
    python scripts/run_all_notebooks.py --list         # show what would run
    python scripts/run_all_notebooks.py --include-optional   # also Aleksandra's notebook
    python scripts/run_all_notebooks.py --reset-db     # DROP the project database first, then run (asks to confirm)

Your notebooks are not changed. Each one is executed and a copy with all outputs is saved in
outputs/executed_notebooks/. The run stops at the first error and prints the notebook, the cell
number and the message; open the saved copy to see the red cell.
Needs: PostgreSQL 18 running, inf.env with PGPASSWORD, and the data/ folder (see docs/SETUP_GUIDE.md).
"""
import argparse
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import config as cfg  # noqa: E402

NB_DIR = ROOT / "notebooks"
OUT_DIR = cfg.OUTPUT_DIR / "executed_notebooks"


def find_notebooks(include_optional):
    found = sorted(p for p in NB_DIR.glob("[0-9][0-9]_*.ipynb"))
    if include_optional:
        found += sorted((NB_DIR / "optional").glob("*.ipynb"))
    return found


def number(path):
    m = re.match(r"(\d\d)_", path.name)
    return int(m.group(1)) if m else 99


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--from", dest="first", type=int, default=1, help="first notebook number (default 1)")
    ap.add_argument("--to", dest="last", type=int, default=8, help="last notebook number (default 8)")
    ap.add_argument("--list", action="store_true", help="only list the notebooks that would run")
    ap.add_argument("--include-optional", action="store_true", help="also run the optional cleaning notebook")
    ap.add_argument("--reset-db", action="store_true",
                    help="drop the project database before running (use for a clean start; asks to confirm)")
    ap.add_argument("--yes", action="store_true", help="do not ask for confirmation with --reset-db")
    ap.add_argument("--timeout", type=int, default=6 * 3600, help="seconds allowed per cell (default 6 hours)")
    args = ap.parse_args()

    todo = [p for p in find_notebooks(args.include_optional)
            if p.parent.name == "optional" or args.first <= number(p) <= args.last]
    print("Notebooks to run:")
    for p in todo:
        print("  ", p.relative_to(ROOT))
    if args.list:
        return 0

    if number(todo[-1]) >= 4 and not cfg.PG_PASSWORD:
        print("\nPGPASSWORD is not set. Create inf.env from inf.env.example first (docs/SETUP_GUIDE.md, step 5).")
        return 2

    if args.reset_db:
        import psycopg
        from psycopg import sql
        if not args.yes and input(f"This DELETES database '{cfg.PG_DATABASE}' and everything in it. Type yes to continue: ").strip().lower() != "yes":
            print("Cancelled.")
            return 1
        with psycopg.connect(**cfg.pg_connection_config("postgres"), autocommit=True) as conn:
            conn.execute(sql.SQL("drop database if exists {} with (force)").format(sql.Identifier(cfg.PG_DATABASE)))
        print(f"Database '{cfg.PG_DATABASE}' dropped; notebook 04 will create it again.")

    import nbformat
    from nbclient import NotebookClient
    from nbclient.exceptions import CellExecutionError

    cfg.make_dirs()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    started = time.time()
    for path in todo:
        print(f"\n=== {path.name} ===", flush=True)
        nb = nbformat.read(path, as_version=4)
        for cell in nb.cells:                       # start from clean outputs
            if cell.cell_type == "code":
                cell.outputs, cell.execution_count = [], None
        client = NotebookClient(nb, timeout=args.timeout, kernel_name="python3",
                                resources={"metadata": {"path": str(path.parent)}})
        t0 = time.time()
        failed = None
        try:
            client.execute()
        except CellExecutionError as err:
            failed = err
        except Exception as err:                    # kernel could not start, etc.
            failed = err
        saved = OUT_DIR / path.name
        nbformat.write(nb, saved)
        if failed is not None:
            cell_no = next((i for i, c in enumerate(nb.cells) if c.cell_type == "code" and any(
                o.get("output_type") == "error" for o in c.get("outputs", []))), None)
            print(f"\nSTOPPED in {path.name}" + (f", cell {cell_no}" if cell_no is not None else ""))
            print(re.sub(r"\x1b\[[0-9;]*m", "", str(failed))[-1500:])
            print(f"\nOpen this copy to see the red cell: {saved}")
            print("Fix the cause, then continue with:  python scripts/run_all_notebooks.py --from",
                  f"{number(path):02d}")
            return 1
        print(f"OK  {path.name}  ({(time.time() - t0) / 60:.1f} min)  -> {saved.relative_to(ROOT)}", flush=True)

    print(f"\nAll {len(todo)} notebooks finished in {(time.time() - started) / 60:.1f} min.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
