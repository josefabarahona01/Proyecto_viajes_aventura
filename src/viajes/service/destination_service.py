from ..domain.destination import Destination
from ..domain.errors import BusinessRuleError, IntegrityViolation, NotFoundError
from ..domain.validation import parse_id


class DestinationService:
    """Casos de uso de destinos (RF-03, RF-04, RF-05 y RF-06).

    Política de retiro acordada: un destino se elimina solo si ningún paquete lo usa.
    Si algún paquete lo usa, se rechaza y el destino y los viajes asociados no cambian.
    """

    def __init__(self, destination_repository, city_repository):
        self._destinations = destination_repository
        self._cities = city_repository

    # ---- ayudas internas ------------------------------------------------
    def _require_city(self, city_id):
        if self._cities.get(city_id) is None:
            raise NotFoundError("La ciudad no existe")

    def _ensure_name_free(self, city_id, name, ignore_id=None):
        for other_id, other_name in self._destinations.names_in_city(city_id):
            if other_id != ignore_id and other_name.casefold() == name.casefold():
                raise BusinessRuleError("El destino ya existe en esa ciudad")

    def _require_destination(self, destination_id):
        destination_id = parse_id(destination_id, "El destino no existe")
        destination = self._destinations.get(destination_id)
        if destination is None:
            raise NotFoundError("El destino no existe")
        return destination

    # ---- casos de uso ---------------------------------------------------
    def register_destination(self, city_id, name, description, price):
        destination = Destination(city_id, name, description, price)  # valida todos los datos
        self._require_city(destination.city_id)
        self._ensure_name_free(destination.city_id, destination.name)
        try:
            created = self._destinations.add(destination)
        except IntegrityViolation as exc:
            raise BusinessRuleError("No se pudo guardar el destino: datos repetidos o inválidos") from exc
        return self._destinations.get(created.id)

    def modify_destination(self, destination_id, city_id=None, name=None, description=None, price=None):
        """Cambia solo los campos entregados. description="" borra la descripción."""
        current = self._require_destination(destination_id)
        new_city = current.city_id if city_id is None else city_id
        new_name = current.name if name is None else name
        new_description = current.description if description is None else description
        new_price = current.price if price is None else price
        candidate = Destination(new_city, new_name, new_description, new_price, id=current.id)
        if candidate.city_id != current.city_id:
            self._require_city(candidate.city_id)
        self._ensure_name_free(candidate.city_id, candidate.name, ignore_id=current.id)
        try:
            self._destinations.update(candidate)
        except IntegrityViolation as exc:
            raise BusinessRuleError("No se pudo guardar el destino: datos repetidos o inválidos") from exc
        return self._destinations.get(current.id)

    def delete_destination(self, destination_id):
        destination = self._require_destination(destination_id)
        if self._destinations.count_packages_using(destination.id) > 0:
            raise BusinessRuleError("El destino pertenece a un paquete")
        try:
            self._destinations.delete(destination.id)
        except IntegrityViolation as exc:  # última barrera: la clave foránea RESTRICT
            raise BusinessRuleError("El destino pertenece a un paquete") from exc

    def list_destinations(self):
        return self._destinations.list_all()

    def get_destination(self, destination_id):
        return self._require_destination(destination_id)
