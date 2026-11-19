"""Persistence layer: the only place that talks to the database.

Rules (RNF-02, RNF-10):
- Only this package imports `sqlite3` (and, later, the MySQL driver).
- SQL always uses parameters (`?`); never build queries with f-strings,
  `%` formatting or string concatenation.
"""

from viajes_aventura.persistence.connection import (
    DatabaseConnectionError,
    connection_scope,
    get_connection,
)
from viajes_aventura.persistence.schema import init_schema, list_tables

__all__ = [
    "DatabaseConnectionError",
    "connection_scope",
    "get_connection",
    "init_schema",
    "list_tables",
]
