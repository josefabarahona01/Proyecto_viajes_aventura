# Respuestas a las diez preguntas de validación

Resultados obtenidos al ejecutar `scripts/run_validation.py` sobre `sql/sqlite/schema.sql` + `sql/seed.sql` (datos ficticios).

## 1. ¿Qué paquetes usan un destino que deja de ofrecerse? (destino 3: Ruta del Vino)

Con package_destinations se pasa de destino a paquetes. Mientras exista alguna fila, el destino no se puede eliminar.

```sql
SELECT p.id, p.name, p.start_date
FROM package_destinations pd
JOIN packages p ON p.id = pd.package_id
WHERE pd.destination_id = 3
ORDER BY p.start_date;
```

| id | name | start_date |
|---|---|---|
| 3 | Cuyo Express - Nov 2026 | 2026-11-22 |
| 1 | Cono Sur Clásico - Dic 2026 | 2026-12-10 |
| 2 | Cono Sur Clásico - Ene 2027 | 2027-01-14 |
| 5 | Andes y Vinos - Feb 2027 | 2027-02-04 |

## 2. ¿Qué destinos incluye el paquete 1 y en qué orden se visitan?

El orden vive en package_destinations.visit_order, único dentro de cada paquete.

```sql
SELECT pd.visit_order, d.name AS destination, c.name AS city, c.country
FROM package_destinations pd
JOIN destinations d ON d.id = pd.destination_id
JOIN cities c ON c.id = d.city_id
WHERE pd.package_id = 1
ORDER BY pd.visit_order;
```

| visit_order | destination | city | country |
|---|---|---|---|
| 1 | Cerro San Cristóbal | Santiago | Chile |
| 2 | Ruta del Vino Luján de Cuyo | Mendoza | Argentina |
| 3 | Barrio San Telmo | Buenos Aires | Argentina |

## 3. ¿El mismo paquete tiene cupos independientes para distintas fechas?

Sí. Cada salida es una fila de packages (mismo recorrido, otra fecha) con su propio costo y available_slots. Los paquetes 1 y 2 tienen el mismo itinerario y cupos distintos.

```sql
SELECT id, name, start_date, end_date, total_cost, available_slots
FROM packages
WHERE id IN (1, 2)
ORDER BY start_date;
```

| id | name | start_date | end_date | total_cost | available_slots |
|---|---|---|---|---|---|
| 1 | Cono Sur Clásico - Dic 2026 | 2026-12-10 | 2026-12-17 | 100000.0 | 17 |
| 2 | Cono Sur Clásico - Ene 2027 | 2027-01-14 | 2027-01-21 | 100000.0 | 18 |

## 4. ¿Quién realizó la reserva y qué personas viajarán? (reservas 1 y 3)

reservations.user_id identifica a quien reservó. Los viajeros son las filas de passengers de esa reserva.

```sql
SELECT r.id AS reservation, u.name AS booked_by, pa.full_name AS passenger, pa.document_number
FROM reservations r
JOIN users u ON u.id = r.user_id
JOIN passengers pa ON pa.reservation_id = r.id
WHERE r.id IN (1, 3)
ORDER BY r.id, pa.id;
```

| reservation | booked_by | passenger | document_number |
|---|---|---|---|
| 1 | Ana Pérez | Ana Pérez | 10000001-1 |
| 1 | Ana Pérez | Marta Pérez | 10000002-2 |
| 3 | Pedro Soto | Pedro Soto | 20000001-1 |
| 3 | Pedro Soto | Carla Soto | 20000002-2 |

## 5. ¿Cómo calculan los cupos disponibles antes de confirmar? (paquete 5, 3 cupos)

Se lee packages.available_slots y se descuenta en UNA sola sentencia condicionada: UPDATE ... SET available_slots = available_slots - n WHERE id = ? AND available_slots >= n. Si afecta 0 filas, no hay cupos y la reserva no se confirma.

```sql
SELECT id, name, available_slots
FROM packages
WHERE id = 5;
```

| id | name | available_slots |
|---|---|---|
| 5 | Andes y Vinos - Feb 2027 | 3 |

## 6. ¿Cuántos pasajeros están pendientes, viajando o con viaje finalizado?

Se cuentan las filas de passengers agrupadas por reservations.status. Una reserva cancelada no cuenta.

```sql
SELECT r.status, COUNT(pa.id) AS passengers
FROM reservations r
JOIN passengers pa ON pa.reservation_id = r.id
WHERE r.status <> 'cancelled'
GROUP BY r.status
ORDER BY r.status;
```

| status | passengers |
|---|---|
| finished | 1 |
| pending | 5 |
| traveling | 2 |

## 7. ¿Qué etapas completó una persona y cuál está cursando? (Pedro Soto, documento 20000001-1)

La persona se encuentra por passengers.document_number y sus etapas son las de cada reserva donde viaja. El avance se registra por reserva porque el grupo viaja junto.

```sql
SELECT r.id AS reservation, s.stage_order, s.name AS stage, s.status
FROM passengers pa
JOIN reservations r ON r.id = pa.reservation_id
JOIN stages s ON s.reservation_id = r.id
WHERE pa.document_number = '20000001-1'
ORDER BY r.id, s.stage_order;
```

| reservation | stage_order | stage | status |
|---|---|---|---|
| 3 | 1 | Documentación | pending |
| 3 | 2 | En viaje | pending |
| 3 | 3 | Retorno y cierre | pending |
| 4 | 1 | Documentación | completed |
| 4 | 2 | En viaje | in_progress |
| 4 | 3 | Retorno y cierre | pending |

## 8. ¿Cada reserva conserva avances, fechas y responsables propios? (reservas 4 y 5)

Sí. stages pertenece a una reserva (reservation_id), con su propio estado, fechas y responsable (responsible_id hacia users).

```sql
SELECT s.reservation_id, s.stage_order, s.name, s.status, s.start_date, s.end_date, u.name AS responsible
FROM stages s
LEFT JOIN users u ON u.id = s.responsible_id
WHERE s.reservation_id IN (4, 5)
ORDER BY s.reservation_id, s.stage_order;
```

| reservation_id | stage_order | name | status | start_date | end_date | responsible |
|---|---|---|---|---|---|---|
| 4 | 1 | Documentación | completed | 2026-10-20 09:00:00 | 2026-10-21 18:00:00 | Admin Viajes |
| 4 | 2 | En viaje | in_progress | 2026-11-22 08:00:00 | 2026-11-27 20:00:00 | Admin Viajes |
| 4 | 3 | Retorno y cierre | pending | 2026-11-28 08:00:00 | 2026-11-28 20:00:00 |  |
| 5 | 1 | Documentación | completed | 2026-07-01 09:00:00 | 2026-07-03 18:00:00 | Admin Viajes |
| 5 | 2 | En viaje | completed | 2026-08-05 08:00:00 | 2026-08-08 20:00:00 | Admin Viajes |
| 5 | 3 | Retorno y cierre | completed | 2026-08-09 08:00:00 | 2026-08-09 20:00:00 | Admin Viajes |

## 9. ¿Cuántas personas usaron el paquete 1 durante diciembre de 2026?

Se cuentan pasajeros de reservas no canceladas cuyo paquete se realiza dentro del período (fechas del paquete).

```sql
SELECT p.id, p.name, COUNT(pa.id) AS people
FROM packages p
JOIN reservations r ON r.package_id = p.id
JOIN passengers pa ON pa.reservation_id = r.id
WHERE p.id = 1
  AND r.status <> 'cancelled'
  AND p.start_date <= '2026-12-31' AND p.end_date >= '2026-12-01'
GROUP BY p.id, p.name;
```

| id | name | people |
|---|---|---|
| 1 | Cono Sur Clásico - Dic 2026 | 3 |

## 10. ¿Pueden recuperar el precio y el itinerario de una reserva anterior? (reserva 1)

Sí. La reserva guarda unit_price y total_price, y reservation_destinations guarda la copia del itinerario con nombre y precio de cada destino al momento de reservar.

```sql
SELECT r.id AS reservation, r.unit_price, r.total_price, rd.visit_order, rd.destination_name, rd.price
FROM reservations r
JOIN reservation_destinations rd ON rd.reservation_id = r.id
WHERE r.id = 1
ORDER BY rd.visit_order;
```

| reservation | unit_price | total_price | visit_order | destination_name | price |
|---|---|---|---|---|---|
| 1 | 100000.0 | 200000.0 | 1 | Cerro San Cristóbal | 25000.0 |
| 1 | 100000.0 | 200000.0 | 2 | Ruta del Vino Luján de Cuyo | 45000.0 |
| 1 | 100000.0 | 200000.0 | 3 | Barrio San Telmo | 30000.0 |

## Mini desafío: una salida con tres cupos (paquete 5)

| Solicitud | Pasajeros | Resultado | Cupos que quedan |
|---|---|---|---|
| Ana | 2 | Confirmada | 1 |
| Pedro | 2 | Rechazada: No hay cupos disponibles | 1 |
| Solicitud de 1 pasajero | 1 | Confirmada | 0 |

## Comprobación de historia: cambiar el precio del destino 3 y quitarlo del paquete 1

La reserva 1 antes y después del cambio es idéntica: **True**.
