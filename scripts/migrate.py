"""Apply pending migrations in filename order and record them in schema_migrations."""

import argparse
import pathlib
import time

import psycopg

MIGRATIONS = pathlib.Path(__file__).resolve().parent.parent / "migrations"


def applied(conn):
    conn.execute(
        "CREATE TABLE IF NOT EXISTS schema_migrations ("
        "name TEXT PRIMARY KEY, applied_at TIMESTAMPTZ NOT NULL DEFAULT now())"
    )
    return {row[0] for row in conn.execute("SELECT name FROM schema_migrations")}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--database-url", required=True)
    parser.add_argument("--through", help="apply only migrations up to this name")
    args = parser.parse_args()
    files = sorted(MIGRATIONS.glob("*.sql"))
    if args.through:
        files = [p for p in files if p.name.split("_")[0] <= args.through]
    with psycopg.connect(args.database_url) as conn:
        done = applied(conn)
        count = 0
        for path in files:
            if path.name in done:
                print(f"skip {path.name}")
                continue
            started = time.perf_counter()
            conn.execute(path.read_text())
            conn.execute("INSERT INTO schema_migrations (name) VALUES (%s)", (path.name,))
            print(f"applied {path.name} ({(time.perf_counter() - started) * 1000:.0f} ms)")
            count += 1
        print(f"{count} applied, {len(done)} already present, {len(files)} total")


if __name__ == "__main__":
    main()
