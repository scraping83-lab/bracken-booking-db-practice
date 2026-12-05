"""Compare the live schema with schema/expected.json."""

import argparse
import json
import pathlib
import sys

import psycopg

EXPECTED = pathlib.Path(__file__).resolve().parent.parent / "schema" / "expected.json"
COLUMNS = """
SELECT table_name, column_name, data_type
FROM information_schema.columns
WHERE table_schema = 'public' AND table_name <> 'schema_migrations'
ORDER BY table_name, ordinal_position
"""


def live_schema(database_url):
    with psycopg.connect(database_url) as conn:
        rows = conn.execute(COLUMNS).fetchall()
    return [f"{t}.{c}: {d}" for t, c, d in rows]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--database-url", required=True)
    parser.add_argument("--write", action="store_true", help="write the live schema instead of checking")
    parser.add_argument("--output", default=str(EXPECTED))
    args = parser.parse_args()
    schema = live_schema(args.database_url)
    if args.write:
        pathlib.Path(args.output).write_text(json.dumps(schema, indent=2) + "\n")
        print(f"wrote {len(schema)} columns to {args.output}")
        return
    expected = json.loads(EXPECTED.read_text())
    missing = sorted(set(expected) - set(schema))
    extra = sorted(set(schema) - set(expected))
    for line in missing:
        print(f"expected but missing in the database: {line}")
    for line in extra:
        print(f"in the database but not in expected.json: {line}")
    if missing or extra:
        sys.exit(f"schema drift: {len(missing)} missing, {len(extra)} unexpected")
    print(f"no drift: {len(schema)} columns match expected.json")


if __name__ == "__main__":
    main()
