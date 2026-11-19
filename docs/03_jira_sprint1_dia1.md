# Viajes Aventura — Tarjetas Jira del Día 1 (Sprint 1 · Clase 1)

**Documento:** `docs/03_jira_sprint1_dia1.md`
**Equipo:** máximo 2 integrantes → **[Estudiante A]** y **[Estudiante B]**. Reemplacen por sus nombres reales.
**Tablero:** Por hacer → En progreso → Hecho.

> Los números VA-xx son sugeridos. Ajústenlos a los que les asigne su tablero de Jira.
> Las tarjetas de la Clase 2 (revisar y subir el diseño, repositorio, prueba de SQLite, cierre del hito) **no** se incluyen aquí.

## 1. Relación con las tareas del Sprint 1

| Tarea del Sprint 1 | Clase | Tarjetas de este documento |
|--------------------|-------|----------------------------|
| 1. Redactar requerimientos | Clase 1 | VA-01, VA-02, VA-03, VA-06 |
| 2. Bocetar la base de datos | Clase 1 | VA-04, VA-05 |
| Cierre de revisión del día | Clase 1 | VA-07 |

## 2. Tarjetas

### VA-01 · Analizar el problema y los actores

| Campo | Contenido |
|-------|-----------|
| **Nombre** | Analizar el problema de Viajes Aventura |
| **Descripción** | Leer la guía y el PDF de la clase. Identificar qué necesita la empresa, los problemas actuales, los usuarios (administrador, cliente, visitante) y las funcionalidades. Anotar supuestos (S1 a S9). |
| **Responsable** | [Estudiante A] · Revisa: [Estudiante B] |
| **Evidencia esperada** | Parte 1 y sección 1.5 de `docs/01_analisis_y_requerimientos.md`. |
| **Estado inicial** | Por hacer |
| **Próximo paso** | Pasar a En progreso y validar los supuestos con el docente. |

### VA-02 · Redactar requerimientos funcionales

| Campo | Contenido |
|-------|-----------|
| **Nombre** | Redactar requerimientos funcionales (RF-01 a RF-16) |
| **Descripción** | Escribir cada requerimiento con identificador, nombre, descripción, prioridad y criterio de aceptación con datos de ejemplo. Cubrir destinos, paquetes, disponibilidad, clientes, sesión, reservas e historial. |
| **Responsable** | [Estudiante A] redacta · [Estudiante B] revisa que cada criterio se pueda comprobar |
| **Evidencia esperada** | Tabla 2.2 de `docs/01_analisis_y_requerimientos.md`, en la rama `docs/va-02-requirements`. |
| **Estado inicial** | Por hacer |
| **Próximo paso** | Pasar a En progreso; cuando [Estudiante B] termine la revisión, dejar la tarjeta En progreso hasta la Clase 2 (revisión del diseño). |

### VA-03 · Redactar requerimientos no funcionales

| Campo | Contenido |
|-------|-----------|
| **Nombre** | Redactar requerimientos no funcionales (RNF-01 a RNF-13) |
| **Descripción** | Definir requisitos de seguridad (hash, validación, protección de datos y credenciales, control de acceso), persistencia, integridad, mensajes, arquitectura y pruebas. Cada uno con una prueba concreta. |
| **Responsable** | [Estudiante B] redacta · [Estudiante A] revisa |
| **Evidencia esperada** | Tabla 2.3 de `docs/01_analisis_y_requerimientos.md`. |
| **Estado inicial** | Por hacer |
| **Próximo paso** | Pasar a En progreso; verificar que ninguna prueba dependa de código aún inexistente. |

### VA-04 · Bocetar tablas, campos y restricciones

| Campo | Contenido |
|-------|-----------|
| **Nombre** | Bocetar tablas, campos y restricciones de la base de datos |
| **Descripción** | Partir del diagrama del equipo y definir las tablas `users`, `cities`, `destinations`, `packages`, `package_destinations` y `reservations`, con campos, tipos, PK, FK y restricciones (NOT NULL, UNIQUE, CHECK, DEFAULT). |
| **Responsable** | [Estudiante B] · Revisa: [Estudiante A] |
| **Evidencia esperada** | Secciones 3.1 a 3.7 de `docs/02_modelo_bd_borrador.md`. |
| **Estado inicial** | Por hacer |
| **Próximo paso** | Pasar a En progreso; confirmar con el docente los supuestos S1 (costo por persona), S4 (un cupo por reserva) y S9 (varios destinos por paquete). |

### VA-05 · Diagrama entidad-relación y relaciones

| Campo | Contenido |
|-------|-----------|
| **Nombre** | Dibujar el diagrama ER en Mermaid y explicar las relaciones |
| **Descripción** | Construir el diagrama, definir cardinalidades y acciones al eliminar (RESTRICT/CASCADE), y justificar cada relación con al menos un requerimiento. |
| **Responsable** | [Estudiante A] dibuja · [Estudiante B] revisa la justificación |
| **Evidencia esperada** | Secciones 3.8, 3.9 y Parte 4 de `docs/02_modelo_bd_borrador.md`; captura del diagrama visualizado (opcional). |
| **Estado inicial** | Por hacer |
| **Próximo paso** | Pasar a En progreso; preparar la explicación de la regla que representa una relación para la revisión de avance. |

### VA-06 · Revisión con IA de ambigüedades

| Campo | Contenido |
|-------|-----------|
| **Nombre** | Revisar con IA las ambigüedades de los requerimientos |
| **Descripción** | Pedir a la IA que señale ambigüedades, comparar su respuesta con el caso y registrar qué se incorpora, modifica o descarta, con justificación. |
| **Responsable** | Ambos; cada uno registra su aporte |
| **Evidencia esperada** | Parte 5 de `docs/01_analisis_y_requerimientos.md` (instrucción usada, respuesta, decisión). |
| **Estado inicial** | Por hacer |
| **Próximo paso** | Pasar a En progreso; reemplazar el ejemplo por la sesión real de IA de cada integrante. |

### VA-07 · Revisión cruzada y cierre del día

| Campo | Contenido |
|-------|-----------|
| **Nombre** | Revisión cruzada de requerimientos y modelo (checklist docente) |
| **Descripción** | Aplicar la lista de verificación: identificador, prioridad y criterio en cada requerimiento; PK y FK en cada tabla; relaciones justificadas; sin contradicciones. Corregir errores y anotar pendientes. |
| **Responsable** | [Estudiante A] revisa lo de [Estudiante B] y viceversa |
| **Evidencia esperada** | `docs/04_revision_docente.md` con errores y mejoras pendientes. |
| **Estado inicial** | Por hacer |
| **Próximo paso** | Pasar a En progreso; enlazar los avances en Jira y dejar la lista de pendientes para la Clase 2. |

## 3. Plan de trabajo en pareja

| Orden | Tarjeta | [Estudiante A] | [Estudiante B] |
|-------|---------|:--------------:|:--------------:|
| 1 | VA-01 | Redacta | Revisa |
| 2 | VA-02 | Redacta | Revisa |
| 2 | VA-03 | Revisa | Redacta |
| 3 | VA-04 | Revisa | Redacta |
| 3 | VA-05 | Redacta | Revisa |
| 4 | VA-06 | Registra su aporte | Registra su aporte |
| 5 | VA-07 | Revisa lo de B | Revisa lo de A |

## 4. Registro de seguimiento (modelo)

Se copia una vez por tarjeta, al inicio y al término de la clase.

| Momento | Qué anotar | Ejemplo (VA-02) |
|---------|------------|-----------------|
| **Inicio de clase** | Fecha, responsable, evidencia que esperan producir | "2026-11-18 · Ana redacta · Evidencia: tabla RF-01 a RF-16" |
| **Fin de clase** | Qué quedó listo, enlace al avance, qué falta | "RF-01 a RF-16 redactados; enlace al commit; falta que Diego revise RF-09 y RF-12" |

## 5. Convención de ramas y revisión entre pares (recordatorio)

| Paso | Acción |
|------|--------|
| Rama | Una por tarjeta, por ejemplo `docs/va-02-requirements` |
| Pull request | El autor abre un PR hacia `main` |
| Revisión | El compañero aprueba o pide cambios |
| Integración | Se integra el PR aprobado y se enlaza en Jira. **El push directo a `main` está prohibido.** |

## 6. Anotaciones para el Product Backlog

Dejar anotado como pendiente futuro (no se trabaja hoy): diagrama BPMN (flujo de reservas y de gestión de paquetes), UML de casos de uso, UML de clases, funcionalidades pendientes e informe técnico final.
