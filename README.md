# bracken-booking-db

The Postgres schema of Bracken House, a twelve-room boutique hotel (guests, bookings). Migrations are plain SQL files applied in filename order and recorded in `schema_migrations`; `schema/expected.json` is the schema we promise the application.

In March a migration ran twice on the production replica and double-created the bookings index; the schema drifted from what the application expected for nine days. From now on every migration is applied from scratch in CI, re-applied to prove it is a no-op, and checked against the expected schema before it merges.

- `migrations/`: the SQL migrations.
- `scripts/migrate.py`: applies pending migrations.
- `scripts/check_drift.py`: compares the live schema with `schema/expected.json`.
- `tests/`: pytest against a real Postgres.
