"""Menú de consola. Solo pide datos, llama a los servicios y muestra resultados.

No importa sqlite3, pymysql ni la capa de persistencia (RNF-10).
"""
from ..domain.errors import AppError

MENU = """
=== Viajes Aventura · Destinos ===
1. Listar destinos
2. Registrar destino
3. Modificar destino
4. Eliminar destino
5. Listar ciudades
6. Registrar ciudad
0. Salir
"""


def format_price(value):
    return f"{value:,.0f}".replace(",", ".") if float(value).is_integer() else f"{value:,.2f}"


def format_destination_table(destinations):
    if not destinations:
        return "No hay destinos registrados"
    lines = [f"{'ID':<4}{'Nombre':<34}{'Ciudad':<18}{'País':<14}{'Precio':>10}"]
    for d in destinations:
        lines.append(f"{d.id:<4}{d.name[:32]:<34}{d.city.name[:16]:<18}{d.city.country[:12]:<14}{format_price(d.price):>10}")
    return "\n".join(lines)


def format_city_table(cities):
    if not cities:
        return "No hay ciudades registradas"
    lines = [f"{'ID':<4}{'Nombre':<30}{'País':<20}"]
    lines += [f"{c.id:<4}{c.name[:28]:<30}{c.country[:18]:<20}" for c in cities]
    return "\n".join(lines)


class DestinationMenu:
    def __init__(self, destination_service, city_service, input_fn=input, print_fn=print):
        self._destinations = destination_service
        self._cities = city_service
        self._input = input_fn
        self._print = print_fn

    def run(self):
        actions = {
            "1": self._list_destinations,
            "2": self._register_destination,
            "3": self._modify_destination,
            "4": self._delete_destination,
            "5": self._list_cities,
            "6": self._register_city,
        }
        while True:
            self._print(MENU)
            choice = self._input("Opción: ").strip()
            if choice == "0":
                self._print("Hasta pronto")
                return
            action = actions.get(choice)
            if action is None:
                self._print("Opción no válida")
                continue
            try:
                action()
            except AppError as error:
                self._print(f"Error: {error}")

    # ---- acciones -------------------------------------------------------
    def _list_destinations(self):
        self._print(format_destination_table(self._destinations.list_destinations()))

    def _list_cities(self):
        self._print(format_city_table(self._cities.list_cities()))

    def _register_city(self):
        name = self._input("Nombre de la ciudad: ")
        country = self._input("País: ")
        city = self._cities.register_city(name, country)
        self._print(f"Ciudad registrada con id {city.id}")

    def _register_destination(self):
        self._print(format_city_table(self._cities.list_cities()))
        city_id = self._input("Id de la ciudad: ")
        name = self._input("Nombre del destino: ")
        description = self._input("Descripción (opcional): ")
        price = self._input("Precio: ")
        destination = self._destinations.register_destination(city_id, name, description, price)
        self._print(f"Destino registrado con id {destination.id}")

    def _modify_destination(self):
        destination_id = self._input("Id del destino a modificar: ")
        current = self._destinations.get_destination(destination_id)
        self._print("Deje en blanco para mantener el valor actual. Escriba - para borrar la descripción.")
        city_id = self._input(f"Id de ciudad [{current.city_id}]: ").strip() or None
        name = self._input(f"Nombre [{current.name}]: ").strip() or None
        description = self._input(f"Descripción [{current.description or ''}]: ").strip()
        if description == "":
            description = None
        elif description == "-":
            description = ""
        price = self._input(f"Precio [{format_price(current.price)}]: ").strip() or None
        self._destinations.modify_destination(destination_id, city_id, name, description, price)
        self._print("Destino modificado")

    def _delete_destination(self):
        destination_id = self._input("Id del destino a eliminar: ")
        self._destinations.delete_destination(destination_id)
        self._print("Destino eliminado")
