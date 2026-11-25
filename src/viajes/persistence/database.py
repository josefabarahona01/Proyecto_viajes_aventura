"""Acceso a la base de datos. Es la única capa que conoce SQLite, MySQL y el SQL.

Las consultas se escriben con marcadores '?'. Para MySQL se traducen a '%s'.
Los valores siempre viajan como parámetros: nunca se concatenan en el texto SQL.
"""
import logging
import os
import sqlite3
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

from ..domain.errors import IntegrityViolation, PersistenceError

logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parents[3]
SQL_DIR = PROJECT_ROOT / "sql"

try:  # python-dotenv es opcional: si no está, se usan las variables del sistema
    from dotenv import load_dotenv
    load_dotenv(PROJECT_ROOT / ".env")
except ImportError:  # pragma: no cover
    pass


@dataclass
class DatabaseConfig:
    engine: str = "sqlite"
    sqlite_path: str = "data/viajes_aventura.db"
    mysql_host: str = "localhost"
    mysql_port: int = 3306
    mysql_user: str = ""
    mysql_password: str = ""
    mysql_database: str = "viajes_aventura"

    @classmethod
    def from_env(cls, env=None):
        env = os.environ if env is None else env
        return cls(
            engine=env.get("DB_ENGINE", "sqlite").strip().lower(),
            sqlite_path=env.get("SQLITE_PATH", "data/viajes_aventura.db"),
            mysql_host=env.get("MYSQL_HOST", "localhost"),
            mysql_port=int(env.get("MYSQL_PORT", "3306")),
            mysql_user=env.get("MYSQL_USER", ""),
            mysql_password=env.get("MYSQL_PASSWORD", ""),
            mysql_database=env.get("MYSQL_DATABASE", "viajes_aventura"),
        )


def _split_statements(script):
    """Separa un script en sentencias (los scripts del proyecto no usan ';' dentro de textos)."""
    lines = [line for line in script.splitlines() if not line.strip().startswith("--")]
    return [s.strip() for s in "\n".join(lines).split(";") if s.strip()]


class Database:
    """Conexión única con transacciones simples. Un objeto por ejecución del programa."""

    def __init__(self, config):
        self.config = config
        self.engine = config.engine
        if self.engine not in ("sqlite", "mysql"):
            raise PersistenceError("Motor de base de datos no soportado. Use sqlite o mysql.")
        self._integrity_errors = ()
        self._driver_errors = ()
        self._conn = self._open()

    # ---- conexión -------------------------------------------------------
    def _open(self):
        try:
            if self.engine == "sqlite":
                path = Path(self.config.sqlite_path)
                if str(path) != ":memory:":
                    if not path.is_absolute():
                        path = PROJECT_ROOT / path
                    path.parent.mkdir(parents=True, exist_ok=True)
                conn = sqlite3.connect(str(path))
                conn.row_factory = sqlite3.Row
                conn.execute("PRAGMA foreign_keys = ON")
                self._integrity_errors = (sqlite3.IntegrityError,)
                self._driver_errors = (sqlite3.Error,)
                return conn
            import pymysql
            from pymysql.constants import CLIENT
            self._integrity_errors = (pymysql.err.IntegrityError,)
            self._driver_errors = (pymysql.err.MySQLError,)
            return pymysql.connect(
                host=self.config.mysql_host,
                port=self.config.mysql_port,
                user=self.config.mysql_user,
                password=self.config.mysql_password,
                database=self.config.mysql_database,
                charset="utf8mb4",
                cursorclass=pymysql.cursors.DictCursor,
                client_flag=CLIENT.FOUND_ROWS,
                autocommit=False,
            )
        except ImportError as exc:
            raise PersistenceError("Falta instalar PyMySQL (pip install -r requirements.txt)") from exc
        except Exception as exc:  # error de conexión: no se muestra el detalle (puede traer credenciales)
            logger.error("No se pudo abrir la conexión (%s)", type(exc).__name__)
            raise PersistenceError("No se pudo conectar con la base de datos") from exc

    def close(self):
        self._conn.close()

    # ---- ejecución ------------------------------------------------------
    def _sql(self, sql):
        return sql.replace("?", "%s") if self.engine == "mysql" else sql

    def _run(self, sql, params):
        cursor = self._conn.cursor()
        try:
            cursor.execute(self._sql(sql), tuple(params))
            return cursor
        except self._integrity_errors as exc:
            self._conn.rollback()
            logger.warning("Restricción de integridad violada (%s)", type(exc).__name__)
            raise IntegrityViolation("La operación no cumple las reglas de la base de datos") from exc
        except self._driver_errors as exc:
            self._conn.rollback()
            logger.error("Error de base de datos (%s)", type(exc).__name__)
            raise PersistenceError("No se pudo completar la operación. Intente nuevamente") from exc

    def execute(self, sql, params=()):
        """Ejecuta INSERT/UPDATE/DELETE sin confirmar. Devuelve (id insertado, filas afectadas)."""
        cursor = self._run(sql, params)
        return cursor.lastrowid, cursor.rowcount

    def fetch_all(self, sql, params=()):
        cursor = self._run(sql, params)
        return [dict(row) for row in cursor.fetchall()]

    def fetch_one(self, sql, params=()):
        rows = self.fetch_all(sql, params)
        return rows[0] if rows else None

    def commit(self):
        self._conn.commit()

    def rollback(self):
        self._conn.rollback()

    @contextmanager
    def transaction(self):
        """Confirma al salir bien y deshace si hay error."""
        try:
            yield self
            self._conn.commit()
        except Exception:
            self._conn.rollback()
            raise

    # ---- esquema y datos de ejemplo --------------------------------------
    def run_script(self, path):
        text = Path(path).read_text(encoding="utf-8")
        if self.engine == "sqlite":
            self._conn.executescript(text)
            self._conn.execute("PRAGMA foreign_keys = ON")
        else:
            for statement in _split_statements(text):
                self._run(statement.replace("%", "%%"), ())
        self._conn.commit()

    def init_schema(self):
        self.run_script(SQL_DIR / self.engine / "schema.sql")

    def load_seed(self):
        self.run_script(SQL_DIR / "seed.sql")
