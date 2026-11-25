from ..domain.city import City


class CityRepository:
    """Guarda y consulta ciudades. Todo el SQL de la tabla cities vive aquí."""

    def __init__(self, db):
        self._db = db

    @staticmethod
    def _to_city(row):
        return City(name=row["name"], country=row["country"], id=row["id"])

    def add(self, city):
        with self._db.transaction():
            city_id, _ = self._db.execute(
                "INSERT INTO cities (name, country) VALUES (?, ?)",
                (city.name, city.country),
            )
        city.id = city_id
        return city

    def get(self, city_id):
        row = self._db.fetch_one("SELECT id, name, country FROM cities WHERE id = ?", (city_id,))
        return self._to_city(row) if row else None

    def list_all(self):
        rows = self._db.fetch_all("SELECT id, name, country FROM cities ORDER BY name, country")
        return [self._to_city(row) for row in rows]
