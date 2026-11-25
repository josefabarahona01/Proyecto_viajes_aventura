-- Consultas de validación del modelo físico v2 (se ejecutan sobre sql/seed.sql)

-- 1. ¿Qué paquetes usan un destino que deja de ofrecerse? (destino 3: Ruta del Vino)
SELECT p.id, p.name, p.start_date
FROM package_destinations pd
JOIN packages p ON p.id = pd.package_id
WHERE pd.destination_id = 3
ORDER BY p.start_date;

-- 2. ¿Qué destinos incluye el paquete 1 y en qué orden se visitan?
SELECT pd.visit_order, d.name AS destination, c.name AS city, c.country
FROM package_destinations pd
JOIN destinations d ON d.id = pd.destination_id
JOIN cities c ON c.id = d.city_id
WHERE pd.package_id = 1
ORDER BY pd.visit_order;

-- 3. ¿El mismo paquete tiene cupos independientes para distintas fechas?
SELECT id, name, start_date, end_date, total_cost, available_slots
FROM packages
WHERE id IN (1, 2)
ORDER BY start_date;

-- 4. ¿Quién realizó la reserva y qué personas viajarán? (reservas 1 y 3)
SELECT r.id AS reservation, u.name AS booked_by, pa.full_name AS passenger, pa.document_number
FROM reservations r
JOIN users u ON u.id = r.user_id
JOIN passengers pa ON pa.reservation_id = r.id
WHERE r.id IN (1, 3)
ORDER BY r.id, pa.id;

-- 5. ¿Cómo calculan los cupos disponibles antes de confirmar? (paquete 5, 3 cupos)
SELECT id, name, available_slots
FROM packages
WHERE id = 5;

-- 6. ¿Cuántos pasajeros están pendientes, viajando o con viaje finalizado?
SELECT r.status, COUNT(pa.id) AS passengers
FROM reservations r
JOIN passengers pa ON pa.reservation_id = r.id
WHERE r.status <> 'cancelled'
GROUP BY r.status
ORDER BY r.status;

-- 7. ¿Qué etapas completó una persona y cuál está cursando? (Pedro Soto, documento 20000001-1)
SELECT r.id AS reservation, s.stage_order, s.name AS stage, s.status
FROM passengers pa
JOIN reservations r ON r.id = pa.reservation_id
JOIN stages s ON s.reservation_id = r.id
WHERE pa.document_number = '20000001-1'
ORDER BY r.id, s.stage_order;

-- 8. ¿Cada reserva conserva avances, fechas y responsables propios? (reservas 4 y 5)
SELECT s.reservation_id, s.stage_order, s.name, s.status, s.start_date, s.end_date, u.name AS responsible
FROM stages s
LEFT JOIN users u ON u.id = s.responsible_id
WHERE s.reservation_id IN (4, 5)
ORDER BY s.reservation_id, s.stage_order;

-- 9. ¿Cuántas personas usaron el paquete 1 durante diciembre de 2026?
SELECT p.id, p.name, COUNT(pa.id) AS people
FROM packages p
JOIN reservations r ON r.package_id = p.id
JOIN passengers pa ON pa.reservation_id = r.id
WHERE p.id = 1
  AND r.status <> 'cancelled'
  AND p.start_date <= '2026-12-31' AND p.end_date >= '2026-12-01'
GROUP BY p.id, p.name;

-- 10. ¿Pueden recuperar el precio y el itinerario de una reserva anterior? (reserva 1)
SELECT r.id AS reservation, r.unit_price, r.total_price, rd.visit_order, rd.destination_name, rd.price
FROM reservations r
JOIN reservation_destinations rd ON rd.reservation_id = r.id
WHERE r.id = 1
ORDER BY rd.visit_order;
