-- Datos de ejemplo FICTICIOS (compatible con SQLite y MySQL).
-- Los valores de password_hash NO son hashes reales: son marcadores. El hash real llega en el Hito 2.

INSERT INTO users (id, name, email, password_hash, role) VALUES
 (1, 'Admin Viajes',  'admin@viajesaventura.test', 'MARCADOR-no-es-un-hash-admin', 'admin'),
 (2, 'Ana Pérez',     'ana@correo.test',           'MARCADOR-no-es-un-hash-ana',   'customer'),
 (3, 'Pedro Soto',    'pedro@correo.test',         'MARCADOR-no-es-un-hash-pedro', 'customer'),
 (4, 'Luis Rojas',    'luis@correo.test',          'MARCADOR-no-es-un-hash-luis',  'customer');

INSERT INTO cities (id, name, country) VALUES
 (1, 'Santiago',     'Chile'),
 (2, 'Buenos Aires', 'Argentina'),
 (3, 'Mendoza',      'Argentina');

INSERT INTO destinations (id, city_id, name, description, price) VALUES
 (1, 1, 'Cerro San Cristóbal',            'Mirador y parque urbano',        25000),
 (2, 2, 'Barrio San Telmo',               'Recorrido histórico y feria',    30000),
 (3, 3, 'Ruta del Vino Luján de Cuyo',    'Visita a bodegas con degustación', 45000),
 (4, 3, 'Parque Provincial Aconcagua',    'Caminata de media jornada',      35000);

-- Paquetes (cupos ya descontados por las reservas de abajo)
INSERT INTO packages (id, name, description, start_date, end_date, total_cost, available_slots) VALUES
 (1, 'Cono Sur Clásico - Dic 2026', 'Santiago, Mendoza y Buenos Aires', '2026-12-10', '2026-12-17', 100000, 17),
 (2, 'Cono Sur Clásico - Ene 2027', 'Mismo recorrido, otra fecha',      '2027-01-14', '2027-01-21', 100000, 18),
 (3, 'Cuyo Express - Nov 2026',     'Mendoza y Aconcagua',              '2026-11-22', '2026-11-28',  80000,  8),
 (4, 'Santiago Express - Ago 2026', 'Santiago y Buenos Aires',          '2026-08-05', '2026-08-09',  55000,  9),
 (5, 'Andes y Vinos - Feb 2027',    'Salida pequeña de 3 cupos',        '2027-02-04', '2027-02-08',  70000,  3);

INSERT INTO package_destinations (package_id, destination_id, visit_order) VALUES
 (1, 1, 1), (1, 3, 2), (1, 2, 3),
 (2, 1, 1), (2, 3, 2), (2, 2, 3),
 (3, 3, 1), (3, 4, 2),
 (4, 1, 1), (4, 2, 2),
 (5, 1, 1), (5, 3, 2);

INSERT INTO reservations (id, user_id, package_id, reservation_date, unit_price, total_price, status) VALUES
 (1, 2, 1, '2026-11-02', 100000, 200000, 'pending'),
 (2, 4, 1, '2026-11-05', 100000, 100000, 'pending'),
 (3, 3, 2, '2026-11-10', 100000, 200000, 'pending'),
 (4, 3, 3, '2026-10-20',  80000, 160000, 'traveling'),
 (5, 2, 4, '2026-07-01',  55000,  55000, 'finished');

INSERT INTO passengers (id, reservation_id, full_name, document_number) VALUES
 (1, 1, 'Ana Pérez',   '10000001-1'),
 (2, 1, 'Marta Pérez', '10000002-2'),
 (3, 2, 'Luis Rojas',  '10000003-3'),
 (4, 3, 'Pedro Soto',  '20000001-1'),
 (5, 3, 'Carla Soto',  '20000002-2'),
 (6, 4, 'Pedro Soto',  '20000001-1'),
 (7, 4, 'Carla Soto',  '20000002-2'),
 (8, 5, 'Ana Pérez',   '10000001-1');

-- Copia del itinerario y precios contratados
INSERT INTO reservation_destinations (reservation_id, visit_order, destination_id, destination_name, price) VALUES
 (1, 1, 1, 'Cerro San Cristóbal', 25000), (1, 2, 3, 'Ruta del Vino Luján de Cuyo', 45000), (1, 3, 2, 'Barrio San Telmo', 30000),
 (2, 1, 1, 'Cerro San Cristóbal', 25000), (2, 2, 3, 'Ruta del Vino Luján de Cuyo', 45000), (2, 3, 2, 'Barrio San Telmo', 30000),
 (3, 1, 1, 'Cerro San Cristóbal', 25000), (3, 2, 3, 'Ruta del Vino Luján de Cuyo', 45000), (3, 3, 2, 'Barrio San Telmo', 30000),
 (4, 1, 3, 'Ruta del Vino Luján de Cuyo', 45000), (4, 2, 4, 'Parque Provincial Aconcagua', 35000),
 (5, 1, 1, 'Cerro San Cristóbal', 25000), (5, 2, 2, 'Barrio San Telmo', 30000);

INSERT INTO stages (id, reservation_id, stage_order, name, status, start_date, end_date, responsible_id) VALUES
 (1,  1, 1, 'Documentación',    'completed',   '2026-11-02 09:00:00', '2026-11-04 18:00:00', 1),
 (2,  1, 2, 'En viaje',         'pending',     '2026-12-10 08:00:00', '2026-12-16 20:00:00', NULL),
 (3,  1, 3, 'Retorno y cierre', 'pending',     '2026-12-17 08:00:00', '2026-12-17 20:00:00', NULL),
 (4,  2, 1, 'Documentación',    'pending',     '2026-11-05 09:00:00', '2026-11-08 18:00:00', NULL),
 (5,  2, 2, 'En viaje',         'pending',     '2026-12-10 08:00:00', '2026-12-16 20:00:00', NULL),
 (6,  2, 3, 'Retorno y cierre', 'pending',     '2026-12-17 08:00:00', '2026-12-17 20:00:00', NULL),
 (7,  3, 1, 'Documentación',    'pending',     '2026-11-10 09:00:00', '2026-11-12 18:00:00', NULL),
 (8,  3, 2, 'En viaje',         'pending',     '2027-01-14 08:00:00', '2027-01-20 20:00:00', NULL),
 (9,  3, 3, 'Retorno y cierre', 'pending',     '2027-01-21 08:00:00', '2027-01-21 20:00:00', NULL),
 (10, 4, 1, 'Documentación',    'completed',   '2026-10-20 09:00:00', '2026-10-21 18:00:00', 1),
 (11, 4, 2, 'En viaje',         'in_progress', '2026-11-22 08:00:00', '2026-11-27 20:00:00', 1),
 (12, 4, 3, 'Retorno y cierre', 'pending',     '2026-11-28 08:00:00', '2026-11-28 20:00:00', NULL),
 (13, 5, 1, 'Documentación',    'completed',   '2026-07-01 09:00:00', '2026-07-03 18:00:00', 1),
 (14, 5, 2, 'En viaje',         'completed',   '2026-08-05 08:00:00', '2026-08-08 20:00:00', 1),
 (15, 5, 3, 'Retorno y cierre', 'completed',   '2026-08-09 08:00:00', '2026-08-09 20:00:00', 1);
