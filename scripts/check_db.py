"""Manual SQLite connection check (Sprint 1 · Clase 2).

Usage (from the project root):
    python scripts/check_db.py

It opens the database configured in `.env` (DB_PATH), verifies that foreign
keys are enforced, creates the schema (twice, to prove it is repeatable) and
lists the tables. Exit code 0 = everything fine, 1 = a check failed.

This is a tooling script, not part of the application layers.
"""

from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from viajes_aventura.config import load_settings  # noqa: E402
from viajes_aventura.persistence import (  # noqa: E402
    DatabaseConnectionError,
    connection_scope,
    init_schema,
    list_tables,
)
from viajes_aventura.persistence.schema import EXPECTED_TABLES  # noqa: E402


def main() -> int:
    try:
        settings = load_settings()
        print(f"Base de datos: {settings.db_path}")
        print(f"Versión de SQLite: {sqlite3.sqlite_version}")

        with connection_scope(settings.db_path) as connection:
            fk_status = connection.execute("PRAGMA foreign_keys").fetchone()[0]
            print(f"Claves foráneas activas: {'sí' if fk_status == 1 else 'NO'}")

            init_schema(connection)
            init_schema(connection)  # second run must not fail (idempotent)
            tables = list_tables(connection)

        print("Tablas encontradas: " + ", ".join(tables))
        missing = sorted(set(EXPECTED_TABLES) - set(tables))
        if fk_status != 1 or missing:
            if missing:
                print("ERROR: faltan tablas: " + ", ".join(missing))
            return 1
    except (DatabaseConnectionError, ValueError, sqlite3.Error) as error:
        print(f"ERROR: {error}")
        return 1

    print("OK: la conexión a SQLite y la creación del esquema funcionan.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
