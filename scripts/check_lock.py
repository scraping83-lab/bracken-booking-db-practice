"""Fail when migration numbers are duplicated or not consecutive."""

import pathlib
import re
import sys

MIGRATIONS = pathlib.Path(__file__).resolve().parent.parent / "migrations"


def main():
    files = sorted(MIGRATIONS.glob("*.sql"))
    for path in files:
        if not re.match(r"^\d{3}_[a-z_]+\.sql$", path.name):
            sys.exit(f"unexpected migration name: {path.name}")
    numbers = [p.name.split("_")[0] for p in files]
    duplicates = sorted({n for n in numbers if numbers.count(n) > 1})
    if duplicates:
        sys.exit(f"duplicate migration number: {', '.join(duplicates)}")
    expected = [f"{i:03d}" for i in range(1, len(numbers) + 1)]
    if numbers != expected:
        sys.exit(f"migration numbers must be consecutive: found {numbers}")
    print(f"{len(numbers)} migrations numbered {numbers[0]} to {numbers[-1]}")


if __name__ == "__main__":
    main()
