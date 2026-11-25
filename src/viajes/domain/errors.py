"""Errores de la aplicación. Los mensajes están en español y son seguros de mostrar al usuario."""


class AppError(Exception):
    """Base de los errores que se muestran al usuario tal cual."""


class ValidationError(AppError):
    """Un dato de entrada no cumple las reglas (obligatorio, largo, formato, rango)."""


class NotFoundError(AppError):
    """El registro pedido no existe."""


class BusinessRuleError(AppError):
    """Se intenta una acción que rompe una regla del negocio (duplicado, destino en uso, etc.)."""


class PersistenceError(AppError):
    """Falla técnica de la base de datos. El detalle técnico no se muestra al usuario."""


class IntegrityViolation(PersistenceError):
    """La base de datos rechazó la operación por una restricción (clave foránea, única, CHECK)."""
