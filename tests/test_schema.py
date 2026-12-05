import psycopg
import pytest

DATABASE_URL = "postgresql://postgres:postgres@localhost:5432/bookings"


@pytest.fixture()
def conn():
    with psycopg.connect(DATABASE_URL) as conn:
        yield conn
        conn.rollback()


def test_guest_and_booking_roundtrip(conn):
    guest_id = conn.execute(
        "INSERT INTO guests (email, full_name) VALUES (%s, %s) RETURNING id",
        ("ada@example.com", "Ada Lovelace"),
    ).fetchone()[0]
    booking_id = conn.execute(
        "INSERT INTO bookings (guest_id, check_in, check_out, room, total_cents)"
        " VALUES (%s, '2026-12-20', '2026-12-22', 'Garden 4', 42000) RETURNING id",
        (guest_id,),
    ).fetchone()[0]
    assert conn.execute("SELECT count(*) FROM bookings").fetchone()[0] == 1
    assert booking_id > 0


def test_booking_needs_an_existing_guest(conn):
    with pytest.raises(psycopg.errors.ForeignKeyViolation):
        conn.execute(
            "INSERT INTO bookings (guest_id, check_in, check_out, room, total_cents)"
            " VALUES (999999, '2026-12-20', '2026-12-22', 'Garden 4', 42000)"
        )


def test_negative_total_is_rejected(conn):
    guest_id = conn.execute(
        "INSERT INTO guests (email, full_name) VALUES (%s, %s) RETURNING id",
        ("grace@example.com", "Grace Hopper"),
    ).fetchone()[0]
    with pytest.raises(psycopg.errors.CheckViolation):
        conn.execute(
            "INSERT INTO bookings (guest_id, check_in, check_out, room, total_cents)"
            " VALUES (%s, '2026-12-20', '2026-12-22', 'Loft 2', -500)",
            (guest_id,),
        )
