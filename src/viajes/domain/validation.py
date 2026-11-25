"""Validaciones reutilizables de la capa de dominio."""
import math
import re

from .errors import ValidationError

_NUMBER_RE = re.compile(r"^-?\d+(\.\d+)?$")


def clean_text(value, label, max_length, required=True):
    """Devuelve el texto sin espacios sobrantes o lanza ValidationError.

    Con required=False devuelve None cuando el texto viene vacío.
    """
    if value is None:
        value = ""
    if not isinstance(value, str):
        raise ValidationError(f"{label} debe ser texto")
    text = value.strip()
    if not text:
        if required:
            raise ValidationError(f"{label} es obligatorio")
        return None
    if len(text) > max_length:
        raise ValidationError(f"{label} no puede superar {max_length} caracteres")
    return text


def parse_price(value):
    """Convierte a número >= 0. Acepta int, float o texto como '150000' o '1500.50'."""
    if isinstance(value, bool) or value is None:
        raise ValidationError("El precio debe ser un número")
    if isinstance(value, str):
        text = value.strip()
        if not _NUMBER_RE.match(text):
            raise ValidationError("El precio debe ser un número")
        number = float(text)
    elif isinstance(value, (int, float)):
        number = float(value)
    else:
        raise ValidationError("El precio debe ser un número")
    if not math.isfinite(number):
        raise ValidationError("El precio debe ser un número")
    if number < 0:
        raise ValidationError("El precio no puede ser negativo")
    return number


def parse_id(value, message):
    """Convierte un identificador a entero positivo o lanza ValidationError(message)."""
    if isinstance(value, bool):
        raise ValidationError(message)
    if isinstance(value, str):
        text = value.strip()
        if not text.isdigit():
            raise ValidationError(message)
        value = int(text)
    if not isinstance(value, int) or value < 1:
        raise ValidationError(message)
    return value
