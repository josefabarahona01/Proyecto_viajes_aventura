"""Creation and inspection of the database schema."""

from __future__ import annotations

import sqlite3
from pathlib import Path

SCHEMA_FILE = Path(__file__).with_name("schema.sql")

EXPECTED_TABLES = (
    "cities",
    "destinations",
    "package_destinations",
    "packages",
    "reservations",
    "users",
)


def init_schema(connection: sqlite3.Connection) -> None:
    """Create all tables and indexes. Safe to run many times (idempotent)."""
    script = SCHEMA_FILE.read_text(encoding="utf-8")
    connection.executescript(script)


def list_tables(connection: sqlite3.Connection) -> list[str]:
    """Return the application table names, sorted alphabetically."""
    rows = connection.execute(
        "SELECT name FROM sqlite_master "
        "WHERE type = 'table' AND name NOT LIKE 'sqlite_%' "
        "ORDER BY name"
    ).fetchall()
    return [row["name"] for row in rows]
