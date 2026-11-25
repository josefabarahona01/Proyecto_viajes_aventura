from .validation import clean_text


class City:
    """Ciudad. Protege que nombre y país sean válidos desde que se crea el objeto."""

    NAME_MAX = 100
    COUNTRY_MAX = 60

    def __init__(self, name, country, id=None):
        self.id = id
        self.name = name
        self.country = country

    @property
    def name(self):
        return self._name

    @name.setter
    def name(self, value):
        self._name = clean_text(value, "El nombre", self.NAME_MAX)

    @property
    def country(self):
        return self._country

    @country.setter
    def country(self, value):
        self._country = clean_text(value, "El país", self.COUNTRY_MAX)

    def same_place_as(self, other):
        """True si es la misma ciudad (nombre y país iguales sin distinguir mayúsculas)."""
        return (self.name.casefold() == other.name.casefold()
                and self.country.casefold() == other.country.casefold())
