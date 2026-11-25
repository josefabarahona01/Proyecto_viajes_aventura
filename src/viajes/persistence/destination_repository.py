from ..domain.city import City
from ..domain.destination import Destination

_SELECT = (
    "SELECT d.id, d.city_id, d.name, d.description, d.price, "
    "c.name AS city_name, c.country AS country "
    "FROM destinations d JOIN cities c ON c.id = d.city_id"
)


class DestinationRepository:
    """Guarda y consulta destinos. Todo el SQL de la tabla destinations vive aquí."""

    def __init__(self, db):
        self._db = db

    @staticmethod
    def _to_destination(row):
        city = City(name=row["city_name"], country=row["country"], id=row["city_id"])
        return Destination(
            city_id=row["city_id"], name=row["name"], description=row["description"],
            price=row["price"], id=row["id"], city=city,
        )

    def add(self, destination):
        with self._db.transaction():
            new_id, _ = self._db.execute(
                "INSERT INTO destinations (city_id, name, description, price) VALUES (?, ?, ?, ?)",
                (destination.city_id, destination.name, destination.description, destination.price),
            )
        destination.id = new_id
        return destination

    def get(self, destination_id):
        row = self._db.fetch_one(_SELECT + " WHERE d.id = ?", (destination_id,))
        return self._to_destination(row) if row else None

    def list_all(self):
        rows = self._db.fetch_all(_SELECT + " ORDER BY d.id")
        return [self._to_destination(row) for row in rows]

    def update(self, destination):
        with self._db.transaction():
            self._db.execute(
                "UPDATE destinations SET city_id = ?, name = ?, description = ?, price = ? WHERE id = ?",
                (destination.city_id, destination.name, destination.description,
                 destination.price, destination.id),
            )

    def delete(self, destination_id):
        with self._db.transaction():
            self._db.execute("DELETE FROM destinations WHERE id = ?", (destination_id,))

    def names_in_city(self, city_id):
        """Devuelve (id, nombre) de los destinos de una ciudad, para detectar duplicados."""
        rows = self._db.fetch_all("SELECT id, name FROM destinations WHERE city_id = ?", (city_id,))
        return [(row["id"], row["name"]) for row in rows]

    def count_packages_using(self, destination_id):
        row = self._db.fetch_one(
            "SELECT COUNT(*) AS total FROM package_destinations WHERE destination_id = ?",
            (destination_id,),
        )
        return int(row["total"])
