# Viajes Aventura — Tarjetas Jira del Día 2 y cierre del Hito 1 (Sprint 1 · Clase 2)

**Documento:** `docs/06_jira_sprint1_dia2.md`
**Equipo:** [Estudiante A] y [Estudiante B]. Reemplacen por sus nombres reales.
**Tablero:** Por hacer → En progreso → Hecho. Durante la revisión, la tarjeta queda En progreso.

> Los números VA-xx continúan los del Día 1. Ajústenlos a los de su tablero.

## 1. Relación con las tareas del Sprint 1

| Tarea del Sprint 1 | Clase | Tarjetas | Evidencia que pide la clase |
|--------------------|-------|----------|------------------------------|
| 3. Revisar y subir el diseño | Clase 2 | VA-08, VA-09 | **Requerimientos y modelo físico v1 en `docs/`** |
| 4. Preparar el proyecto base | Clase 2 | VA-10 | Repositorio, estructura por capas y configuración |
| 5. Probar SQLite y cerrar el hito | Clase 2 | VA-11, VA-12 | Prueba repetible y enlaces de entrega en Jira |

## 2. Tarjetas

### VA-08 · Requerimientos corregidos (v2.0)

| Campo | Contenido |
|-------|-----------|
| **Nombre** | Corregir y subir los requerimientos a `docs/` |
| **Descripción** | Alinear los requerimientos con el diagrama del equipo y la guía: ciudades, varios destinos por paquete, costo calculado, cupos, reservas, administrador inicial (RF-16) y pruebas automáticas citadas en RNF-01, RNF-02, RNF-05, RNF-07, RNF-08, RNF-10 y RNF-13. |
| **Responsable** | [Estudiante A] corrige · [Estudiante B] revisa que cada criterio se pueda comprobar |
| **Evidencia esperada** | `docs/01_analisis_y_requerimientos.md` v2.0 (16 RF y 13 RNF); rama `docs/va-08-requirements` y su Pull Request. |
| **Estado inicial** | Por hacer |
| **Próximo paso** | Abrir el PR, pedir la revisión y confirmar con el docente los supuestos S1, S4, S8 y S9. |

### VA-09 · Modelo físico v1

| Campo | Contenido |
|-------|-----------|
| **Nombre** | Subir el modelo físico v1 a `docs/` |
| **Descripción** | Escribir el esquema SQL para SQLite con PK, FK, `ON DELETE`, `CHECK`, `UNIQUE` e índices; actualizar el diagrama ER y explicar qué regla asegura la base de datos y cuál la lógica de negocio. |
| **Responsable** | [Estudiante B] · Revisa: [Estudiante A] |
| **Evidencia esperada** | `docs/05_modelo_fisico_v1.md`, `docs/02_modelo_bd_borrador.md` y `src/viajes_aventura/persistence/schema.sql`; rama `docs/va-09-physical-model` y su PR. |
| **Estado inicial** | Por hacer |
| **Próximo paso** | Abrir el PR y preparar la explicación de la regla que representa una relación (por ejemplo, `RESTRICT` en `destination_id`). |

### VA-10 · Proyecto base por capas

| Campo | Contenido |
|-------|-----------|
| **Nombre** | Preparar el repositorio y la estructura por capas |
| **Descripción** | Crear la estructura `presentation / business / persistence`, la configuración con `.env`, `.env.example`, `.gitignore`, `requirements.txt` y el README con los pasos para preparar el entorno y ejecutar la prueba. |
| **Responsable** | [Estudiante A] · Revisa: [Estudiante B] |
| **Evidencia esperada** | Repositorio con la estructura del README; `.env` real fuera de Git; rama `feat/va-10-project-base` y su PR. |
| **Estado inicial** | Por hacer |
| **Próximo paso** | Subir el repositorio, comprobar que `git ls-files` no lista `.env` y abrir el PR. |

### VA-11 · Probar la conexión a SQLite

| Campo | Contenido |
|-------|-----------|
| **Nombre** | Probar SQLite con una prueba repetible |
| **Descripción** | Verificar la conexión con claves foráneas activas, crear el esquema dos veces sin error y ejecutar las pruebas automáticas siguiendo solo los pasos del README. |
| **Responsable** | [Estudiante B] ejecuta · [Estudiante A] repite los pasos en otro computador |
| **Evidencia esperada** | Salida de `python scripts/check_db.py` (termina en `OK`) y de `python -m pytest` (`52 passed`), pegadas en la tarjeta. |
| **Estado inicial** | Por hacer |
| **Próximo paso** | Enlazar el resultado en Jira. Si algo falla en el equipo del compañero, corregir el README. |

### VA-12 · Cerrar el Hito 1

| Campo | Contenido |
|-------|-----------|
| **Nombre** | Entregar la evidencia del Hito 1 |
| **Descripción** | Enlazar en Jira el repositorio, el commit, el PR revisado y la prueba de conexión. Actualizar roles y backlogs. Cada integrante registra su aporte. |
| **Responsable** | [Estudiante A] (Líder de Proyecto) coordina · ambos registran su aporte |
| **Evidencia esperada** | Los cuatro enlaces en la tarjeta y `docs/07_roles_y_backlog.md` actualizado. |
| **Estado inicial** | Por hacer |
| **Próximo paso** | Entregar a tiempo: un Hito 1 tardío sin justificación limita G.11 a un máximo de Competente. |

## 3. Plan de trabajo en pareja

| Orden | Tarjeta | [Estudiante A] | [Estudiante B] |
|-------|---------|:--------------:|:--------------:|
| 1 | VA-08 | Corrige | Revisa |
| 1 | VA-09 | Revisa | Corrige |
| 2 | VA-10 | Crea | Revisa |
| 3 | VA-11 | Repite los pasos | Ejecuta |
| 4 | VA-12 | Coordina | Registra aporte |

## 4. Registro de seguimiento (modelo)

| Momento | Qué anotar |
|---------|------------|
| **Inicio de clase** | Fecha, responsable y evidencia que esperan producir |
| **Fin de clase** | Qué quedó listo, enlace al avance y qué falta para cerrar la tarjeta |

## 5. Checklist de entrega del Hito 1

| N° | Verificación | Cómo comprobarla | Listo |
|----|--------------|------------------|:-----:|
| 1 | Requerimientos con identificador, prioridad y criterio de aceptación en `docs/` | Abrir `docs/01_analisis_y_requerimientos.md` | ☐ |
| 2 | Modelo físico v1 con tablas, claves y relaciones en `docs/` | Abrir `docs/05_modelo_fisico_v1.md` y ver el diagrama | ☐ |
| 3 | Repositorio con estructura por capas | Comparar con el árbol del README | ☐ |
| 4 | `.env.example` y `.gitignore` versionados; `.env` no | `git ls-files` muestra `.env.example` y no muestra `.env` | ☐ |
| 5 | Prueba de conexión repetible | `python scripts/check_db.py` y `python -m pytest` terminan bien dos veces seguidas | ☐ |
| 6 | Todo entró a `main` mediante un PR aprobado | Ver el historial de PR en el repositorio | ☐ |
| 7 | Tarjetas actualizadas con fecha, responsable, evidencia y enlaces | Revisar el tablero de Jira | ☐ |
| 8 | Roles y backlogs actualizados | Abrir `docs/07_roles_y_backlog.md` | ☐ |
| 9 | Registro de uso de IA con decisiones propias de cada integrante | Revisar la Parte 5 del documento 01 | ☐ |
| 10 | Entrega dentro del plazo | Fecha y hora de la entrega | ☐ |

## 6. Ramas y Pull Requests sugeridos

| Tarjeta | Rama | Contenido del PR |
|---------|------|------------------|
| VA-08 | `docs/va-08-requirements` | Documento 01 v2.0 |
| VA-09 | `docs/va-09-physical-model` | Documentos 02 y 05 y `schema.sql` |
| VA-10 | `feat/va-10-project-base` | Estructura, configuración y README |
| VA-11 | `test/va-11-sqlite-connection` | `scripts/check_db.py` y pruebas |

Pasos de cada PR: el autor crea la rama y publica su commit, abre el PR hacia `main`, el compañero revisa y aprueba o pide cambios, y se integra el PR aprobado y se enlaza en Jira. **El push directo a `main` está prohibido.**

## 7. Anotaciones para el Product Backlog

Siguen pendientes (no se trabajan en el Sprint 1): diagrama BPMN, UML de casos de uso, UML de clases, funcionalidades de negocio, autenticación e informe técnico final.
