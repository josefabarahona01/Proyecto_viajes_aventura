import pytest

from viajes.domain.errors import BusinessRuleError, NotFoundError, ValidationError


@pytest.fixture
def ready(stack):
    db, destinations, cities = stack
    city = cities.register_city("Santiago", "Chile")
    return db, destinations, cities, city


def test_register_and_list(ready):
    _, destinations, _, city = ready
    created = destinations.register_destination(city.id, "Cerro San Cristóbal", "Mirador", "25000")
    assert created.id is not None and created.price == 25000
    listing = destinations.list_destinations()
    assert [d.name for d in listing] == ["Cerro San Cristóbal"]
    assert listing[0].city.name == "Santiago" and listing[0].city.country == "Chile"


def test_empty_list(stack):
    assert stack[1].list_destinations() == []


@pytest.mark.parametrize("name,price,message", [
    ("", "100", "El nombre es obligatorio"),
    ("   ", "100", "El nombre es obligatorio"),
    ("X" * 101, "100", "El nombre no puede superar 100 caracteres"),
    ("Ok", "-5", "El precio no puede ser negativo"),
    ("Ok", "abc", "El precio debe ser un número"),
    ("Ok", "", "El precio debe ser un número"),
    ("Ok", "nan", "El precio debe ser un número"),
])
def test_invalid_input_is_rejected_and_nothing_saved(ready, name, price, message):
    _, destinations, _, city = ready
    with pytest.raises(ValidationError, match=message):
        destinations.register_destination(city.id, name, "", price)
    assert destinations.list_destinations() == []


def test_description_over_255_rejected(ready):
    _, destinations, _, city = ready
    with pytest.raises(ValidationError, match="255"):
        destinations.register_destination(city.id, "Ok", "d" * 256, "1")
    destinations.register_destination(city.id, "Ok", "d" * 255, "1")


def test_unknown_city_rejected(ready):
    _, destinations, _, _ = ready
    with pytest.raises(NotFoundError, match="La ciudad no existe"):
        destinations.register_destination(999, "Ok", "", "1")


def test_duplicate_name_in_same_city_rejected_case_insensitive(ready):
    _, destinations, cities, city = ready
    destinations.register_destination(city.id, "Cerro", "", "1")
    with pytest.raises(BusinessRuleError, match="ya existe"):
        destinations.register_destination(city.id, "CERRO", "", "2")
    other = cities.register_city("Mendoza", "Argentina")
    destinations.register_destination(other.id, "Cerro", "", "2")  # otra ciudad: permitido


def test_modify_changes_only_given_fields(ready):
    _, destinations, _, city = ready
    d = destinations.register_destination(city.id, "Cerro", "Mirador", "150000")
    updated = destinations.modify_destination(d.id, price="160000")
    assert updated.price == 160000 and updated.name == "Cerro" and updated.description == "Mirador"
    cleared = destinations.modify_destination(d.id, description="")
    assert cleared.description is None


def test_modify_unknown_destination_changes_nothing(ready):
    _, destinations, _, city = ready
    destinations.register_destination(city.id, "Cerro", "", "10")
    with pytest.raises(NotFoundError, match="El destino no existe"):
        destinations.modify_destination(999, price="1")
    assert destinations.list_destinations()[0].price == 10


def test_modify_to_invalid_value_keeps_old_data(ready):
    _, destinations, _, city = ready
    d = destinations.register_destination(city.id, "Cerro", "", "10")
    with pytest.raises(ValidationError):
        destinations.modify_destination(d.id, price="-1")
    assert destinations.get_destination(d.id).price == 10


def test_delete_unused_destination(ready):
    _, destinations, _, city = ready
    d = destinations.register_destination(city.id, "Cerro", "", "10")
    destinations.delete_destination(d.id)
    assert destinations.list_destinations() == []


def test_delete_unknown_destination(ready):
    with pytest.raises(NotFoundError, match="El destino no existe"):
        ready[1].delete_destination(999)


def test_delete_destination_used_by_package_is_rejected(seeded):
    _, destinations, _ = seeded
    before = len(destinations.list_destinations())
    with pytest.raises(BusinessRuleError, match="El destino pertenece a un paquete"):
        destinations.delete_destination(1)
    assert len(destinations.list_destinations()) == before


def test_delete_unused_seed_destination(seeded):
    _, destinations, _ = seeded  # el destino 4 (Aconcagua) lo usa el paquete 3 -> se crea uno libre
    city_id = destinations.get_destination(1).city_id
    free = destinations.register_destination(city_id, "Libre", "", "1")
    destinations.delete_destination(free.id)


def test_sql_injection_text_is_stored_as_plain_text(ready):
    db, destinations, _, city = ready
    evil = "x'); DROP TABLE destinations; --"
    destinations.register_destination(city.id, evil, "", "1")
    assert destinations.list_destinations()[0].name == evil
    assert db.fetch_one("SELECT COUNT(*) AS n FROM destinations")["n"] == 1


def test_cities_validation(stack):
    _, _, cities = stack
    with pytest.raises(ValidationError, match="El nombre es obligatorio"):
        cities.register_city("", "Chile")
    with pytest.raises(ValidationError, match="El país es obligatorio"):
        cities.register_city("Puerto Natales", " ")
    cities.register_city("Puerto Natales", "Chile")
    with pytest.raises(BusinessRuleError, match="La ciudad ya existe"):
        cities.register_city("puerto natales", "CHILE")
    assert len(cities.list_cities()) == 1
