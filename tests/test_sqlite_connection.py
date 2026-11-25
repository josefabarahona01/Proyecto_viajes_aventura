"""Última barrera: la propia base rechaza datos inválidos aunque se salte el dominio."""
import pytest

from viajes.app import build_services
from viajes.domain.errors import IntegrityViolation
from viajes.persistence.database import DatabaseConfig


def raw(db, sql, params=()):
    db.execute(sql, params)
    db.commit()


# ---- Persistencia ---------------------------------------------------------
def test_data_persists_after_closing_and_reopening(db_path):
    config = DatabaseConfig(engine="sqlite", sqlite_path=db_path)
    db, destinations, cities = build_services(config)
    city = cities.register_city("Santiago", "Chile")
    destinations.register_destination(city.id, "Cerro", "", "10")
    db.close()
    db2, destinations2, _ = build_services(config)
    assert [d.name for d in destinations2.list_destinations()] == ["Cerro"]
    db2.close()


# ---- Relationships (RNF-08) -------------------------------------------------
def test_destination_with_unknown_city_fails(stack):
    with pytest.raises(IntegrityViolation):
        raw(stack[0], "INSERT INTO destinations (city_id, name, price) VALUES (999, 'X', 1)")


def test_reservation_with_unknown_package_fails(seeded):
    with pytest.raises(IntegrityViolation):
        raw(seeded[0], "INSERT INTO reservations (user_id, package_id, reservation_date, unit_price, total_price) "
                       "VALUES (2, 999, '2026-11-25', 1, 1)")


def test_delete_destination_used_by_package_fails(seeded):
    with pytest.raises(IntegrityViolation):
        raw(seeded[0], "DELETE FROM destinations WHERE id = 1")


def test_package_destination_unknown_destination_fails(seeded):
    with pytest.raises(IntegrityViolation):
        raw(seeded[0], "INSERT INTO package_destinations (package_id, destination_id, visit_order) VALUES (1, 999, 9)")


def test_same_destination_twice_in_package_fails(seeded):
    with pytest.raises(IntegrityViolation):
        raw(seeded[0], "INSERT INTO package_destinations (package_id, destination_id, visit_order) VALUES (1, 1, 9)")


def test_same_visit_order_twice_in_package_fails(seeded):
    with pytest.raises(IntegrityViolation):
        raw(seeded[0], "INSERT INTO package_destinations (package_id, destination_id, visit_order) VALUES (3, 1, 1)")


# ---- Restricciones de valores (RNF-01) -------------------------------------------
@pytest.mark.parametrize("sql", [
    "INSERT INTO destinations (city_id, name, price) VALUES (1, 'X', -5)",
    "INSERT INTO destinations (city_id, name, price) VALUES (1, '   ', 5)",
    "INSERT INTO destinations (city_id, name, price) VALUES (1, '" + "n" * 101 + "', 5)",
    "INSERT INTO destinations (city_id, name, description, price) VALUES (1, 'X', '" + "d" * 256 + "', 5)",
    "INSERT INTO users (name, email, password_hash, role) VALUES ('A', 'abc', 'h', 'customer')",
    "INSERT INTO users (name, email, password_hash, role) VALUES ('A', 'a@b.cl', 'h', 'root')",
    "INSERT INTO users (name, email, password_hash, role) VALUES ('A', '" + "a" * 148 + "@b.cl', 'h', 'customer')",
    "INSERT INTO packages (name, start_date, end_date, total_cost, available_slots) VALUES ('P', '2026-13-32', '2026-12-01', 1, 1)",
    "INSERT INTO packages (name, start_date, end_date, total_cost, available_slots) VALUES ('P', '2026-12-10', '2026-12-05', 1, 1)",
    "INSERT INTO packages (name, start_date, end_date, total_cost, available_slots) VALUES ('P', '2026-12-01', '2026-12-05', 1, -1)",
    "INSERT INTO stages (reservation_id, stage_order, name, status, start_date, end_date) VALUES (1, 9, 'E', 'x', '2026-01-01 00:00:00', '2026-01-02 00:00:00')",
    "INSERT INTO stages (reservation_id, stage_order, name, status, start_date, end_date) VALUES (1, 9, 'E', 'pending', '2026-01-02 00:00:00', '2026-01-01 00:00:00')",
])
def test_database_rejects_invalid_values_and_leaves_no_rows(seeded, sql):
    db = seeded[0]
    tables = ["destinations", "users", "packages", "stages"]
    before = {t: db.fetch_one(f"SELECT COUNT(*) AS n FROM {t}")["n"] for t in tables}
    with pytest.raises(IntegrityViolation):
        raw(db, sql)
    after = {t: db.fetch_one(f"SELECT COUNT(*) AS n FROM {t}")["n"] for t in tables}
    assert before == after


def test_negative_available_slots_are_rejected(seeded):
    with pytest.raises(IntegrityViolation):
        raw(seeded[0], "UPDATE packages SET available_slots = available_slots - 4 WHERE id = 5")


def test_atomic_slot_discount_never_goes_negative(seeded):
    """Mini desafío: 3 cupos, solicitudes de 2, 2 y 1 pasajeros."""
    db = seeded[0]
    results = []
    for people in (2, 2, 1):
        _, rows = db.execute(
            "UPDATE packages SET available_slots = available_slots - ? WHERE id = 5 AND available_slots >= ?",
            (people, people))
        db.commit()
        results.append(rows == 1)
    assert results == [True, False, True]
    assert db.fetch_one("SELECT available_slots AS n FROM packages WHERE id = 5")["n"] == 0
