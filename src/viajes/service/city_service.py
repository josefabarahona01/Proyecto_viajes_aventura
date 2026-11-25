from ..domain.city import City
from ..domain.errors import BusinessRuleError, IntegrityViolation


class CityService:
    """Casos de uso de ciudades (RF-01 y RF-02)."""

    def __init__(self, city_repository):
        self._cities = city_repository

    def register_city(self, name, country):
        city = City(name, country)  # valida nombre y país
        if any(city.same_place_as(existing) for existing in self._cities.list_all()):
            raise BusinessRuleError("La ciudad ya existe")
        try:
            return self._cities.add(city)
        except IntegrityViolation as exc:
            raise BusinessRuleError("La ciudad ya existe") from exc

    def list_cities(self):
        return self._cities.list_all()
