"""Application settings, read from environment variables.

Real values live in a local `.env` file (never versioned).
`.env.example` documents the available variables.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DB_PATH = "data/viajes_aventura.db"


@dataclass(frozen=True)
class Settings:
    """Immutable settings used by the persistence layer."""

    db_path: Path


def load_settings(env_file: Path | str | None = None) -> Settings:
    """Load settings from `.env` (if present) and the process environment.

    Relative database paths are resolved from the project root, so the result
    does not depend on the directory the program is launched from.
    """
    load_dotenv(env_file or PROJECT_ROOT / ".env")

    raw_path = os.getenv("DB_PATH", DEFAULT_DB_PATH).strip()
    if not raw_path:
        raise ValueError("La variable DB_PATH no puede estar vacía.")

    db_path = Path(raw_path)
    if not db_path.is_absolute():
        db_path = PROJECT_ROOT / db_path
    return Settings(db_path=db_path)
