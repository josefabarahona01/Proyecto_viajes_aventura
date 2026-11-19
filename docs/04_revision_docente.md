# Viajes Aventura — Revisión docente (Sprint 1)

**Documento:** `docs/04_revision_docente.md` · **Versión:** 2.0
**Alcance revisado:** `01_analisis_y_requerimientos.md`, `02_modelo_bd_borrador.md`, `05_modelo_fisico_v1.md`, `schema.sql` y `tests/`
**Criterios de referencia:** guía de la ES4 (criterio 4.1.1) y PDF de la Clase 1 (identificador, prioridad y criterio de aceptación en cada requerimiento; diagrama con tablas, claves y relaciones; revisión con IA; registro en Jira).

---

## 1. Verificaciones realizadas

| N° | Verificación | Método | Resultado |
|----|--------------|--------|-----------|
| V1 | Los 29 requerimientos (16 RF y 13 RNF) tienen identificador, nombre, tipo, descripción, prioridad y criterio de aceptación | Automática (tabla completa, sin celdas vacías) | **Cumple** |
| V2 | No hay identificadores repetidos y toda referencia a un RF/RNF corresponde a un requerimiento existente | Automática | **Cumple** |
| V3 | La prioridad solo toma valores Alta, Media o Baja (20 / 8 / 1) | Automática | **Cumple** |
| V4 | Están todos los requerimientos mínimos pedidos: CRUD de destinos, paquetes, múltiples destinos, fechas y costos, disponibilidad, clientes, sesión, reservas, historial, validación, protección de contraseñas y datos | Lectura | **Cumple** |
| V5 | Cada criterio incluye un dato de ejemplo y un resultado observable | Lectura | **Cumple con observaciones** (ver M3) |
| V6 | Las 6 tablas tienen nombre, campos, tipos, PK y restricciones; las tablas con relaciones tienen FK | Lectura | **Cumple** |
| V7 | Los dos diagramas Mermaid (modelo lógico y físico) se dibujan sin errores | Automática (renderizador de Mermaid) | **Cumple** |
| V8 | Cada relación (R1 a R7) tiene cardinalidad, FK, comportamiento al eliminar y requerimientos que la justifican | Lectura | **Cumple** |
| V9 | Hay explicación de la duplicación de información y de la integridad | Lectura | **Cumple** |
| V10 | Los requerimientos que citan una prueba automática apuntan a pruebas que existen | Automática | **Cumple** |
| V11 | Las 52 pruebas pasan en una copia limpia, dos veces seguidas, siguiendo solo el README | Automática | **Cumple** |
| V12 | El modelo cumple lo que pide la guía: paquetes con **múltiples destinos** | Lectura | **Cumple** (con `package_destinations`; ver E-01) |
| V13 | No hay contradicciones entre requerimientos, modelo y pruebas | Lectura y cruce automático | **Cumple** |

---

## 2. Errores detectados y corregidos

| N° | Error | Dónde | Corrección aplicada |
|----|-------|-------|---------------------|
| E-01 | **Contradicción con la guía:** el diagrama del equipo tenía `packages.destination_id`, que permite un solo destino por paquete. La guía pide combinar múltiples destinos y el encargo incluye la tabla `Package_Destinations` | Diagrama del equipo | Se eliminó ese campo y se agregó la tabla `package_destinations` (relación N a M). Se conserva el resto del diagrama, incluida `cities` |
| E-02 | **Dato derivado sin regla:** `packages.total_cost` se guarda, pero ningún requerimiento decía cómo se calcula ni cuándo se recalcula | RF-10 | Se definió: suma de precios de los destinos, recalculada cuando cambian los destinos |
| E-03 | **Criterio ambiguo:** "disponibilidad" no tenía definición | RF-11 | Se definió con `available_slots`; con 0 cupos se muestra "Agotado" |
| E-04 | **Requerimiento imposible de probar sin administrador:** RF-12 crea solo clientes | RF-16 | Se agregó el procedimiento de administrador inicial |
| E-05 | **Referencias desactualizadas** en los documentos del Día 1 tras cambiar el modelo | `03_jira_sprint1_dia1.md` | Se actualizaron los rangos de requerimientos, tablas y secciones |

---

## 3. Errores y mejoras pendientes

### 3.1 Vacíos para resolver en el Hito 2

| N° | Pendiente | Detalle | Impacto | Sugerencia |
|----|-----------|---------|---------|------------|
| M1 | **Dinero como `REAL`** | `price` y `total_cost` usan `REAL` por el diagrama; los decimales binarios pueden dar errores de redondeo | Medio | Usar `INTEGER` (CLP no tiene decimales) o `DECIMAL` en MySQL |
| M2 | **Reservas repetidas** | Nada impide que un cliente reserve varias veces el mismo paquete | Medio | Decidir con el docente si se permite; si no, agregar una regla y una restricción |
| M3 | **Criterios que dependen de código aún inexistente** | RNF-03, RNF-13 (reservas simultáneas), RF-10, RF-14 y RF-16 solo se podrán probar cuando exista la lógica de negocio | Bajo | Marcarlos como "verificación en Hito 2" y escribir esas pruebas antes de programar |
| M4 | **Consistencia de `available_slots` y `total_cost`** | Son datos derivados guardados; pueden quedar distintos de la realidad si falla una operación | Alto | Actualizarlos en la misma transacción que la reserva o el cambio de destinos |
| M5 | **Reserva sin cantidad de personas ni estado** | Cada reserva ocupa 1 cupo y no se puede cancelar | Bajo | Si el docente lo pide, agregar `travelers` y `status` |
| M6 | **Fechas como texto** | `VARCHAR(10)` validado con `CHECK`; MySQL permite el tipo `DATE` | Bajo | Migrar a `DATE` al pasar a MySQL |

### 3.2 Supuestos que hay que confirmar con el docente

| N° | Supuesto | Alternativa |
|----|----------|-------------|
| S1 | Costo del paquete = suma de precios de sus destinos, por persona | Costo definido a mano por paquete |
| S4 | Una reserva ocupa 1 cupo | Agregar cantidad de personas |
| S8 | No se cancelan reservas | Agregar estado de reserva |
| S9 | Un paquete combina uno o más destinos (tabla intermedia) | Mantener un único destino, si el docente lo acepta (incumple la guía) |

### 3.3 Mejoras recomendadas (no obligatorias)

| N° | Mejora | Beneficio |
|----|--------|-----------|
| B1 | Bloqueo temporal de la cuenta tras varios intentos fallidos de inicio de sesión | Protege contra fuerza bruta |
| B2 | Tabla de auditoría (quién cambió qué y cuándo) | Trazabilidad |
| B3 | Separar `countries` de `cities` | Evita errores de escritura en el país |
| B4 | Vincular cada requerimiento con las tarjetas del Product Backlog | Trazabilidad requerimiento → tarea |
| B5 | Mantener un registro de uso de IA (qué se pidió, qué se aceptó, qué se descartó) | Es parte de la defensa individual |

### 3.4 Observación sobre la revisión con IA

La Parte 5 de `01_analisis_y_requerimientos.md` es un **modelo de registro**. Para que sea evidencia propia, cada integrante debe repetir la consulta con su herramienta de IA, comparar con el caso y anotar su propia decisión. Según la guía, un registro copiado sin análisis es insuficiente.

---

## 4. Limitaciones del modelo (para no contradecirse en la defensa)

| Limitación | Cómo se aborda |
|------------|----------------|
| El diagrama Mermaid no muestra `CHECK`, `UNIQUE` compuestos ni el comportamiento al eliminar | Están en las tablas 3.2 a 3.7 de `02_modelo_bd_borrador.md` y en la sección 3.9 |
| La base no puede exigir "al menos un destino por paquete", "fecha de inicio futura" ni que `total_cost` sea la suma real | Se validan en la lógica de negocio (Hito 2) |
| En SQLite las claves foráneas no se aplican por defecto | `connection.py` las activa y verifica; hay una prueba |
| Los tipos `VARCHAR` y `DATE` son lógicos en SQLite | Se controlan con `CHECK` en el modelo físico |

## 5. Estado final

| Entregable | Estado |
|------------|--------|
| Análisis del problema, requerimientos y revisión con IA (`01`) | Listo; cada integrante debe registrar su propia sesión de IA |
| Modelo lógico y justificación (`02`) | Listo |
| **Modelo físico v1** (`05` y `schema.sql`) | **Listo**, con 52 pruebas automáticas |
| Proyecto base y prueba de SQLite | Listo |
| Jira, roles y backlogs (`03`, `06`, `07`) | Listos; reemplazar los nombres de responsables |

**Próximo paso (Hito 2):** resolver M1 a M6, confirmar S1, S4, S8 y S9 con el docente, adaptar el esquema a MySQL e implementar el primer flujo.
