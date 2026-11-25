# Viajes Aventura · Sprint 2

Diseño integrado de los tres hitos (Destinos, Paquetes, Reservas y viaje) y CRUD de **Destinos** por capas con SQLite y MySQL.

## Requisitos
- Python 3.10 o superior
- `pip install -r requirements.txt` (python-dotenv, PyMySQL, pytest)
- Para MySQL: servidor MySQL 8.0.16 o superior (por las restricciones CHECK)

## Configuración
1. Copie `.env.example` a `.env` (el archivo `.env` no se versiona).
2. Elija el motor con `DB_ENGINE=sqlite` o `DB_ENGINE=mysql`.

### SQLite (por defecto)
No requiere más pasos. El archivo se crea en `data/viajes_aventura.db`.

### MySQL
```sql
CREATE DATABASE viajes_aventura CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'viajes_user'@'localhost' IDENTIFIED BY 'cambie_esta_clave';
GRANT ALL PRIVILEGES ON viajes_aventura.* TO 'viajes_user'@'localhost';
```
Luego complete `MYSQL_*` en `.env`. Las tablas se crean solas al iniciar (`sql/mysql/schema.sql`).

## Uso
```
python main.py demo    # CRUD reproducible con tres destinos ficticios y casos de error
python main.py         # menú interactivo (listar, registrar, modificar, eliminar)
python main.py list    # lista lo guardado: sirve para comprobar la persistencia al reiniciar
python main.py seed    # carga los datos de ejemplo completos (sql/seed.sql)
```
Para repetir la demostración con el otro motor, cambie `DB_ENGINE` en `.env` y ejecute los mismos comandos.

## Pruebas
```
python -m pytest
```
Cubren validaciones, CRUD, política de eliminación, restricciones de la base, persistencia al reabrir, inyección SQL y la separación por capas.

Validación del diseño (diez preguntas): `python scripts/run_validation.py` → `docs/respuestas_validacion.md`.

## Política de retiro de destinos
Un destino se elimina **solo si ningún paquete lo usa**. Si lo usa, se rechaza con «El destino pertenece a un paquete» y no cambia nada. Así los viajes anteriores conservan su información. La clave foránea `ON DELETE RESTRICT` es la última barrera.

## Arquitectura
| Capa | Carpeta | Responsabilidad |
|---|---|---|
| Presentación | `src/viajes/presentation` | Pide datos y muestra resultados. Sin SQL. |
| Servicio/Negocio | `src/viajes/service` | Casos de uso y reglas (ciudad existe, sin duplicados, destino en uso). |
| Dominio | `src/viajes/domain` | `City`, `Destination` y errores. Protegen datos válidos. |
| Persistencia | `src/viajes/persistence` | Todo el SQL, conexiones SQLite/MySQL, consultas parametrizadas. |

`src/viajes/app.py` es la raíz de composición que une las capas. Diagramas en `docs/diagramas/`.

## Alcance y pendientes
- Autenticación, roles y hash de contraseñas llegan en el Hito 2 (los `password_hash` del seed son marcadores).
- Paquetes y reservas: el modelo físico y los scripts ya existen; su código llega en las próximas clases.
