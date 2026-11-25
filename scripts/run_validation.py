"""Responde las diez preguntas de validación con datos de ejemplo (SQLite en memoria).

Uso:  python scripts/run_validation.py
Genera: sql/validation_queries.sql y docs/respuestas_validacion.md
"""
import json
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

QUESTIONS = [
    ("Oferta y reservas", "¿Qué paquetes usan un destino que deja de ofrecerse? (destino 3: Ruta del Vino)",
     "Con package_destinations se pasa de destino a paquetes. Mientras exista alguna fila, el destino no se puede eliminar.",
     """SELECT p.id, p.name, p.start_date
FROM package_destinations pd
JOIN packages p ON p.id = pd.package_id
WHERE pd.destination_id = 3
ORDER BY p.start_date"""),
    ("Oferta y reservas", "¿Qué destinos incluye el paquete 1 y en qué orden se visitan?",
     "El orden vive en package_destinations.visit_order, único dentro de cada paquete.",
     """SELECT pd.visit_order, d.name AS destination, c.name AS city, c.country
FROM package_destinations pd
JOIN destinations d ON d.id = pd.destination_id
JOIN cities c ON c.id = d.city_id
WHERE pd.package_id = 1
ORDER BY pd.visit_order"""),
    ("Oferta y reservas", "¿El mismo paquete tiene cupos independientes para distintas fechas?",
     "Sí. Cada salida es una fila de packages (mismo recorrido, otra fecha) con su propio costo y available_slots. Los paquetes 1 y 2 tienen el mismo itinerario y cupos distintos.",
     """SELECT id, name, start_date, end_date, total_cost, available_slots
FROM packages
WHERE id IN (1, 2)
ORDER BY start_date"""),
    ("Oferta y reservas", "¿Quién realizó la reserva y qué personas viajarán? (reservas 1 y 3)",
     "reservations.user_id identifica a quien reservó. Los viajeros son las filas de passengers de esa reserva.",
     """SELECT r.id AS reservation, u.name AS booked_by, pa.full_name AS passenger, pa.document_number
FROM reservations r
JOIN users u ON u.id = r.user_id
JOIN passengers pa ON pa.reservation_id = r.id
WHERE r.id IN (1, 3)
ORDER BY r.id, pa.id"""),
    ("Oferta y reservas", "¿Cómo calculan los cupos disponibles antes de confirmar? (paquete 5, 3 cupos)",
     "Se lee packages.available_slots y se descuenta en UNA sola sentencia condicionada: UPDATE ... SET available_slots = available_slots - n WHERE id = ? AND available_slots >= n. Si afecta 0 filas, no hay cupos y la reserva no se confirma.",
     """SELECT id, name, available_slots
FROM packages
WHERE id = 5"""),
    ("Avance e historial", "¿Cuántos pasajeros están pendientes, viajando o con viaje finalizado?",
     "Se cuentan las filas de passengers agrupadas por reservations.status. Una reserva cancelada no cuenta.",
     """SELECT r.status, COUNT(pa.id) AS passengers
FROM reservations r
JOIN passengers pa ON pa.reservation_id = r.id
WHERE r.status <> 'cancelled'
GROUP BY r.status
ORDER BY r.status"""),
    ("Avance e historial", "¿Qué etapas completó una persona y cuál está cursando? (Pedro Soto, documento 20000001-1)",
     "La persona se encuentra por passengers.document_number y sus etapas son las de cada reserva donde viaja. El avance se registra por reserva porque el grupo viaja junto.",
     """SELECT r.id AS reservation, s.stage_order, s.name AS stage, s.status
FROM passengers pa
JOIN reservations r ON r.id = pa.reservation_id
JOIN stages s ON s.reservation_id = r.id
WHERE pa.document_number = '20000001-1'
ORDER BY r.id, s.stage_order"""),
    ("Avance e historial", "¿Cada reserva conserva avances, fechas y responsables propios? (reservas 4 y 5)",
     "Sí. stages pertenece a una reserva (reservation_id), con su propio estado, fechas y responsable (responsible_id hacia users).",
     """SELECT s.reservation_id, s.stage_order, s.name, s.status, s.start_date, s.end_date, u.name AS responsible
FROM stages s
LEFT JOIN users u ON u.id = s.responsible_id
WHERE s.reservation_id IN (4, 5)
ORDER BY s.reservation_id, s.stage_order"""),
    ("Avance e historial", "¿Cuántas personas usaron el paquete 1 durante diciembre de 2026?",
     "Se cuentan pasajeros de reservas no canceladas cuyo paquete se realiza dentro del período (fechas del paquete).",
     """SELECT p.id, p.name, COUNT(pa.id) AS people
FROM packages p
JOIN reservations r ON r.package_id = p.id
JOIN passengers pa ON pa.reservation_id = r.id
WHERE p.id = 1
  AND r.status <> 'cancelled'
  AND p.start_date <= '2026-12-31' AND p.end_date >= '2026-12-01'
GROUP BY p.id, p.name"""),
    ("Avance e historial", "¿Pueden recuperar el precio y el itinerario de una reserva anterior? (reserva 1)",
     "Sí. La reserva guarda unit_price y total_price, y reservation_destinations guarda la copia del itinerario con nombre y precio de cada destino al momento de reservar.",
     """SELECT r.id AS reservation, r.unit_price, r.total_price, rd.visit_order, rd.destination_name, rd.price
FROM reservations r
JOIN reservation_destinations rd ON rd.reservation_id = r.id
WHERE r.id = 1
ORDER BY rd.visit_order"""),
]


def connect():
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript((ROOT / "sql" / "sqlite" / "schema.sql").read_text(encoding="utf-8"))
    conn.executescript((ROOT / "sql" / "seed.sql").read_text(encoding="utf-8"))
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def run(conn, sql, params=()):
    cur = conn.execute(sql, params)
    cols = [c[0] for c in cur.description] if cur.description else []
    return cols, [list(r) for r in cur.fetchall()]


def md_table(cols, rows):
    if not cols:
        return ""
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    out += ["| " + " | ".join("" if v is None else str(v) for v in r) + " |" for r in rows]
    return "\n".join(out)


def main():
    conn = connect()
    results = []
    md = ["# Respuestas a las diez preguntas de validación", "",
          "Resultados obtenidos al ejecutar `scripts/run_validation.py` sobre `sql/sqlite/schema.sql` + `sql/seed.sql` (datos ficticios).", ""]
    sql_file = ["-- Consultas de validación del modelo físico v2 (se ejecutan sobre sql/seed.sql)", ""]
    for number, (block, question, answer, sql) in enumerate(QUESTIONS, 1):
        cols, rows = run(conn, sql)
        results.append({"n": number, "block": block, "question": question, "answer": answer,
                        "sql": sql, "cols": cols, "rows": rows})
        md += [f"## {number}. {question}", "", answer, "", "```sql", sql + ";", "```", "", md_table(cols, rows), ""]
        sql_file += [f"-- {number}. {question}", sql + ";", ""]

    # Mini desafío: una salida con tres cupos (paquete 5)
    md += ["## Mini desafío: una salida con tres cupos (paquete 5)", ""]
    mini = []
    for who, people in (("Ana", 2), ("Pedro", 2), ("Solicitud de 1 pasajero", 1)):
        cur = conn.execute(
            "UPDATE packages SET available_slots = available_slots - ? WHERE id = 5 AND available_slots >= ?",
            (people, people))
        left = conn.execute("SELECT available_slots FROM packages WHERE id = 5").fetchone()[0]
        mini.append({"who": who, "people": people, "confirmed": cur.rowcount == 1, "left": left})
    conn.commit()
    md += [md_table(["Solicitud", "Pasajeros", "Resultado", "Cupos que quedan"],
                    [[m["who"], m["people"], "Confirmada" if m["confirmed"] else "Rechazada: No hay cupos disponibles", m["left"]] for m in mini]), ""]

    # Conservación de condiciones: se cambia el precio de un destino y se quita de un paquete
    before = run(conn, QUESTIONS[9][3])[1]
    conn.execute("UPDATE destinations SET price = 999999 WHERE id = 3")
    conn.execute("DELETE FROM package_destinations WHERE package_id = 1 AND destination_id = 3")
    after = run(conn, QUESTIONS[9][3])[1]
    unchanged = before == after
    md += ["## Comprobación de historia: cambiar el precio del destino 3 y quitarlo del paquete 1", "",
           f"La reserva 1 antes y después del cambio es idéntica: **{unchanged}**.", ""]

    Path(ROOT / "docs").mkdir(exist_ok=True)
    (ROOT / "docs" / "respuestas_validacion.md").write_text("\n".join(md), encoding="utf-8")
    (ROOT / "sql" / "validation_queries.sql").write_text("\n".join(sql_file), encoding="utf-8")
    (ROOT / "docs" / "validation_results.json").write_text(
        json.dumps({"questions": results, "mini": mini, "history_unchanged": unchanged}, ensure_ascii=False, indent=1),
        encoding="utf-8")
    for r in results:
        print(f"{r['n']:>2}. {r['question'][:70]} -> {len(r['rows'])} fila(s)")
    print("Mini desafío:", [(m["who"], m["confirmed"], m["left"]) for m in mini])
    print("Historia intacta:", unchanged)
    return 0


if __name__ == "__main__":
    sys.exit(main())
