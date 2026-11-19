# Viajes Aventura — Roles del equipo, Product Backlog y Sprint Backlog

**Documento:** `docs/07_roles_y_backlog.md` · **Versión:** 2.0 (Hito 1)

> Los nombres son marcadores: reemplacen [Estudiante A] y [Estudiante B] por los de ustedes. Los sprints posteriores al Sprint 1 son una **propuesta** que deben ajustar con el calendario de la asignatura y con el docente.

## 1. Roles del equipo (máximo 2 integrantes)

| Rol | Persona | Responsabilidades |
|-----|---------|-------------------|
| **Líder de Proyecto** | [Estudiante A] | Coordinar las actividades, organizar las reuniones de seguimiento, supervisar el cumplimiento de las tareas y mantener la comunicación con el docente |
| **Desarrollador/a y control de calidad** | [Estudiante B] | Revisar cada Pull Request, mantener las pruebas automáticas y verificar que cada requerimiento tenga su prueba |
| **Ambos** | A y B | Redactar, programar y documentar; registrar su aporte individual en Jira; entender y justificar todo el código y el uso de IA (necesario para la defensa individual) |

Reuniones de seguimiento propuestas: una breve al inicio y otra al cierre de cada clase, y una revisión semanal de Jira.

## 2. Product Backlog

| ID | Elemento | Requerimientos | Prioridad | Sprint |
|----|----------|----------------|-----------|--------|
| PB-01 | Requerimientos verificables | Todos | Alta | 1 |
| PB-02 | Modelo de base de datos (lógico y físico v1) | RNF-07, RNF-08 | Alta | 1 |
| PB-03 | Proyecto base por capas y configuración | RNF-05, RNF-10, RNF-11 | Alta | 1 |
| PB-04 | Prueba de conexión a SQLite | RNF-07, RNF-08, RNF-12 | Alta | 1 |
| PB-05 | Adaptar el esquema y la conexión a MySQL | RNF-07 | Alta | 2 |
| PB-06 | Registro e inicio de sesión con hash de contraseñas | RF-12, RF-13, RNF-03, RNF-04 | Alta | 2 |
| PB-07 | Administrador inicial y control de acceso por rol | RF-16, RNF-06 | Alta | 2 |
| PB-08 | Gestión de ciudades y destinos | RF-01 a RF-06 | Alta | 2–3 |
| PB-09 | Paquetes: creación, varios destinos, fechas y costo | RF-07 a RF-10 | Alta | 3 |
| PB-10 | Disponibilidad de paquetes | RF-11 | Alta | 3 |
| PB-11 | Reservas, control de cupos e historial | RF-14, RF-15, RNF-13 | Alta | 3 |
| PB-12 | Validación de datos y mensajes en español | RNF-01, RNF-09 | Alta | 2–3 |
| PB-13 | Bloqueo de cuenta tras intentos fallidos (mejora B1) | RF-13 | Baja | 3 |
| PB-14 | Diagrama BPMN (flujo de reservas y de gestión de paquetes) | — | Media | 2 |
| PB-15 | UML de casos de uso y de clases | — | Media | 2 |
| PB-16 | Informe técnico grupal (modelo físico, BPMN y UML) | — | Alta | Final |
| PB-17 | Desafío Experto: interfaz gráfica que reutilice las capas | — | Baja | Opcional |
| PB-18 | Defensa individual: registro del uso de IA y de decisiones | — | Alta | Continuo |

## 3. Sprint Backlog del Sprint 1

| Tarea | Tarjetas | Clase | Responsable | Estado |
|-------|----------|-------|-------------|--------|
| 1. Redactar requerimientos | VA-01, VA-02, VA-03, VA-06 | 1 | A y B | Hecha |
| 2. Bocetar la base de datos | VA-04, VA-05, VA-07 | 1 | A y B | Hecha |
| 3. Revisar y subir el diseño | VA-08, VA-09 | 2 | A y B | En progreso (queda en revisión del PR) |
| 4. Preparar el proyecto base | VA-10 | 2 | [Estudiante A] | En progreso (queda en revisión del PR) |
| 5. Probar SQLite y cerrar el hito | VA-11, VA-12 | 2 | [Estudiante B] / [Estudiante A] | Por hacer hasta enlazar la evidencia |

## 4. Registro de aporte individual (modelo)

| Integrante | Qué aportó | Evidencia (PR / commit) | Próximo paso |
|------------|------------|-------------------------|--------------|
| [Estudiante A] | | | |
| [Estudiante B] | | | |
