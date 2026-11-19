"""Repeatable SQLite tests for Sprint 1 (connection + schema + integrity).

Each test uses its own temporary database, so results do not depend on the
order of execution or on previous runs.
"""

import sqlite3

import pytest

from viajes_aventura.persistence import (
    DatabaseConnectionError,
    connection_scope,
    get_connection,
    init_schema,
    list_tables,
)
from viajes_aventura.persistence.schema import EXPECTED_TABLES


@pytest.fixture
def db_path(tmp_path):
    return tmp_path / "test.db"


@pytest.fixture
def conn(db_path):
    connection = get_connection(db_path)
    init_schema(connection)
    yield connection
    connection.close()


# --- Helpers ----------------------------------------------------------------


def _add_user(conn, email="ana@correo.cl", name="Ana Pérez"):
    cursor = conn.execute(
        "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
        (name, email, "hash-de-prueba"),
    )
    return cursor.lastrowid


def _add_city(conn, name="Puerto Natales", country="Chile"):
    cursor = conn.execute(
        "INSERT INTO cities (name, country) VALUES (?, ?)", (name, country)
    )
    return cursor.lastrowid


def _add_destination(conn, city_id=None, name="Torres del Paine", price=150000):
    if city_id is None:
        city_id = _add_city(conn)
    cursor = conn.execute(
        "INSERT INTO destinations (city_id, name, price) VALUES (?, ?, ?)",
        (city_id, name, price),
    )
    return cursor.lastrowid


def _add_package(conn, name="Sur Austral", start="2026-12-10", end="2026-12-17", slots=10):
    cursor = conn.execute(
        "INSERT INTO packages "
        "(name, start_date, end_date, total_cost, available_slots) "
        "VALUES (?, ?, ?, ?, ?)",
        (name, start, end, 150000, slots),
    )
    return cursor.lastrowid


def _link(conn, package_id, destination_id):
    conn.execute(
        "INSERT INTO package_destinations (package_id, destination_id) VALUES (?, ?)",
        (package_id, destination_id),
    )


def _add_reservation(conn, user_id, package_id, date="2026-11-19"):
    cursor = conn.execute(
        "INSERT INTO reservations (user_id, package_id, reservation_date) "
        "VALUES (?, ?, ?)",
        (user_id, package_id, date),
    )
    return cursor.lastrowid


def _count(conn, table):
    return conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]  # noqa: S608 - test helper, fixed table names


# --- Connection (RNF-07, RNF-08) -------------------------------------------


def test_connection_executes_simple_query(db_path):
    connection = get_connection(db_path)
    try:
        assert connection.execute("SELECT 1").fetchone()[0] == 1
    finally:
        connection.close()


def test_foreign_keys_are_enabled(db_path):
    connection = get_connection(db_path)
    try:
        assert connection.execute("PRAGMA foreign_keys").fetchone()[0] == 1
    finally:
        connection.close()


def test_invalid_path_raises_spanish_error(tmp_path):
    blocker = tmp_path / "file.txt"
    blocker.write_text("not a folder")
    with pytest.raises(DatabaseConnectionError) as error:
        get_connection(blocker / "db.sqlite")
    assert "base de datos" in str(error.value)


# --- Schema ------------------------------------------------------------------


def test_schema_creates_all_expected_tables(conn):
    assert list_tables(conn) == sorted(EXPECTED_TABLES)


def test_schema_is_idempotent(conn):
    init_schema(conn)
    init_schema(conn)
    assert list_tables(conn) == sorted(EXPECTED_TABLES)


def test_data_persists_after_closing_and_reopening(db_path):
    with connection_scope(db_path) as first:
        init_schema(first)
        _add_destination(first)

    with connection_scope(db_path) as second:
        rows = second.execute("SELECT name, price FROM destinations").fetchall()

    assert [(row["name"], row["price"]) for row in rows] == [
        ("Torres del Paine", 150000)
    ]


def test_connection_scope_rolls_back_on_error(db_path):
    with connection_scope(db_path) as setup:
        init_schema(setup)

    with pytest.raises(RuntimeError):
        with connection_scope(db_path) as failing:
            _add_city(failing)
            raise RuntimeError("boom")

    with connection_scope(db_path) as check:
        assert _count(check, "cities") == 0


# --- Relationships (RF-03, RF-05, RF-08, RF-14, RNF-08) ----------------------


def test_destination_with_unknown_city_is_rejected(conn):
    with pytest.raises(sqlite3.IntegrityError):
        _add_destination(conn, city_id=999)


def test_city_with_destinations_cannot_be_deleted(conn):
    city_id = _add_city(conn)
    _add_destination(conn, city_id=city_id)
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute("DELETE FROM cities WHERE id = ?", (city_id,))


def test_package_can_have_several_destinations(conn):
    """RF-08: the guide requires packages that combine several destinations."""
    city_id = _add_city(conn)
    paine = _add_destination(conn, city_id, "Torres del Paine")
    glaciar = _add_destination(conn, city_id, "Glaciar Grey", 90000)
    package_id = _add_package(conn)
    _link(conn, package_id, paine)
    _link(conn, package_id, glaciar)
    assert _count(conn, "package_destinations") == 2


def test_destination_can_belong_to_several_packages(conn):
    destination_id = _add_destination(conn)
    first = _add_package(conn, "Sur Austral")
    second = _add_package(conn, "Patagonia Express")
    _link(conn, first, destination_id)
    _link(conn, second, destination_id)
    assert _count(conn, "package_destinations") == 2


def test_same_destination_twice_in_a_package_is_rejected(conn):
    destination_id = _add_destination(conn)
    package_id = _add_package(conn)
    _link(conn, package_id, destination_id)
    with pytest.raises(sqlite3.IntegrityError):
        _link(conn, package_id, destination_id)


def test_link_with_unknown_destination_is_rejected(conn):
    package_id = _add_package(conn)
    with pytest.raises(sqlite3.IntegrityError):
        _link(conn, package_id, 999)


def test_destination_used_by_a_package_cannot_be_deleted(conn):
    destination_id = _add_destination(conn)
    package_id = _add_package(conn)
    _link(conn, package_id, destination_id)
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute("DELETE FROM destinations WHERE id = ?", (destination_id,))
    assert _count(conn, "destinations") == 1


def test_destination_without_packages_can_be_deleted(conn):
    destination_id = _add_destination(conn)
    conn.execute("DELETE FROM destinations WHERE id = ?", (destination_id,))
    assert _count(conn, "destinations") == 0


def test_deleting_a_package_removes_its_links(conn):
    destination_id = _add_destination(conn)
    package_id = _add_package(conn)
    _link(conn, package_id, destination_id)
    conn.execute("DELETE FROM packages WHERE id = ?", (package_id,))
    assert _count(conn, "package_destinations") == 0
    assert _count(conn, "destinations") == 1


def test_reservation_with_unknown_package_is_rejected(conn):
    user_id = _add_user(conn)
    with pytest.raises(sqlite3.IntegrityError):
        _add_reservation(conn, user_id, 999)


def test_reservation_with_unknown_user_is_rejected(conn):
    package_id = _add_package(conn)
    with pytest.raises(sqlite3.IntegrityError):
        _add_reservation(conn, 999, package_id)


def test_package_with_reservations_cannot_be_deleted(conn):
    user_id = _add_user(conn)
    package_id = _add_package(conn)
    _add_reservation(conn, user_id, package_id)
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute("DELETE FROM packages WHERE id = ?", (package_id,))


def test_user_with_reservations_cannot_be_deleted(conn):
    user_id = _add_user(conn)
    package_id = _add_package(conn)
    _add_reservation(conn, user_id, package_id)
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute("DELETE FROM users WHERE id = ?", (user_id,))


def test_reservation_ids_are_unique_numbers(conn):
    """The reservation id is the number the customer uses to recover it."""
    user_id = _add_user(conn)
    package_id = _add_package(conn)
    first = _add_reservation(conn, user_id, package_id)
    second = _add_reservation(conn, user_id, package_id)
    assert first != second


# --- Users -------------------------------------------------------------------


def test_duplicate_email_is_rejected(conn):
    _add_user(conn, "ana@correo.cl")
    with pytest.raises(sqlite3.IntegrityError):
        _add_user(conn, "ana@correo.cl")


def test_uppercase_email_is_rejected(conn):
    with pytest.raises(sqlite3.IntegrityError):
        _add_user(conn, "ANA@correo.cl")


def test_email_longer_than_150_chars_is_rejected(conn):
    with pytest.raises(sqlite3.IntegrityError):
        _add_user(conn, ("a" * 146) + "@x.cl")  # 151 characters


def test_unknown_role_is_rejected(conn):
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute(
            "INSERT INTO users (name, email, password_hash, role) VALUES (?, ?, ?, ?)",
            ("Eva", "eva@correo.cl", "hash", "superuser"),
        )


def test_new_user_defaults_to_customer_role(conn):
    user_id = _add_user(conn)
    row = conn.execute("SELECT role FROM users WHERE id = ?", (user_id,)).fetchone()
    assert row["role"] == "customer"


# --- Cities and destinations (RNF-01) ---------------------------------------


def test_duplicate_city_is_rejected(conn):
    _add_city(conn)
    with pytest.raises(sqlite3.IntegrityError):
        _add_city(conn)


def test_empty_city_name_is_rejected(conn):
    with pytest.raises(sqlite3.IntegrityError):
        _add_city(conn, name="   ")


def test_negative_destination_price_is_rejected(conn):
    with pytest.raises(sqlite3.IntegrityError):
        _add_destination(conn, price=-5)


def test_zero_destination_price_is_accepted(conn):
    _add_destination(conn, price=0)
    assert _count(conn, "destinations") == 1


def test_text_in_price_column_is_rejected(conn):
    with pytest.raises(sqlite3.IntegrityError):
        _add_destination(conn, price="abc")


def test_duplicate_destination_in_same_city_is_rejected(conn):
    city_id = _add_city(conn)
    _add_destination(conn, city_id, "Torres del Paine")
    with pytest.raises(sqlite3.IntegrityError):
        _add_destination(conn, city_id, "Torres del Paine")


def test_same_destination_name_in_other_city_is_accepted(conn):
    first = _add_city(conn, "Puerto Natales")
    second = _add_city(conn, "Punta Arenas")
    _add_destination(conn, first, "Mirador")
    _add_destination(conn, second, "Mirador")
    assert _count(conn, "destinations") == 2


def test_empty_destination_name_is_rejected(conn):
    with pytest.raises(sqlite3.IntegrityError):
        _add_destination(conn, name="   ")


def test_destination_name_longer_than_100_chars_is_rejected(conn):
    with pytest.raises(sqlite3.IntegrityError):
        _add_destination(conn, name="x" * 300)


def test_destination_description_longer_than_255_chars_is_rejected(conn):
    city_id = _add_city(conn)
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute(
            "INSERT INTO destinations (city_id, name, description, price) "
            "VALUES (?, ?, ?, ?)",
            (city_id, "Largo", "d" * 300, 1000),
        )


# --- Packages and reservations ----------------------------------------------


def test_package_end_date_before_start_date_is_rejected(conn):
    with pytest.raises(sqlite3.IntegrityError):
        _add_package(conn, start="2026-12-10", end="2026-12-05")


def test_invalid_package_date_is_rejected(conn):
    with pytest.raises(sqlite3.IntegrityError):
        _add_package(conn, start="2026-13-32", end="2026-14-01")


def test_negative_available_slots_are_rejected(conn):
    """RNF-13: slots can never go below zero."""
    with pytest.raises(sqlite3.IntegrityError):
        _add_package(conn, slots=-1)


def test_zero_available_slots_are_accepted(conn):
    """A sold-out package has 0 slots (RF-11 shows it as 'Agotado')."""
    _add_package(conn, slots=0)
    assert _count(conn, "packages") == 1


def test_text_in_slots_column_is_rejected(conn):
    with pytest.raises(sqlite3.IntegrityError):
        _add_package(conn, slots="muchos")


def test_duplicate_package_name_is_rejected(conn):
    _add_package(conn, "Sur Austral")
    with pytest.raises(sqlite3.IntegrityError):
        _add_package(conn, "Sur Austral")


def test_invalid_reservation_date_is_rejected(conn):
    user_id = _add_user(conn)
    package_id = _add_package(conn)
    with pytest.raises(sqlite3.IntegrityError):
        _add_reservation(conn, user_id, package_id, date="19/11/2026")


# --- Parameters keep malicious text harmless (RNF-02) ------------------------


def test_sql_injection_text_is_stored_as_plain_text(conn):
    evil = "x'); DROP TABLE destinations;--"
    _add_destination(conn, name=evil)
    assert "destinations" in list_tables(conn)
    stored = conn.execute("SELECT name FROM destinations").fetchone()["name"]
    assert stored == evil
