"""Option C: build the database by restoring a finished backup (.dump from pg_dump).

This is the method in Yiting's handoff (docs/handoff/DATABASE_RESTORATION_GUIDE.md), done with one command and
the settings from config.py / inf.env. It needs the .dump file (large; it is not in git) and PostgreSQL 18.

    python scripts/restore_db.py                      # newest backup in outputs/database_backup
    python scripts/restore_db.py --dump "path\\to\\youtube_research_XXXX.dump"
    python scripts/restore_db.py --dump <file> --database youtube_research_local   # another name
    python scripts/restore_db.py --dump <file> --drop                              # replace an existing database

Afterwards, if you used another name, set PGDATABASE=<name> in inf.env so config.py and the analysis notebooks find it.
"""
import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import config as cfg  # noqa: E402
import psycopg  # noqa: E402
from psycopg import sql  # noqa: E402


def find_tool(name, major=18):
    exe = name + (".exe" if os.name == "nt" else "")
    for folder in cfg.pg_bin_candidates(major):
        if (folder / exe).exists():
            return str(folder / exe)
    return shutil.which(name)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dump", default="latest", help="path to the .dump file, or 'latest' (default) for the newest one in outputs/database_backup")
    ap.add_argument("--database", default=cfg.PG_DATABASE, help=f"database to create (default {cfg.PG_DATABASE})")
    ap.add_argument("--drop", action="store_true", help="drop the database first if it already exists")
    args = ap.parse_args()

    if args.dump == "latest":
        dump = cfg.find_latest_dump()
        if dump is None:
            sys.exit("No .dump file found in outputs/database_backup. Give the path with --dump <file>.")
        print(f"Using the newest backup: {dump}")
    else:
        dump = Path(args.dump).expanduser()
        if dump.is_dir():                       # a folder: take the newest backup inside it
            dump = cfg.find_latest_dump(dump) or dump
    if not dump.is_file():
        sys.exit(f"Dump file not found: {dump}")
    if not cfg.PG_PASSWORD:
        sys.exit("PGPASSWORD is not set. Create inf.env first (docs/SETUP_GUIDE.md, step 5).")
    pg_restore = find_tool("pg_restore")
    if not pg_restore:
        sys.exit("pg_restore not found. Set PGBIN in inf.env to your PostgreSQL bin folder.")

    with psycopg.connect(**cfg.pg_connection_config("postgres"), autocommit=True) as conn:
        version = conn.execute("show server_version").fetchone()[0]
        print("PostgreSQL", version)
        exists = conn.execute("select 1 from pg_database where datname = %s", (args.database,)).fetchone()
        if exists and not args.drop:
            sys.exit(f"Database '{args.database}' already exists. Use --drop to replace it, or --database <new name>.")
        if exists:
            conn.execute(sql.SQL("drop database {} with (force)").format(sql.Identifier(args.database)))
        conn.execute(sql.SQL("create database {} template template0 encoding 'UTF8'").format(
            sql.Identifier(args.database)))
        print(f"Created empty database '{args.database}'")

    cmd = [pg_restore, "-h", cfg.PG_HOST, "-p", str(cfg.PG_PORT), "-U", cfg.PG_USER, "--dbname", args.database,
           "--no-owner", "--no-privileges", "--no-tablespaces", "--exit-on-error", "--single-transaction", str(dump)]
    print("Restoring (this can take several minutes)...", flush=True)
    result = subprocess.run(cmd, env={**os.environ, "PGPASSWORD": cfg.PG_PASSWORD})
    if result.returncode != 0:
        sys.exit("pg_restore failed (see the message above). The database was left in place; rerun with --drop.")

    # remember which backup this database came from, so analysis/insight.ipynb can tell whether a newer one exists
    try:
        with psycopg.connect(**cfg.pg_connection_config("postgres"), autocommit=True) as conn:
            conn.execute(sql.SQL("comment on database {} is {}").format(
                sql.Identifier(args.database), sql.Literal(f"TrendLens restored from {dump.name}")))
    except Exception as error:                  # the restore itself worked; only the note is missing
        print("Could not store the backup name in the database:", error)

    with psycopg.connect(**{**cfg.pg_connection_config(args.database)}) as conn:
        rows = conn.execute(
            "select relname, n_live_tup from pg_stat_user_tables where schemaname = %s order by relname",
            (cfg.PG_SCHEMA,)).fetchall()
    print(f"\nRestored. Tables in schema '{cfg.PG_SCHEMA}':")
    for name, n in rows:
        print(f"  {name:20s} ~{n:,} rows (estimate)")
    if args.database != cfg.PG_DATABASE:
        print(f"\nSet PGDATABASE={args.database} in inf.env so the notebooks and analysis use this database.")


if __name__ == "__main__":
    main()
