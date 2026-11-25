"""Raíz de composición: único lugar que une las capas (persistencia -> servicio)."""
from .persistence.city_repository import CityRepository
from .persistence.database import Database, DatabaseConfig
from .persistence.destination_repository import DestinationRepository
from .service.city_service import CityService
from .service.destination_service import DestinationService


def build_services(config=None):
    """Crea la conexión, los repositorios y los servicios. Devuelve (db, destinos, ciudades)."""
    db = Database(config or DatabaseConfig.from_env())
    db.init_schema()
    cities = CityRepository(db)
    destinations = DestinationRepository(db)
    return db, DestinationService(destinations, cities), CityService(cities)
