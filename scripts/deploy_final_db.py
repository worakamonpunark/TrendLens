"""Level 2 shortcut: build the FINAL TrendLens database without running notebooks 03-08.

    python scripts/deploy_final_db.py --csv-dir <folder with the 9 validated CSVs>

Steps: create database -> run sql/final_schema/01..03 -> COPY the CSVs in foreign-key order -> print row counts.
Connection settings come from config.py / inf.env (PGHOST, PGPORT, PGUSER, PGPASSWORD). Nothing is hard-coded.
Use --drop to delete an existing youtube schema first (asks no questions, so be sure).
"""
import argparse, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import config as cfg
import psycopg
from psycopg import sql

DB, SCHEMA = "youtube_research", "youtube"
ORDER = ["categories", "channels", "videos", "channel_snapshots", "trending_snapshots",
         "control_snapshots", "comments", "comment_states", "control_matches"]
EXPECTED = {"categories": None}  # counts are printed, not asserted (data grows)


def conn(dbname):
    return psycopg.connect(host=cfg.PG_HOST, port=cfg.PG_PORT, user=cfg.PG_USER, dbname=dbname, autocommit=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv-dir", default=str(ROOT / "outputs" / "validated_data_final"))
    ap.add_argument("--drop", action="store_true", help="drop the youtube schema first")
    a = ap.parse_args()
    csv_dir, sql_dir = Path(a.csv_dir), ROOT / "sql" / "final_schema"
    missing = [t for t in ORDER if not (csv_dir / f"{t}.csv").exists()]
    if missing:
        print("WARNING: no CSV for", missing, "- those tables will stay empty")

    with conn("postgres") as c:
        if not c.execute("select 1 from pg_database where datname=%s", (DB,)).fetchone():
            c.execute(sql.SQL("create database {} encoding 'UTF8'").format(sql.Identifier(DB)))
            print("created database", DB)
    with conn(DB) as c:
        if a.drop:
            c.execute(f'drop schema if exists "{SCHEMA}" cascade')
        for f in ["01_create_tables.sql", "02_create_constraints.sql", "03_create_indexes.sql"]:
            t = time.time()
            c.execute((sql_dir / f).read_text(encoding="utf-8"))
            print(f"ran {f} ({time.time()-t:.1f}s)")
        for t in ORDER:
            p = csv_dir / f"{t}.csv"
            if not p.exists():
                continue
            t0 = time.time()
            with c.cursor() as cur, cur.copy(
                    sql.SQL("copy {}.{} from stdin with (format csv, header true, null '\\N')").format(
                        sql.Identifier(SCHEMA), sql.Identifier(t))) as cp:
                with open(p, "rb") as fh:
                    while chunk := fh.read(1 << 20):
                        cp.write(chunk)
            n = c.execute(sql.SQL("select count(*) from {}.{}").format(sql.Identifier(SCHEMA), sql.Identifier(t))).fetchone()[0]
            print(f"loaded {t:<20}{n:>12,} rows ({time.time()-t0:.1f}s)")
        c.execute(f'analyze')
    print("done. Try sql/user_guide/STARTER_ANALYTICAL_QUERIES.sql")


if __name__ == "__main__":
    main()
