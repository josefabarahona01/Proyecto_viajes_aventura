# Viajes Aventura

Sistema de gestión para una agencia de viajes (destinos, paquetes turísticos y reservas).
Proyecto de la asignatura **TI3021 Programación Orientada a Objeto Seguro** · Unidad 4 · ES4.

**Estado:** Sprint 1 (Hito 1). Hay requerimientos, modelo de base de datos, estructura por capas y prueba de conexión a SQLite. Todavía no hay funcionalidades para el usuario.

## Equipo

| Integrante | Rol |
|------------|-----|
| [Estudiante A] | Líder de Proyecto |
| [Estudiante B] | Desarrollador/a y control de calidad |

Detalle de roles y backlogs: `docs/07_roles_y_backlog.md`.

## Requisitos

- Python 3.11 o superior
- Git

## Preparar el entorno

Ejecute estos comandos desde la carpeta del proyecto.

**Windows (PowerShell):**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

El archivo `.env` es local y **nunca se sube a Git**. Si necesita cambiar la ruta de la base de datos, edite `DB_PATH` en `.env`.

## Probar la conexión a SQLite

```bash
python scripts/check_db.py
```

Resultado esperado (la ruta y la versión de SQLite pueden variar):

```text
Base de datos: <ruta del proyecto>/data/viajes_aventura.db
Versión de SQLite: 3.xx.x
Claves foráneas activas: sí
Tablas encontradas: cities, destinations, package_destinations, packages, reservations, users
OK: la conexión a SQLite y la creación del esquema funcionan.
```

El comando termina con código 0 si todo está bien y con código 1 si algo falla. Se puede ejecutar muchas veces seguidas.

## Ejecutar las pruebas automáticas

```bash
python -m pytest
```

Resultado esperado: `52 passed`. Las pruebas usan bases de datos temporales y no tocan `data/`.

| Archivo | Qué comprueba |
|---------|---------------|
| `tests/test_sqlite_connection.py` | Conexión, claves foráneas, creación repetible del esquema, persistencia, integridad y restricciones |
| `tests/test_project_structure.py` | Separación por capas, consultas sin concatenación y manejo de secretos |

## Estructura del proyecto

```text
viajes_aventura/
├── docs/                      Documentación del proyecto
├── scripts/check_db.py        Prueba manual de conexión
├── src/viajes_aventura/
│   ├── config.py              Lee la configuración desde .env
│   ├── presentation/          Capa de presentación (menús, entrada y salida)
│   ├── business/              Capa de lógica de negocio (reglas y validaciones)
│   └── persistence/           Capa de persistencia (conexión y SQL)
│       ├── connection.py
│       ├── schema.py
│       └── schema.sql         Modelo físico v1
├── tests/
├── .env.example               Plantilla de configuración (sí se versiona)
├── .gitignore
├── pytest.ini
└── requirements.txt
```

**Regla de las capas:** presentación llama a negocio; negocio llama a persistencia. Solo `persistence/` importa `sqlite3` y solo allí se escribe SQL, siempre con parámetros (`?`).

## Convenciones

- Código Python y SQL en **inglés**; mensajes al usuario en **español**.
- Ninguna contraseña ni clave se escribe en el código. Las contraseñas se guardarán como hash (Hito 2).
- Toda integración a `main` pasa por un Pull Request aprobado. **No se hace push directo a `main`.**

## Crear el repositorio (una sola vez)

El repositorio remoto se crea desde la cuenta del equipo (por ejemplo, en GitHub), vacío y sin README. Luego, desde la carpeta del proyecto:

```bash
git init -b main
git add README.md .gitignore .env.example
git commit -m "chore: inicia el repositorio"
git remote add origin <URL-del-repositorio>
git push -u origin main
```

Ese primer commit es el único que va directo a `main`, porque `main` aún no existe. Todo lo demás (estructura por capas, documentación y pruebas) entra por ramas y Pull Request, como indica la sección siguiente. Antes de cada commit, compruebe con `git status` que **`.env` no aparece**.

## Flujo de trabajo con Git

```bash
git checkout -b docs/va-08-requirements     # una rama por tarjeta de Jira
git add <archivos>
git commit -m "docs: alinea requerimientos con el diagrama v2.0 (VA-08)"
git push -u origin docs/va-08-requirements
# Abrir el Pull Request hacia main; el compañero lo revisa y aprueba.
# Integrar el PR aprobado y enlazarlo en la tarjeta de Jira.
```

## Documentación

| Archivo | Contenido |
|---------|-----------|
| `docs/01_analisis_y_requerimientos.md` | **Requerimientos** (16 funcionales y 13 no funcionales, v2.0), análisis del problema y revisión con IA |
| `docs/02_modelo_bd_borrador.md` | Modelo lógico: tablas, relaciones, diagrama ER y justificación |
| `docs/03_jira_sprint1_dia1.md` | Tarjetas de Jira del Día 1 |
| `docs/04_revision_docente.md` | Revisión docente: verificaciones, errores corregidos y pendientes |
| `docs/05_modelo_fisico_v1.md` | **Modelo físico v1** (SQLite): diagrama ER, reglas, pruebas y script SQL |
| `docs/06_jira_sprint1_dia2.md` | Tarjetas del Día 2 y checklist de entrega del Hito 1 |
| `docs/07_roles_y_backlog.md` | Roles del equipo, Product Backlog y Sprint Backlog |

## Próximos pasos (Hito 2)

Adaptar el esquema a MySQL, implementar el primer flujo completo y agregar autenticación con hash de contraseñas.
