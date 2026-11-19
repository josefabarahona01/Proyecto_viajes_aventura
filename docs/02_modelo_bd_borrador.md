# Viajes Aventura — Modelo lógico de la base de datos

**Asignatura:** TI3021 · **Unidad 4 / ES4** · **Hito:** Sprint 1
**Documento:** `docs/02_modelo_bd_borrador.md` · **Versión:** 2.0 (alineada con el diagrama del equipo)
**Requerimientos de referencia:** `docs/01_analisis_y_requerimientos.md` (v2.0)
**Modelo físico (SQLite):** `docs/05_modelo_fisico_v1.md`

> Los nombres de tablas y campos están en inglés (convención del proyecto). Este documento describe el diseño; el script SQL está en el modelo físico.

---

## Parte 3. Diseño de la base de datos

### 3.1 Diferencias con el diagrama del equipo

El modelo parte del diagrama del equipo (`users`, `reservations`, `packages`, `cities`, `destinations`) y cambia **un solo punto**:

| N° | Diagrama del equipo | Este modelo | Motivo |
|----|---------------------|-------------|--------|
| D1 | `packages.destination_id` (FK): cada paquete tiene un único destino | Se **elimina** ese campo y se agrega la tabla **`package_destinations`** | La guía exige "crear paquetes combinando múltiples destinos" (RF-08). Con una FK en `packages` un paquete solo puede tener un destino |

Todo lo demás se mantiene: nombres de campos, tipos, tamaños y las relaciones usuario–reserva, paquete–reserva y ciudad–destino.

### 3.2 Tabla `users`

**Propósito:** personas que usan el sistema (administradores y clientes) y sus credenciales.

| Campo | Tipo de dato | Clave | Restricciones | Descripción |
|-------|--------------|-------|---------------|-------------|
| `id` | INTEGER | **PK** | Autoincremental | Identificador del usuario |
| `name` | VARCHAR(100) | | NOT NULL, no vacío | Nombre completo |
| `email` | VARCHAR(150) | | NOT NULL, **UNIQUE**, en minúsculas | Correo; sirve como nombre de usuario |
| `password_hash` | VARCHAR(255) | | NOT NULL | Hash con sal de la contraseña |
| `role` | VARCHAR(10) | | NOT NULL, DEFAULT `'customer'`, CHECK (`role` IN (`'customer'`,`'admin'`)) | Rol del usuario |

**FK:** ninguna. **Respalda:** RF-12, RF-13, RF-15, RF-16, RNF-03, RNF-04, RNF-06.

### 3.3 Tabla `cities`

**Propósito:** ciudades donde están los destinos. Evita repetir el nombre de la ciudad y del país en cada destino.

| Campo | Tipo de dato | Clave | Restricciones | Descripción |
|-------|--------------|-------|---------------|-------------|
| `id` | INTEGER | **PK** | Autoincremental | Identificador de la ciudad |
| `name` | VARCHAR(100) | | NOT NULL, no vacío | Nombre de la ciudad |
| `country` | VARCHAR(60) | | NOT NULL, no vacío | País |

**Restricción adicional:** `UNIQUE (name, country)`. **FK:** ninguna. **Respalda:** RF-01, RF-02.

### 3.4 Tabla `destinations`

**Propósito:** catálogo de lugares turísticos que ofrece la agencia.

| Campo | Tipo de dato | Clave | Restricciones | Descripción |
|-------|--------------|-------|---------------|-------------|
| `id` | INTEGER | **PK** | Autoincremental | Identificador del destino |
| `city_id` | INTEGER | **FK** → `cities.id` | NOT NULL, `ON DELETE RESTRICT` | Ciudad donde está el destino |
| `name` | VARCHAR(100) | | NOT NULL, no vacío | Nombre del destino |
| `description` | VARCHAR(255) | | NULL permitido, máximo 255 | Descripción opcional |
| `price` | REAL | | NOT NULL, CHECK (`price` >= 0) | Precio del destino, en CLP |

**Restricción adicional:** `UNIQUE (city_id, name)`. **Respalda:** RF-03 a RF-06, RF-10.

### 3.5 Tabla `packages`

**Propósito:** paquetes turísticos que se venden, con fechas, costo y cupos.

| Campo | Tipo de dato | Clave | Restricciones | Descripción |
|-------|--------------|-------|---------------|-------------|
| `id` | INTEGER | **PK** | Autoincremental | Identificador del paquete |
| `name` | VARCHAR(100) | | NOT NULL, **UNIQUE**, no vacío | Nombre comercial |
| `description` | VARCHAR(255) | | NULL permitido, máximo 255 | Descripción opcional |
| `start_date` | VARCHAR(10) | | NOT NULL, fecha válida `AAAA-MM-DD` | Fecha de inicio |
| `end_date` | VARCHAR(10) | | NOT NULL, fecha válida, CHECK (`end_date` >= `start_date`) | Fecha de término |
| `total_cost` | REAL | | NOT NULL, CHECK (`total_cost` >= 0) | Costo total por persona, calculado (RF-10) |
| `available_slots` | INTEGER | | NOT NULL, CHECK (`available_slots` >= 0) | Cupos que aún se pueden reservar |

**FK:** ninguna. **Reglas que la base de datos no puede asegurar sola:** que la fecha de inicio no sea anterior a hoy, que el paquete tenga al menos un destino y que `total_cost` coincida con la suma de los precios. Esas reglas se validan en la capa de lógica de negocio. **Respalda:** RF-07, RF-09 a RF-11, RNF-13.

### 3.6 Tabla `package_destinations` (tabla intermedia)

**Propósito:** resolver la relación muchos a muchos entre paquetes y destinos.

| Campo | Tipo de dato | Clave | Restricciones | Descripción |
|-------|--------------|-------|---------------|-------------|
| `package_id` | INTEGER | **PK (compuesta), FK** → `packages.id` | NOT NULL, `ON DELETE CASCADE` | Paquete |
| `destination_id` | INTEGER | **PK (compuesta), FK** → `destinations.id` | NOT NULL, `ON DELETE RESTRICT` | Destino |

**Clave primaria:** (`package_id`, `destination_id`); impide repetir un destino dentro del mismo paquete. **Respalda:** RF-05, RF-07, RF-08, RF-10, RNF-08.

### 3.7 Tabla `reservations`

**Propósito:** registrar qué cliente reservó qué paquete y cuándo.

| Campo | Tipo de dato | Clave | Restricciones | Descripción |
|-------|--------------|-------|---------------|-------------|
| `id` | INTEGER | **PK** | Autoincremental | Número de reserva |
| `user_id` | INTEGER | **FK** → `users.id` | NOT NULL, `ON DELETE RESTRICT` | Cliente que reservó |
| `package_id` | INTEGER | **FK** → `packages.id` | NOT NULL, `ON DELETE RESTRICT` | Paquete reservado |
| `reservation_date` | VARCHAR(10) | | NOT NULL, fecha válida `AAAA-MM-DD` | Fecha en que se hizo la reserva |

**Respuesta a la pregunta de la clase:** *"Si un cliente quiere recuperar una reserva, ¿qué información necesita guardar la agencia?"* El **número de reserva** (`id`), quién reservó (`user_id`), qué reservó (`package_id`) y la fecha (`reservation_date`). El costo y los destinos se obtienen del paquete. **Respalda:** RF-11, RF-14, RF-15, RNF-08.

### 3.8 Diagrama entidad-relación (Mermaid)

Para visualizarlo: pegue el bloque en [mermaid.live](https://mermaid.live), o use la vista previa de Markdown de VS Code o GitHub.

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

### 3.9 Relaciones y cardinalidades

| N° | Relación | Cardinalidad | Lectura | Clave foránea | Al eliminar |
|----|----------|--------------|---------|---------------|-------------|
| R1 | `users` → `reservations` | 1 a N | Un usuario hace 0 o muchas reservas; cada reserva es de exactamente 1 usuario | `reservations.user_id` → `users.id` | RESTRICT |
| R2 | `packages` → `reservations` | 1 a N | Un paquete recibe 0 o muchas reservas; cada reserva es de exactamente 1 paquete | `reservations.package_id` → `packages.id` | RESTRICT |
| R3 | `cities` → `destinations` | 1 a N | Una ciudad tiene 0 o muchos destinos; cada destino está en exactamente 1 ciudad | `destinations.city_id` → `cities.id` | RESTRICT |
| R4 | `packages` → `package_destinations` | 1 a N | Un paquete tiene 1 o más filas en la tabla intermedia (al menos un destino) | `package_destinations.package_id` → `packages.id` | CASCADE |
| R5 | `destinations` → `package_destinations` | 1 a N | Un destino puede estar en 0 o muchos paquetes | `package_destinations.destination_id` → `destinations.id` | RESTRICT |
| R6 | `packages` ↔ `destinations` | **N a M** (resuelta con R4 y R5) | Un paquete combina muchos destinos y un destino aparece en muchos paquetes | Mediante `package_destinations` | — |
| R7 | `users` ↔ `packages` | N a M (resuelta con R1 y R2) | Un cliente reserva muchos paquetes y un paquete es reservado por muchos clientes | Mediante `reservations` | — |

> **Sobre "al menos un destino" (R4):** Mermaid lo dibuja como `||--|{`, pero una base de datos relacional no puede exigir por sí sola que un paquete tenga filas en otra tabla. Esa regla (RF-07, RF-08) se controla en la lógica de negocio.

---

## Parte 4. Justificación del modelo

### 4.1 ¿Por qué se necesita cada tabla?

| Tabla | Por qué existe | Si no existiera... |
|-------|----------------|--------------------|
| `users` | Los clientes se registran e inician sesión (RF-12, RF-13) y hay que distinguir al administrador. Guarda credenciales protegidas | No habría autenticación ni historial por cliente |
| `cities` | Cada destino está en una ciudad (diagrama del equipo). Centraliza ciudad y país (RF-01, RF-02) | El nombre de la ciudad y el país se repetirían en cada destino, con riesgo de escribirlos distinto ("Chile" y "chile") |
| `destinations` | La agencia registra, modifica, elimina y lista destinos (RF-03 a RF-06) | No habría un catálogo de lugares ni de precios |
| `packages` | Es el producto que se vende: fechas, costo y cupos (RF-07, RF-09 a RF-11) | No existiría algo que reservar |
| `package_destinations` | Un paquete combina varios destinos y un destino sirve para varios paquetes (RF-08) | Habría que meter varios destinos en un campo ("1,2,3"), lo que impide validar, buscar o sumar precios |
| `reservations` | Guarda las compras y alimenta el historial (RF-14, RF-15) | Se perdería el registro de ventas |

### 4.2 ¿Por qué esas relaciones y qué requerimientos las justifican?

| Relación | Regla del caso que representa | Requerimientos | Prueba que la comprueba |
|----------|-------------------------------|----------------|-------------------------|
| R1 `users` 1–N `reservations` | "Los clientes deben (...) reservar paquetes y consultar su historial" | RF-14, RF-15 | Ana (2 reservas) ve solo las suyas y no la de Luis |
| R2 `packages` 1–N `reservations` | Una reserva es de un paquete y descuenta un cupo | RF-11, RF-14 | Con 5 cupos, al reservar quedan 4 |
| R3 `cities` 1–N `destinations` | Cada destino está en una ciudad | RF-01, RF-03 | Registrar un destino con una ciudad inexistente se rechaza |
| R4 y R5 `packages` N–M `destinations` | "Crear paquetes combinando múltiples destinos" | RF-07, RF-08, RF-10 | Un paquete con 3 destinos devuelve 3; su costo es la suma de sus precios |
| R5 con RESTRICT | "Eliminar destinos" no debe dejar paquetes dañados | RF-05, RNF-08 | Borrar un destino que está en un paquete falla |
| R1, R2 y R3 con RESTRICT | El historial de ventas y el catálogo no se pueden perder | RF-15, RNF-08 | No se puede borrar un usuario ni un paquete con reservas, ni una ciudad con destinos |

**Por qué una tabla intermedia y no una lista dentro de `packages`:** cada celda de una base de datos relacional debe contener un solo valor. Si se guardara "1,2,3" en un campo, la base no podría comprobar que esos destinos existen, no se podría sumar su precio con una consulta y borrar un destino dejaría datos huérfanos.

### 4.3 ¿Cómo se evita la duplicación de información?

| Técnica | Dónde se aplica | Efecto |
|---------|-----------------|--------|
| Cada dato se guarda en un solo lugar | Ciudad y país solo en `cities`; el nombre y precio de un destino solo en `destinations` | Un cambio se hace en un solo lugar |
| Tabla intermedia | `package_destinations` | No se copian datos de los destinos dentro de los paquetes |
| `UNIQUE` | `users.email`, `cities (name, country)`, `destinations (city_id, name)`, `packages.name` | Impide registros repetidos |
| Clave primaria compuesta | `package_destinations` | Un destino no se repite dentro de un paquete |
| Referencias por id | `reservations.user_id` y `package_id` | No se copian el nombre ni el correo del cliente en cada reserva |

**Excepciones intencionales (datos derivados que se guardan):**

| Campo | Por qué se guarda | Riesgo y cómo se controla |
|-------|-------------------|---------------------------|
| `packages.total_cost` | Es un valor calculado (suma de precios) que el diagrama guarda para fijar el costo del paquete aunque cambie el precio de un destino (RF-10) | Puede quedar distinto de la suma real. La lógica de negocio lo recalcula cada vez que cambian los destinos del paquete |
| `packages.available_slots` | Es un contador que baja con cada reserva (RF-14) | Puede quedar inconsistente si falla a mitad de camino. Se actualiza en la misma transacción que la reserva y la base impide valores negativos (RNF-13) |

### 4.4 ¿Cómo se garantiza la integridad de los datos?

| Mecanismo | Qué asegura | Dónde |
|-----------|-------------|-------|
| **Clave primaria (PK)** | Cada fila se identifica de forma única | Todas las tablas |
| **Clave foránea (FK)** | Una reserva siempre apunta a un usuario y paquete reales; un destino, a una ciudad real; un vínculo, a un paquete y destino reales | `destinations`, `reservations`, `package_destinations` |
| **`ON DELETE RESTRICT` / `CASCADE`** | Se bloquea el borrado si hay datos dependientes; al borrar un paquete se borran sus vínculos | R1 a R5 |
| **`NOT NULL`** | Los datos obligatorios no pueden faltar | Campos esenciales |
| **`UNIQUE`** | Sin correos, nombres ni ciudades repetidas | Tablas respectivas |
| **`CHECK`** | Valores válidos: precios y costos ≥ 0, cupos ≥ 0, término ≥ inicio, fechas reales, roles permitidos, largos máximos | Ver modelo físico |
| **`DEFAULT`** | `role = 'customer'` por defecto | `users` |
| **Hash de contraseña** | La base no contiene claves reales | `users.password_hash` |
| **Validación en la lógica de negocio** | Reglas que SQL no puede expresar: fecha de inicio futura, al menos un destino, costo coherente, cupos suficientes | Capa de negocio (Hito 2) |
| **Consultas parametrizadas** | Evita que el texto del usuario altere la consulta | Capa de persistencia (RNF-02) |
| **Claves foráneas activadas** | En SQLite las FK **no** se aplican por defecto; se activan en cada conexión y se verifica | `connection.py` (RNF-08) |

### 4.5 Matriz de trazabilidad requerimiento → tablas

| Requerimiento | `users` | `cities` | `destinations` | `packages` | `package_destinations` | `reservations` |
|---------------|:---:|:---:|:---:|:---:|:---:|:---:|
| RF-01, RF-02 Ciudades | | ● | | | | |
| RF-03, RF-04, RF-06 Destinos | | ○ | ● | | | |
| RF-05 Eliminar destino | | | ● | | ○ | |
| RF-07 Crear paquete | | | | ● | ○ | |
| RF-08 Asociar destinos | | | ○ | ○ | ● | |
| RF-09 Fechas | | | | ● | | |
| RF-10 Costo | | | ○ | ● | ○ | |
| RF-11 Disponibilidad | | | ○ | ● | ○ | |
| RF-12, RF-13, RF-16 Usuarios y sesión | ● | | | | | |
| RF-14 Reservar | ○ | | | ● | | ● |
| RF-15 Historial | ○ | | ○ | ○ | ○ | ● |
| RNF-08 Integridad | | ○ | ○ | ○ | ● | ● |

● = tabla principal · ○ = tabla que participa o se consulta
