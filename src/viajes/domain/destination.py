from .validation import clean_text, parse_id, parse_price


class Destination:
    """Destino turístico. Un destino válido siempre tiene ciudad, nombre y precio >= 0."""

    NAME_MAX = 100
    DESCRIPTION_MAX = 255

    def __init__(self, city_id, name, description, price, id=None, city=None):
        self.id = id
        self.city_id = city_id
        self.name = name
        self.description = description
        self.price = price
        self.city = city  # City cargada por el repositorio (solo lectura para mostrar)

    @property
    def city_id(self):
        return self._city_id

    @city_id.setter
    def city_id(self, value):
        self._city_id = parse_id(value, "Debe indicar una ciudad válida")

    @property
    def name(self):
        return self._name

    @name.setter
    def name(self, value):
        self._name = clean_text(value, "El nombre", self.NAME_MAX)

    @property
    def description(self):
        return self._description

    @description.setter
    def description(self, value):
        self._description = clean_text(value, "La descripción", self.DESCRIPTION_MAX, required=False)

    @property
    def price(self):
        return self._price

    @price.setter
    def price(self, value):
        self._price = parse_price(value)
