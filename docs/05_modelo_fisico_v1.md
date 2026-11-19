# Viajes Aventura — Modelo físico v1 (SQLite)

**Asignatura:** TI3021 · **Unidad 4 / ES4** · **Hito:** Sprint 1 · Clase 2
**Documento:** `docs/05_modelo_fisico_v1.md` · **Versión:** 2.0
**Parte de:** `docs/02_modelo_bd_borrador.md` (modelo lógico v2.0)
**Script ejecutable:** `src/viajes_aventura/persistence/schema.sql`
**Requerimientos de referencia:** `docs/01_analisis_y_requerimientos.md` (v2.0)

> El modelo lógico no cambia: 6 tablas y 7 relaciones. Aquí está escrito para SQLite, con las restricciones reales, comprobadas por pruebas automáticas (`tests/test_sqlite_connection.py`). MySQL se incorpora en el Hito 2.

---

## 1. Qué agrega el modelo físico al modelo lógico

| N° | Decisión física | Por qué | Requerimiento |
|----|-----------------|---------|---------------|
| C1 | `CHECK (typeof(...))` en precios, costos y cupos | SQLite acepta texto como `'abc'` en una columna numérica y lo compara como "mayor que 0". Sin esta restricción, `price = 'abc'` se guardaría | RNF-01 |
| C2 | Validación de largo (`length`) en nombres, correo, descripciones y hash | SQLite no hace cumplir el largo de `VARCHAR(n)`; un nombre de 300 caracteres se guardaría igual | RNF-01 |
| C3 | `users.email` debe estar en minúsculas | Hace efectivo el `UNIQUE`: "ANA@correo.cl" y "ana@correo.cl" son el mismo correo | RF-12 |
| C4 | `start_date`, `end_date` y `reservation_date` se validan como fechas reales (`date(x) = x`) | Las columnas son texto de 10 caracteres; esto rechaza `2026-13-32` o `19/11/2026` | RF-09 |
| C5 | Índices en `destinations.city_id`, `package_destinations.destination_id`, `reservations.user_id` y `reservations.package_id` | Aceleran las consultas por clave foránea y la verificación de `RESTRICT` | RNF-08 |
| C6 | Las claves foráneas se activan en cada conexión (`PRAGMA foreign_keys = ON`) y se verifica | En SQLite están **desactivadas por defecto** | RNF-08 |
| C7 | El script es idempotente (`IF NOT EXISTS`) | Se puede ejecutar muchas veces sin error | RNF-12 |
| C8 | `price` y `total_cost` son `REAL`, como en el diagrama del equipo | Se respeta el diagrama. Ver el riesgo en la sección 5 | S2 |

## 2. Resumen de tablas, PK y FK

| Tabla | PK | FK | Al eliminar |
|-------|----|----|-------------|
| `users` | `id` | — | — |
| `cities` | `id` | — | — |
| `destinations` | `id` | `city_id` → `cities.id` | RESTRICT |
| `packages` | `id` | — | — |
| `package_destinations` | (`package_id`, `destination_id`) | `package_id` → `packages.id` | CASCADE |
| | | `destination_id` → `destinations.id` | RESTRICT |
| `reservations` | `id` | `user_id` → `users.id` | RESTRICT |
| | | `package_id` → `packages.id` | RESTRICT |

## 3. Diagrama entidad-relación (Mermaid)

```mermaid
erDiagram
    USERS ||--o{ RESERVATIONS : "makes"
    PACKAGES ||--o{ RESERVATIONS : "receives"
    CITIES ||--o{ DESTINATIONS : "has"
    PACKAGES ||--|{ PACKAGE_DESTINATIONS : "includes"
    DESTINATIONS ||--o{ PACKAGE_DESTINATIONS : "is part of"

    USERS {
        INTEGER id PK
        VARCHAR name
        VARCHAR email UK
        VARCHAR password_hash
        VARCHAR role
    }

    CITIES {
        INTEGER id PK
        VARCHAR name
        VARCHAR country
    }

    DESTINATIONS {
        INTEGER id PK
        INTEGER city_id FK
        VARCHAR name
        VARCHAR description
        REAL price
    }

    PACKAGES {
        INTEGER id PK
        VARCHAR name UK
        VARCHAR description
        VARCHAR start_date
        VARCHAR end_date
        REAL total_cost
        INTEGER available_slots
    }

    PACKAGE_DESTINATIONS {
        INTEGER package_id PK, FK
        INTEGER destination_id PK, FK
    }

    RESERVATIONS {
        INTEGER id PK
        INTEGER user_id FK
        INTEGER package_id FK
        VARCHAR reservation_date
    }
```

## 4. Qué asegura la base de datos y qué asegura la lógica de negocio

| Regla | La asegura | Prueba |
|-------|------------|--------|
| Un destino pertenece a una ciudad real | Base de datos (FK) | `test_destination_with_unknown_city_is_rejected` |
| No se borra una ciudad con destinos | Base de datos (`RESTRICT`) | `test_city_with_destinations_cannot_be_deleted` |
| Un paquete puede tener varios destinos (RF-08) | Base de datos (tabla intermedia) | `test_package_can_have_several_destinations` |
| Un destino puede estar en varios paquetes | Base de datos | `test_destination_can_belong_to_several_packages` |
| Un destino no se repite en un paquete | Base de datos (PK compuesta) | `test_same_destination_twice_in_a_package_is_rejected` |
| No se vincula un destino inexistente | Base de datos (FK) | `test_link_with_unknown_destination_is_rejected` |
| No se borra un destino usado por un paquete (RF-05) | Base de datos (`RESTRICT`) | `test_destination_used_by_a_package_cannot_be_deleted` |
| Un destino sin paquetes sí se borra | Base de datos | `test_destination_without_packages_can_be_deleted` |
| Al borrar un paquete se borran sus vínculos | Base de datos (`CASCADE`) | `test_deleting_a_package_removes_its_links` |
| Una reserva apunta a paquete y usuario reales | Base de datos (FK) | `test_reservation_with_unknown_package_is_rejected`, `test_reservation_with_unknown_user_is_rejected` |
| No se borra un paquete ni un usuario con reservas | Base de datos (`RESTRICT`) | `test_package_with_reservations_cannot_be_deleted`, `test_user_with_reservations_cannot_be_deleted` |
| Cada reserva tiene un número único | Base de datos (PK) | `test_reservation_ids_are_unique_numbers` |
| Correo único, en minúsculas y de máximo 150 caracteres | Base de datos | `test_duplicate_email_is_rejected`, `test_uppercase_email_is_rejected`, `test_email_longer_than_150_chars_is_rejected` |
| Roles permitidos y rol por defecto | Base de datos (`CHECK`, `DEFAULT`) | `test_unknown_role_is_rejected`, `test_new_user_defaults_to_customer_role` |
| Ciudades y destinos sin duplicados | Base de datos (`UNIQUE`) | `test_duplicate_city_is_rejected`, `test_duplicate_destination_in_same_city_is_rejected` |
| Mismo nombre de destino en otra ciudad es válido | Base de datos | `test_same_destination_name_in_other_city_is_accepted` |
| Precio no negativo y numérico | Base de datos (`CHECK`) | `test_negative_destination_price_is_rejected`, `test_text_in_price_column_is_rejected` |
| Nombres no vacíos y de largo máximo | Base de datos (`CHECK`) | `test_empty_destination_name_is_rejected`, `test_destination_name_longer_than_100_chars_is_rejected`, `test_empty_city_name_is_rejected` |
| Descripción de máximo 255 caracteres | Base de datos (`CHECK`) | `test_destination_description_longer_than_255_chars_is_rejected` |
| Fechas reales y término no anterior al inicio | Base de datos (`CHECK`) | `test_package_end_date_before_start_date_is_rejected`, `test_invalid_package_date_is_rejected`, `test_invalid_reservation_date_is_rejected` |
| Cupos nunca negativos (RNF-13); 0 cupos es válido ("Agotado") | Base de datos (`CHECK`) | `test_negative_available_slots_are_rejected`, `test_zero_available_slots_are_accepted` |
| La conexión funciona, activa las claves foráneas y falla con mensaje en español si la ruta es inválida | Capa de persistencia | `test_connection_executes_simple_query`, `test_foreign_keys_are_enabled`, `test_invalid_path_raises_spanish_error` |
| El esquema crea las 6 tablas y se puede ejecutar varias veces | Capa de persistencia | `test_schema_creates_all_expected_tables`, `test_schema_is_idempotent` |
| Si ocurre un error, los cambios se revierten | Capa de persistencia | `test_connection_scope_rolls_back_on_error` |
| Precio 0 es válido; cupos y nombre de paquete con datos inválidos se rechazan | Base de datos (`CHECK`, `UNIQUE`) | `test_zero_destination_price_is_accepted`, `test_text_in_slots_column_is_rejected`, `test_duplicate_package_name_is_rejected` |
| Texto malicioso se guarda como texto (parámetros) | Capa de persistencia | `test_sql_injection_text_is_stored_as_plain_text` |
| Los datos sobreviven al cerrar el programa (RNF-07) | Base de datos | `test_data_persists_after_closing_and_reopening` |
| Fecha de inicio no anterior a hoy (RF-09) | **Lógica de negocio** (Hito 2) | Pendiente |
| Al menos un destino por paquete (RF-07, RF-08) | **Lógica de negocio** (Hito 2) | Pendiente |
| `total_cost` igual a la suma de los precios (RF-10) | **Lógica de negocio** (Hito 2) | Pendiente |
| Cupos suficientes y descuento de 1 cupo en la misma transacción (RF-14, RNF-13) | **Lógica de negocio** (Hito 2) | Pendiente |
| Contraseña con política y hash (RNF-03, RNF-04) | **Lógica de negocio** (Hito 2) | Pendiente |

## 5. Decisiones técnicas y riesgos

| Tema | Detalle |
|------|---------|
| Dinero como `REAL` | Los números decimales binarios pueden dar errores de redondeo (por ejemplo, 0,1 + 0,2). Como el CLP no usa decimales, una alternativa más segura es `INTEGER`. Se mantiene `REAL` por el diagrama del equipo y queda anotado en `04_revision_docente.md` |
| Fechas como texto | `VARCHAR(10)` en formato `AAAA-MM-DD`, validado como fecha real. Ese formato se ordena correctamente como texto |
| Reserva sin hora ni cantidad | Se guarda solo la fecha y cada reserva ocupa 1 cupo (S4, S6) |
| Tablas `STRICT` | No se usan porque no admiten tipos como `VARCHAR`; se reemplazan por los `CHECK (typeof ...)` |
| MySQL (Hito 2) | El esquema deberá adaptarse: `AUTOINCREMENT` pasa a `AUTO_INCREMENT`, los `CHECK` con `typeof()` y `date()` se reemplazan por tipos `DATE` y `DECIMAL`, y las claves foráneas se aplican por defecto |

## 6. Script SQL del modelo físico v1

Copia del archivo `src/viajes_aventura/persistence/schema.sql`. Si cambia, hay que actualizar ambos.

```sql
-- Viajes Aventura - physical model v1 (SQLite)
-- Convention: SQL in English, user messages in Spanish.
-- IMPORTANT: SQLite does not enforce foreign keys by default.
-- Every connection must run: PRAGMA foreign_keys = ON (done in connection.py).
-- Dates are stored as text YYYY-MM-DD (VARCHAR(10)) and validated with date().
-- Numeric columns also check typeof() because SQLite would otherwise accept text there.
-- The script is idempotent: it can be executed many times without errors.

CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    name          VARCHAR(100) NOT NULL
                  CHECK (length(trim(name)) BETWEEN 1 AND 100),
    email         VARCHAR(150) NOT NULL UNIQUE
                  CHECK (length(email) BETWEEN 3 AND 150 AND email = lower(email)),
    password_hash VARCHAR(255) NOT NULL
                  CHECK (length(password_hash) BETWEEN 1 AND 255),
    role          VARCHAR(10)  NOT NULL DEFAULT 'customer'
                  CHECK (role IN ('customer', 'admin'))
);

CREATE TABLE IF NOT EXISTS cities (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    name    VARCHAR(100) NOT NULL
            CHECK (length(trim(name)) BETWEEN 1 AND 100),
    country VARCHAR(60) NOT NULL
            CHECK (length(trim(country)) BETWEEN 1 AND 60),
    UNIQUE (name, country)
);

CREATE TABLE IF NOT EXISTS destinations (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    city_id     INTEGER NOT NULL
                REFERENCES cities (id) ON DELETE RESTRICT,
    name        VARCHAR(100) NOT NULL
                CHECK (length(trim(name)) BETWEEN 1 AND 100),
    description VARCHAR(255)
                CHECK (description IS NULL OR length(description) <= 255),
    price       REAL NOT NULL
                CHECK (typeof(price) IN ('real', 'integer') AND price >= 0),
    UNIQUE (city_id, name)
);

CREATE TABLE IF NOT EXISTS packages (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    name            VARCHAR(100) NOT NULL UNIQUE
                    CHECK (length(trim(name)) BETWEEN 1 AND 100),
    description     VARCHAR(255)
                    CHECK (description IS NULL OR length(description) <= 255),
    start_date      VARCHAR(10) NOT NULL
                    CHECK (date(start_date) IS NOT NULL AND date(start_date) = start_date),
    end_date        VARCHAR(10) NOT NULL
                    CHECK (date(end_date) IS NOT NULL AND date(end_date) = end_date),
    total_cost      REAL NOT NULL
                    CHECK (typeof(total_cost) IN ('real', 'integer') AND total_cost >= 0),
    available_slots INTEGER NOT NULL
                    CHECK (typeof(available_slots) = 'integer' AND available_slots >= 0),
    CHECK (end_date >= start_date)
);

CREATE TABLE IF NOT EXISTS package_destinations (
    package_id     INTEGER NOT NULL
                   REFERENCES packages (id) ON DELETE CASCADE,
    destination_id INTEGER NOT NULL
                   REFERENCES destinations (id) ON DELETE RESTRICT,
    PRIMARY KEY (package_id, destination_id)
);

CREATE TABLE IF NOT EXISTS reservations (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id          INTEGER NOT NULL
                     REFERENCES users (id) ON DELETE RESTRICT,
    package_id       INTEGER NOT NULL
                     REFERENCES packages (id) ON DELETE RESTRICT,
    reservation_date VARCHAR(10) NOT NULL
                     CHECK (date(reservation_date) IS NOT NULL
                            AND date(reservation_date) = reservation_date)
);

-- Indexes for foreign keys used in joins and in RESTRICT checks.
CREATE INDEX IF NOT EXISTS idx_destinations_city
    ON destinations (city_id);
CREATE INDEX IF NOT EXISTS idx_package_destinations_destination
    ON package_destinations (destination_id);
CREATE INDEX IF NOT EXISTS idx_reservations_user
    ON reservations (user_id);
CREATE INDEX IF NOT EXISTS idx_reservations_package
    ON reservations (package_id);
```

## 7. Pendientes para el Hito 2

| N° | Pendiente |
|----|-----------|
| H1 | Adaptar el esquema a MySQL y probar la conexión (primer flujo del Hito 2) |
| H2 | Implementar las reglas de la sección 4 marcadas como lógica de negocio, con sus pruebas |
| H3 | Implementar el hash de contraseñas con una librería oficial y el procedimiento de RF-16 |
| H4 | Confirmar con el docente los supuestos S1 a S9 (`01_analisis_y_requerimientos.md`) |
