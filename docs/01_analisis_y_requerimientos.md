# Viajes Aventura — Análisis del problema y requerimientos

**Asignatura:** TI3021 Programación Orientada a Objeto Seguro · **Unidad 4 / ES4**
**Hito:** Sprint 1 (Clase 1 y Clase 2) · **Documento:** `docs/01_analisis_y_requerimientos.md`
**Versión:** 2.0 (alineada con el diagrama del equipo y la guía de la ES4) · **Equipo:** [Estudiante A] y [Estudiante B]

> Convención del proyecto: el código Python y SQL va en inglés; los mensajes al usuario van en español. Este documento está en español porque es documentación del equipo, pero los nombres de tablas y campos están en inglés, tal como se usarán en la base de datos.

---

## Parte 1. Análisis del problema

### 1.1 ¿Qué necesita Viajes Aventura?

Viajes Aventura es una empresa nueva que planifica y vende servicios turísticos. Hoy no tiene ningún sistema informático. Necesita un software que le permita:

1. **Administrar destinos turísticos:** saber qué lugares ofrece, en qué ciudad están y cuánto cuestan.
2. **Armar paquetes turísticos:** combinar varios destinos en un viaje con fechas, costo y cupos.
3. **Gestionar reservas:** que los clientes se registren, inicien sesión, reserven un paquete y vean su historial.
4. **Proteger la información:** que las contraseñas y los datos de los clientes no queden expuestos.

En resumen: la empresa necesita **pasar de un trabajo manual a un sistema con datos centralizados, ordenados y seguros**.

### 1.2 Problemas actuales

| N° | Problema actual (según la guía) | Consecuencia para el negocio | Cómo lo resuelve el sistema |
|----|---------------------------------|------------------------------|-----------------------------|
| P1 | Falta de control de los destinos disponibles | No se sabe con certeza qué se ofrece ni a qué costo; hay información repetida o desactualizada | Catálogo único de ciudades y destinos (RF-01 a RF-06) |
| P2 | Dificultades en la gestión de paquetes turísticos | Los paquetes se arman a mano y el costo total se calcula con errores | Paquetes con varios destinos, fechas y costo calculado (RF-07 a RF-10) |
| P3 | Problemas en el registro y seguimiento de reservas | Se pueden vender más cupos de los que existen; el cliente no puede recuperar su reserva | Reservas con número, control de cupos e historial (RF-11, RF-14, RF-15, RNF-13) |
| P4 | Riesgos en la gestión de datos sensibles de clientes | Una filtración expondría contraseñas y datos personales | Hash de contraseñas, validación, control de acceso y secretos fuera del código (RNF-01 a RNF-06) |
| P5 | Procesos manuales que afectan la eficiencia | Se pierde tiempo y se cometen errores | Automatización de las operaciones principales y persistencia en base de datos (RNF-07) |

### 1.3 Usuarios del sistema

| Actor | Descripción | Qué hace en el sistema | Requerimientos principales |
|-------|-------------|------------------------|----------------------------|
| **Administrador** (personal de la agencia, `role = 'admin'`) | Persona autorizada para mantener el catálogo | Gestiona ciudades, destinos y paquetes; consulta disponibilidad | RF-01 a RF-11, RF-13, RF-16, RNF-06 |
| **Cliente** (`role = 'customer'`) | Persona que compra viajes | Se registra, inicia sesión, consulta paquetes y disponibilidad, reserva y revisa su historial | RF-11 a RF-15 |
| **Visitante** (sin sesión) | Persona que aún no ha iniciado sesión | Solo puede registrarse o iniciar sesión | RF-12, RF-13 |

Otros interesados que no usan el sistema: el docente evaluador (revisa documentación, código y defensa) y los dueños de la empresa (definen qué se vende).

### 1.4 Funcionalidades necesarias

| Módulo | Funcionalidad | Actor | Req. |
|--------|---------------|-------|------|
| Destinos | Registrar y listar ciudades; registrar, modificar, eliminar y listar destinos | Administrador | RF-01 a RF-06 |
| Paquetes | Crear paquete, asociar varios destinos, definir fechas, calcular costo | Administrador | RF-07 a RF-10 |
| Paquetes | Consultar disponibilidad | Administrador y Cliente | RF-11 |
| Clientes y acceso | Registrarse, iniciar sesión | Visitante | RF-12, RF-13 |
| Clientes y acceso | Crear el administrador inicial | Equipo técnico | RF-16 |
| Reservas | Reservar un paquete y ver el historial | Cliente | RF-14, RF-15 |
| Calidad y seguridad | Validación, hash de contraseñas, protección de datos, control de acceso, persistencia, integridad, cupos consistentes | Transversal | RNF-01 a RNF-13 |

### 1.5 Supuestos y decisiones del equipo

La guía y el diagrama no dicen estos puntos de forma explícita. Los asumimos para poder redactar requerimientos comprobables; quedan sujetos a confirmación con el docente.

| N° | Supuesto | Motivo |
|----|----------|--------|
| S1 | El costo de un paquete es **por persona**: suma de los precios de sus destinos | La guía pide "calcular costos en base a destinos seleccionados" |
| S2 | Los precios están en pesos chilenos (CLP). El diagrama usa tipo `REAL` | Se respeta el diagrama; la mejora de usar enteros queda anotada en `04_revision_docente.md` |
| S3 | Hay dos roles: `admin` y `customer`. Solo `admin` gestiona ciudades, destinos y paquetes | La guía no define quién administra |
| S4 | Cada reserva ocupa **1 cupo**; la tabla de reservas no tiene campo de viajeros | Se respeta el diagrama |
| S5 | Un destino usado por algún paquete **no se puede eliminar** | Protege la integridad de los paquetes |
| S6 | La reserva guarda solo la **fecha** (AAAA-MM-DD), no la hora | Se respeta el diagrama (`reservation_date` de 10 caracteres) |
| S7 | Cada destino pertenece a una ciudad (tabla `cities` del diagrama) | Se respeta el diagrama |
| S8 | Las reservas no se cancelan (no hay campo de estado) | Fuera del alcance del diagrama y de la guía |
| S9 | Un paquete combina **uno o más** destinos mediante la tabla `package_destinations` | La guía pide "múltiples destinos"; el diagrama original solo permitía uno |

---

## Parte 2. Requerimientos

### 2.1 Cómo leer la tabla

- **Tipo:** funcional = qué hace el sistema; no funcional = qué tan bien o con qué restricciones lo hace.
- **Prioridad:** Alta = sin esto el sistema no sirve; Media = necesario, pero puede entrar después; Baja = deseable.
- **Criterio de aceptación:** una prueba concreta con datos de ejemplo y un resultado observable.
- Los usuarios y datos de ejemplo son ficticios.

### 2.2 Requerimientos funcionales

| ID | Nombre | Tipo | Descripción | Prioridad | Criterio de aceptación verificable |
|----|--------|------|-------------|-----------|------------------------------------|
| RF-01 | Registrar ciudad | Funcional | El administrador registra una ciudad con nombre y país (`cities`). | Alta | **Dado** un administrador con sesión iniciada, **cuando** registra "Puerto Natales", "Chile", **entonces** la ciudad aparece en el listado con un id asignado. Con nombre vacío, se rechaza con "El nombre es obligatorio" y no se guarda nada. Si la ciudad ya existe con el mismo país, se rechaza. |
| RF-02 | Listar ciudades | Funcional | El sistema muestra todas las ciudades con id, nombre y país, para elegirlas al registrar un destino. | Media | Con 3 ciudades registradas, el listado muestra exactamente 3 filas. Con 0 ciudades, muestra "No hay ciudades registradas". |
| RF-03 | Registrar destino | Funcional | El administrador registra un destino con ciudad existente, nombre, descripción (opcional, máximo 255 caracteres) y precio mayor o igual a 0. | Alta | Con la ciudad 1, nombre "Torres del Paine" y precio 150000, el destino aparece en el listado con su ciudad. Si la ciudad no existe, se rechaza con "La ciudad no existe". Con nombre vacío o precio −5, se rechaza y no se guarda. Si el nombre ya existe en esa ciudad, se rechaza. |
| RF-04 | Modificar destino | Funcional | El administrador modifica la ciudad, el nombre, la descripción o el precio de un destino existente. | Alta | Al cambiar el precio del destino 1 de 150000 a 160000, el listado muestra 160000. Con el id 999 (no existe), muestra "El destino no existe" y no cambia ningún dato. |
| RF-05 | Eliminar destino | Funcional | El administrador elimina un destino solo si ningún paquete lo usa. | Media | Un destino sin paquetes se elimina y deja de aparecer en el listado. Un destino asociado a un paquete NO se elimina: se muestra "El destino pertenece a un paquete" y sigue en el listado. |
| RF-06 | Listar destinos | Funcional | El sistema muestra todos los destinos con id, nombre, ciudad, país y precio. | Alta | Con 3 destinos registrados, el listado muestra exactamente 3 filas con esos campos. Con 0 destinos, muestra "No hay destinos registrados". |
| RF-07 | Crear paquete turístico | Funcional | El administrador crea un paquete con nombre, descripción (opcional, máximo 255 caracteres), fechas de inicio y término, cupos disponibles iniciales y al menos un destino (RF-08). El costo total lo calcula el sistema (RF-10). | Alta | Con nombre "Sur Austral", cupos 20, fechas válidas y 2 destinos, el paquete se guarda con id y aparece en el listado. Con cupos −1, se rechaza con "Los cupos no pueden ser negativos". Con nombre vacío o repetido, se rechaza. Sin destinos, se rechaza con "Debe seleccionar al menos un destino". |
| RF-08 | Asociar múltiples destinos al paquete | Funcional | Un paquete incluye uno o más destinos distintos mediante `package_destinations`. Un mismo destino puede estar en varios paquetes, pero no repetido dentro del mismo. El administrador puede agregar o quitar destinos de un paquete existente, pero no dejarlo sin ninguno. | Alta | Al asociar 3 destinos al paquete "Sur Austral", la consulta del paquete muestra los 3. Asociar el mismo destino dos veces se rechaza. Asociar el destino 999 (no existe) se rechaza con "El destino no existe". Quitar el último destino se rechaza con "El paquete debe tener al menos un destino". |
| RF-09 | Definir fechas del paquete | Funcional | El paquete tiene fecha de inicio y de término en formato AAAA-MM-DD. La fecha de inicio no puede ser anterior a hoy y la de término no puede ser anterior a la de inicio. | Alta | Inicio 2026-12-10 y término 2026-12-17: se acepta. Inicio 2026-12-10 y término 2026-12-05: se rechaza con "La fecha de término no puede ser anterior al inicio". Inicio en una fecha pasada: se rechaza. Una fecha como "32/13/2026": se rechaza por formato. |
| RF-10 | Calcular el costo del paquete | Funcional | El sistema calcula el costo total del paquete como la **suma de los precios de sus destinos** (por persona) y lo guarda en `total_cost`. Se recalcula cuando cambian los destinos del paquete; un cambio posterior en el precio de un destino no altera los paquetes ya creados. | Alta | Con destinos de precio 100000 y 150000, el paquete queda con costo total **250000** sin que el usuario lo escriba. Si luego se agrega un destino de 50000, el costo pasa a **300000**. Si el precio del primer destino cambia a 120000, el paquete sigue en 300000 hasta que se modifiquen sus destinos. |
| RF-11 | Consultar disponibilidad de paquetes | Funcional | El sistema lista los paquetes con fecha de inicio igual o posterior a hoy, con nombre, destinos, fechas, costo total y cupos disponibles. Los paquetes con 0 cupos se muestran como "Agotado". | Alta | Con un paquete de 3 cupos disponibles, se muestra "3". Con un paquete de 0 cupos, se muestra "Agotado". Un paquete con fecha de inicio pasada no aparece. |
| RF-12 | Registrar cliente | Funcional | Una persona crea una cuenta con nombre, correo y contraseña. Se le asigna el rol `customer`. El correo se guarda en minúsculas. | Alta | Con nombre "Ana Pérez", correo "ana@correo.cl" y una contraseña válida, existe un usuario con rol `customer`. Si el correo ya existe (aunque se escriba "ANA@correo.cl"), se muestra "El correo ya está registrado" y no se crea otro usuario. |
| RF-13 | Iniciar sesión | Funcional | El usuario ingresa correo y contraseña. Si son correctos, accede según su rol. | Alta | Con credenciales correctas, se permite el acceso y se muestra el menú de su rol. Con contraseña incorrecta o correo inexistente, se muestra el mismo mensaje "Credenciales inválidas" y no hay acceso. Con campos vacíos, se rechaza antes de consultar la base. |
| RF-14 | Realizar reserva | Funcional | El cliente con sesión iniciada reserva un paquete con cupos y fecha de inicio vigente. El sistema registra la reserva con la fecha de hoy, descuenta 1 cupo del paquete y muestra el número de reserva. | Alta | Con un paquete de 5 cupos, al reservar se guarda una reserva con la fecha de hoy, se muestra su número y los cupos pasan a 4. Con 0 cupos, se rechaza con "No hay cupos disponibles" y no se crea la reserva. Con fecha de inicio pasada o un paquete inexistente, se rechaza. Sin sesión iniciada, no se puede reservar. |
| RF-15 | Consultar historial de reservas | Funcional | El cliente ve solo sus propias reservas, con número, paquete, destinos, fechas, costo total y fecha de reserva, de la más reciente a la más antigua. | Alta | Si Ana tiene 2 reservas y Luis tiene 1, cuando Ana consulta su historial ve exactamente sus 2 reservas, ordenadas por fecha, y ninguna de Luis. Con el número de una reserva de Ana, se recupera su detalle completo. Sin reservas, muestra "Aún no tienes reservas". |
| RF-16 | Crear administrador inicial | Funcional | Existe un procedimiento documentado y repetible que crea el primer usuario `admin`, con la contraseña guardada como hash (RF-12 solo crea clientes). | Media | En una base sin administradores, al ejecutar el procedimiento existe exactamente un usuario con rol `admin` y su `password_hash` no es la contraseña. Al ejecutarlo de nuevo, no crea otro y muestra "El administrador ya existe". Se implementa en el Hito 2, junto con el hash de contraseñas. |

### 2.3 Requerimientos no funcionales

| ID | Nombre | Tipo | Descripción | Prioridad | Criterio de aceptación verificable |
|----|--------|------|-------------|-----------|------------------------------------|
| RNF-01 | Validación de datos de entrada | No funcional | Todo dato se valida antes de guardarse: obligatoriedad, tipo, largo, formato y rango. Largos máximos: nombres 100, correo 150 y descripciones 255 caracteres. | Alta | Se rechazan con un mensaje claro: correo "abc" sin formato, correo de 151 caracteres, nombre de 300 caracteres, descripción de 300 caracteres, precio −5, texto en un campo numérico, fecha "2026-13-32". En cada caso, la tabla queda sin filas nuevas. **Prueba automática de la última barrera (base de datos):** `tests/test_sqlite_connection.py` (pruebas de nombre, correo, descripción, precio y fechas). |
| RNF-02 | Consultas SQL parametrizadas | No funcional | Ninguna consulta se arma concatenando texto del usuario, para evitar inyección SQL. | Alta | Al ingresar como nombre de destino `x'); DROP TABLE destinations;--`, el texto se guarda tal cual o se rechaza por validación, y la tabla `destinations` sigue existiendo. **Prueba automática:** `test_sql_injection_text_is_stored_as_plain_text` y `test_queries_are_not_built_with_string_formatting`. |
| RNF-03 | Contraseñas almacenadas con hash | No funcional | Las contraseñas se guardan en `password_hash` (hasta 255 caracteres) con un algoritmo seguro y sal, usando una librería oficial (por ejemplo, bcrypt o argon2 desde PyPI). Nunca en texto plano. | Alta | Tras registrar a Ana con la clave "Viaje2026x", su `password_hash` es distinto de la clave, tiene el prefijo del algoritmo y la clave original no aparece en ningún campo de la base. Dos usuarios con la misma clave tienen hashes distintos. Se implementa en el Hito 2. |
| RNF-04 | Política de contraseñas | No funcional | La contraseña tiene mínimo 8 caracteres, con al menos una letra y un número. | Media | "abc123" (6 caracteres) se rechaza; "abcdefgh" (sin número) se rechaza; "Viaje2026x" se acepta. |
| RNF-05 | Protección de datos sensibles y credenciales | No funcional | Las credenciales de configuración van en `.env`, que no se versiona. Contraseñas y hashes no se muestran en pantalla ni en registros (logs). | Alta | `git ls-files` no lista `.env`, pero sí `.env.example`. Una búsqueda en el código no encuentra claves escritas a mano. Tras un inicio de sesión fallido, ni la pantalla ni el log contienen la contraseña ingresada ni un hash. **Prueba automática de la parte estática:** `test_env_file_is_ignored_but_example_is_versioned` y `test_no_hardcoded_passwords_in_source`. |
| RNF-06 | Control de acceso por rol | No funcional | Gestionar ciudades, destinos y paquetes (RF-01 a RF-10) solo está permitido al rol `admin`. Reservar y ver el historial requieren sesión iniciada. | Alta | Un `customer` que intenta registrar un destino recibe "No tiene permisos para esta acción" y no se crea el destino. Un visitante sin sesión que intenta reservar es enviado al inicio de sesión. |
| RNF-07 | Persistencia de datos | No funcional | Los datos se guardan en una base de datos relacional y no se pierden al cerrar el programa. Primero SQLite y luego MySQL. | Alta | Se registra un destino, se cierra la aplicación, se vuelve a abrir y el destino sigue en el listado. **Prueba automática:** `test_data_persists_after_closing_and_reopening`. |
| RNF-08 | Integridad referencial | No funcional | La base de datos impide relaciones inválidas con claves foráneas activas: `destinations.city_id`, `package_destinations.package_id`, `package_destinations.destination_id`, `reservations.user_id` y `reservations.package_id`. | Alta | Insertar un destino con `city_id` inexistente falla. Insertar una reserva con un `package_id` inexistente falla. Borrar un destino usado por un paquete falla. **Prueba automática:** pruebas de la sección "Relationships" en `tests/test_sqlite_connection.py`. |
| RNF-09 | Mensajes claros y en español | No funcional | Los mensajes al usuario están en español, indican qué corregir y no muestran errores técnicos ni trazas. | Media | En cada caso de rechazo de RF-01 a RF-16, el mensaje está en español y no contiene "Traceback", nombres de tabla ni consultas SQL. |
| RNF-10 | Arquitectura por capas | No funcional | El código separa presentación, lógica de negocio y persistencia. La conexión a la base vive solo en la capa de persistencia. | Media | Una búsqueda automática confirma que los módulos de presentación no importan `sqlite3` ni la capa de persistencia, y que la lógica de negocio no usa `print` ni `input`. **Prueba automática:** `tests/test_project_structure.py`. |
| RNF-11 | Convención de idioma del código | No funcional | Nombres de clases, funciones, tablas y campos en inglés; mensajes al usuario en español. | Baja | Revisión del repositorio: 0 identificadores en español en código y SQL; todos los mensajes visibles están en español. |
| RNF-12 | Pruebas repetibles | No funcional | Las funciones principales tienen pruebas que se ejecutan con un único comando documentado en el README. | Media | Al ejecutar el comando del README en un equipo limpio, todas las pruebas pasan, y el resultado es el mismo en dos ejecuciones seguidas. |
| RNF-13 | Consistencia de cupos | No funcional | Los cupos disponibles de un paquete nunca quedan negativos, ni siquiera con reservas simultáneas. | Media | Con un paquete de 1 cupo y dos clientes que reservan a la vez, solo una reserva se guarda, la otra recibe "No hay cupos disponibles" y los cupos quedan en 0. Un intento de dejar los cupos en −1 falla (`test_negative_available_slots_are_rejected`). La parte de reservas simultáneas se prueba en el Hito 2. |

### 2.4 Resumen

| Indicador | Valor |
|-----------|-------|
| Requerimientos funcionales | 16 (RF-01 a RF-16) |
| Requerimientos no funcionales | 13 (RNF-01 a RNF-13) |
| Prioridad Alta / Media / Baja | 20 / 8 / 1 (total 29) |
| Problemas de la guía cubiertos | P1 a P5 (sección 1.2) |

---

## Parte 5. Revisión con IA (ambigüedades)

> **Nota para el estudiante:** la guía exige usar la IA con criterio propio. Esta sección es un modelo del registro que debe quedar en el repositorio. Repitan el proceso con su propia herramienta de IA, comparen su respuesta con esta y anoten qué aceptaron, qué modificaron y qué descartaron. En la defensa individual deberán explicar estas decisiones.

### 5.1 Instrucción entregada a la IA

> "Revisa estos requerimientos de un sistema de reservas de viajes. Señala frases ambiguas que no se puedan comprobar con una prueba concreta y propón una redacción verificable."

### 5.2 Ambigüedades detectadas

#### Ambigüedad 1 — "Eliminar destinos existentes"

| Elemento | Detalle |
|----------|---------|
| **Redacción original** | "El sistema debe permitir eliminar destinos existentes." |
| **Problema** | No dice qué pasa si el destino ya forma parte de un paquete. Hay tres interpretaciones: se borra igual y desaparece de los paquetes, se borra y deja paquetes dañados, o se bloquea la eliminación. Dos personas podrían programar comportamientos distintos y ambas dirían que cumplen. |
| **Redacción mejorada** | **RF-05:** "El administrador elimina un destino solo si ningún paquete lo usa. Si lo usa, el sistema rechaza la eliminación y muestra 'El destino pertenece a un paquete'." |
| **Por qué es más verificable** | Define una condición, un resultado para cada caso y un mensaje exacto. Se prueba con dos casos: un destino libre (se borra) y uno asociado (permanece). Coincide con la clave foránea `ON DELETE RESTRICT`. |

#### Ambigüedad 2 — "Consultar disponibilidad de paquetes"

| Elemento | Detalle |
|----------|---------|
| **Redacción original** | "Consultar disponibilidad de paquetes." |
| **Problema** | "Disponibilidad" puede significar fechas libres, paquete activo o cupos. Sin una definición, no se puede decidir si la consulta devuelve el valor correcto. |
| **Redacción mejorada** | **RF-11:** "El sistema lista los paquetes con fecha de inicio igual o posterior a hoy y muestra sus cupos disponibles (`available_slots`). Con 0 cupos muestra 'Agotado'." |
| **Por qué es más verificable** | Usa un campo concreto de la base de datos y dos ejemplos con resultado exacto ("3" y "Agotado"). |

#### Ambigüedad 3 — "Calcular costos en base a destinos seleccionados"

| Elemento | Detalle |
|----------|---------|
| **Redacción original** | "Calcular costos en base a destinos seleccionados." |
| **Problema** | No dice si se suma, se promedia o se multiplica; si el costo es por persona o por grupo; ni cuándo se recalcula. |
| **Redacción mejorada** | **RF-10:** "El costo total del paquete es la suma de los precios de sus destinos, por persona. Se recalcula cuando cambian sus destinos; un cambio posterior del precio de un destino no altera los paquetes ya creados." |
| **Por qué es más verificable** | Tiene una fórmula y un ejemplo numérico (100000 + 150000 = 250000; al agregar 50000, 300000). Se puede calcular a mano antes de la prueba. |

#### Ambigüedad 4 — "Validar datos ingresados por el usuario"

| Elemento | Detalle |
|----------|---------|
| **Redacción original** | "Validar datos ingresados por el usuario." |
| **Problema** | No indica qué datos, qué reglas ni qué ocurre al fallar. |
| **Redacción mejorada** | **RNF-01:** "Todo dato se valida por obligatoriedad, tipo, largo, formato y rango antes de guardarse. Ante un dato inválido, el sistema muestra un mensaje en español y no modifica la base de datos." con casos concretos. |
| **Por qué es más verificable** | Lista entradas inválidas específicas y un resultado observable: mensaje claro y tablas sin filas nuevas. |

### 5.3 Decisión del equipo sobre las sugerencias de la IA

| Sugerencia de la IA | Se contrasta con el caso | Decisión | Justificación |
|---------------------|--------------------------|----------|---------------|
| Bloquear la eliminación de destinos con paquetes asociados | La guía pide eliminar destinos y paquetes con múltiples destinos | **Incorporada** | Protege la integridad y es coherente con RNF-08 |
| Medir la disponibilidad con los cupos del paquete | El diagrama ya tiene `available_slots` | **Incorporada** | Usa un campo que existe en el diagrama |
| Calcular el costo como suma de precios | El diagrama guarda `total_cost` en el paquete | **Incorporada con ajuste** | Se agrega la regla de cuándo se recalcula, para que el valor guardado no quede ambiguo |
| Bloquear la cuenta tras 5 intentos fallidos | La guía pide "validar rigurosamente las credenciales" | **Postergada** | Es útil, pero agrega complejidad; queda en las mejoras de `04_revision_docente.md` |
| Usar el correo como identificador único y en minúsculas | Un cliente se registra e inicia sesión con su correo | **Incorporada con ajuste** | Se guarda en minúsculas para que "ANA@correo.cl" y "ana@correo.cl" cuenten como el mismo correo |

> **Criterio de calidad:** la IA propone, el equipo decide. Una sugerencia solo entra si se puede justificar con el caso y comprobar con una prueba.
