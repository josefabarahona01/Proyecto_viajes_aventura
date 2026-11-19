"""SQLite connection management."""

from __future__ import annotations

import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

IN_MEMORY = ":memory:"


class DatabaseConnectionError(Exception):
    """Raised when the database cannot be opened or configured.

    The message is shown to the user, so it is written in Spanish and does not
    expose internal details.
    """


def get_connection(db_path: Path | str) -> sqlite3.Connection:
    """Open a SQLite connection with foreign keys enforced (RNF-08).

    SQLite ignores foreign keys unless `PRAGMA foreign_keys = ON` is executed
    on every connection, so it is done here and verified.
    """
    target = str(db_path)
    try:
        if target != IN_MEMORY:
            Path(target).parent.mkdir(parents=True, exist_ok=True)
        connection = sqlite3.connect(target)
    except (OSError, sqlite3.Error) as error:
        raise DatabaseConnectionError(
            "No se pudo abrir la base de datos. Revise la ruta DB_PATH."
        ) from error

    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    if connection.execute("PRAGMA foreign_keys").fetchone()[0] != 1:
        connection.close()
        raise DatabaseConnectionError(
            "No se pudieron activar las claves foráneas de la base de datos."
        )
    return connection


@contextmanager
def connection_scope(db_path: Path | str) -> Iterator[sqlite3.Connection]:
    """Open a connection, commit on success, roll back on error, always close."""
    connection = get_connection(db_path)
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()
