import pytest

from viajes.app import build_services
from viajes.persistence.database import DatabaseConfig


@pytest.fixture
def db_path(tmp_path):
    return str(tmp_path / "test.db")


@pytest.fixture
def stack(db_path):
    db, destinations, cities = build_services(DatabaseConfig(engine="sqlite", sqlite_path=db_path))
    yield db, destinations, cities
    db.close()


@pytest.fixture
def seeded(stack):
    db, destinations, cities = stack
    db.load_seed()
    return db, destinations, cities
