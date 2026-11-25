"""Demostración reproducible del CRUD con tres destinos ficticios."""
from ..domain.errors import AppError
from .cli import format_city_table, format_destination_table


def run_demo(destination_service, city_service, print_fn=print):
    def step(title, action):
        print_fn(f"\n--- {title}")
        try:
            result = action()
            if result is not None:
                print_fn(result)
        except AppError as error:
            print_fn(f"Rechazado: {error}")

    cities = {}
    for name, country in (("Santiago", "Chile"), ("Buenos Aires", "Argentina"), ("Mendoza", "Argentina")):
        def register(name=name, country=country):
            cities[name] = city_service.register_city(name, country).id
            return f"Ciudad {name} registrada"
        step(f"Registrar ciudad {name}", register)
    if len(cities) < 3:  # ya existían: se reutilizan
        existing = {c.name: c.id for c in city_service.list_cities()}
        cities = {n: existing[n] for n in ("Santiago", "Buenos Aires", "Mendoza") if n in existing}

    step("Listar ciudades", lambda: format_city_table(city_service.list_cities()))

    samples = (
        ("Santiago", "Cerro San Cristóbal Demo", "Mirador y parque urbano", "25000"),
        ("Buenos Aires", "Barrio San Telmo Demo", "Recorrido histórico", "30000"),
        ("Mendoza", "Ruta del Vino Demo", "Visita a bodegas", "45000"),
    )
    created = []
    for city, name, description, price in samples:
        def register(city=city, name=name, description=description, price=price):
            destination = destination_service.register_destination(cities[city], name, description, price)
            created.append(destination.id)
            return f"Destino registrado con id {destination.id}"
        step(f"Registrar destino {name}", register)

    step("Listar destinos", lambda: format_destination_table(destination_service.list_destinations()))

    if created:
        first = created[0]
        step(f"Modificar precio del destino {first} a 28000",
             lambda: destination_service.modify_destination(first, price="28000") and "Destino modificado")

    print_fn("\n=== Casos de error esperados ===")
    step("Precio negativo", lambda: destination_service.register_destination(cities["Santiago"], "X", "", "-5"))
    step("Ciudad inexistente", lambda: destination_service.register_destination(999, "X", "", "100"))
    step("Nombre vacío", lambda: destination_service.register_destination(cities["Santiago"], "  ", "", "100"))
    step("Precio con letras", lambda: destination_service.register_destination(cities["Santiago"], "X", "", "abc"))
    step("Modificar destino 999", lambda: destination_service.modify_destination(999, price="1"))
    step("Eliminar destino 999", lambda: destination_service.delete_destination(999))
    step("Texto con intento de inyección SQL (se guarda como texto)",
         lambda: destination_service.register_destination(
             cities["Santiago"], "x'); DROP TABLE destinations; --", "", "10") and "Guardado como texto normal")

    if created:
        last = created[-1]
        step(f"Eliminar destino {last} (sin paquetes)",
             lambda: destination_service.delete_destination(last) or "Destino eliminado")
    step("Listar destinos al final", lambda: format_destination_table(destination_service.list_destinations()))
