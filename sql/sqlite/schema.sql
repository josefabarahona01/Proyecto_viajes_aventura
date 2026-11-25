-- Viajes Aventura - Modelo físico v2 (SQLite)
-- Las claves foráneas se activan en la conexión: PRAGMA foreign_keys = ON.

CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    name          VARCHAR(100) NOT NULL CHECK (length(trim(name)) > 0 AND length(name) <= 100),
    email         VARCHAR(150) NOT NULL UNIQUE CHECK (length(email) <= 150 AND email = lower(email) AND instr(email, '@') > 1),
    password_hash VARCHAR(255) NOT NULL CHECK (length(password_hash) > 0 AND length(password_hash) <= 255),
    role          VARCHAR(10)  NOT NULL CHECK (role IN ('admin', 'customer'))
);

CREATE TABLE IF NOT EXISTS cities (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    name    VARCHAR(100) NOT NULL CHECK (length(trim(name)) > 0 AND length(name) <= 100),
    country VARCHAR(60)  NOT NULL CHECK (length(trim(country)) > 0 AND length(country) <= 60),
    UNIQUE (name, country)
);

CREATE TABLE IF NOT EXISTS destinations (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    city_id     INTEGER NOT NULL,
    name        VARCHAR(100) NOT NULL CHECK (length(trim(name)) > 0 AND length(name) <= 100),
    description VARCHAR(255) NULL CHECK (description IS NULL OR length(description) <= 255),
    price       REAL NOT NULL CHECK (price >= 0),
    UNIQUE (city_id, name),
    FOREIGN KEY (city_id) REFERENCES cities (id) ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS packages (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    name            VARCHAR(100) NOT NULL UNIQUE CHECK (length(trim(name)) > 0 AND length(name) <= 100),
    description     VARCHAR(255) NULL CHECK (description IS NULL OR length(description) <= 255),
    start_date      VARCHAR(10) NOT NULL CHECK (date(start_date) IS NOT NULL AND date(start_date) = start_date),
    end_date        VARCHAR(10) NOT NULL CHECK (date(end_date) IS NOT NULL AND date(end_date) = end_date),
    total_cost      REAL NOT NULL CHECK (total_cost >= 0),
    available_slots INTEGER NOT NULL CHECK (available_slots >= 0),
    CHECK (end_date >= start_date)
);

-- Tabla nueva en v2: un paquete incluye 1..N destinos en un orden de visita.
CREATE TABLE IF NOT EXISTS package_destinations (
    package_id     INTEGER NOT NULL,
    destination_id INTEGER NOT NULL,
    visit_order    INTEGER NOT NULL CHECK (visit_order >= 1),
    PRIMARY KEY (package_id, destination_id),
    UNIQUE (package_id, visit_order),
    FOREIGN KEY (package_id)     REFERENCES packages (id)     ON DELETE CASCADE,
    FOREIGN KEY (destination_id) REFERENCES destinations (id) ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS reservations (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id          INTEGER NOT NULL,
    package_id       INTEGER NOT NULL,
    reservation_date VARCHAR(10) NOT NULL CHECK (date(reservation_date) IS NOT NULL AND date(reservation_date) = reservation_date),
    unit_price       REAL NOT NULL CHECK (unit_price >= 0),   -- precio por persona contratado (copia de packages.total_cost)
    total_price      REAL NOT NULL CHECK (total_price >= 0),  -- unit_price x cantidad de pasajeros
    status           VARCHAR(20) NOT NULL DEFAULT 'pending'
                     CHECK (status IN ('pending', 'traveling', 'finished', 'cancelled')),
    FOREIGN KEY (user_id)    REFERENCES users (id)    ON DELETE RESTRICT,
    FOREIGN KEY (package_id) REFERENCES packages (id) ON DELETE RESTRICT
);

-- Pasajeros de cada reserva. Cantidad de pasajeros = COUNT(passengers) de la reserva.
CREATE TABLE IF NOT EXISTS passengers (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    reservation_id  INTEGER NOT NULL,
    full_name       VARCHAR(100) NOT NULL CHECK (length(trim(full_name)) > 0 AND length(full_name) <= 100),
    document_number VARCHAR(20)  NOT NULL CHECK (length(trim(document_number)) > 0 AND length(document_number) <= 20),
    UNIQUE (reservation_id, document_number),
    FOREIGN KEY (reservation_id) REFERENCES reservations (id) ON DELETE CASCADE
);

-- Copia del itinerario contratado: el paquete puede cambiar despues, la reserva no.
CREATE TABLE IF NOT EXISTS reservation_destinations (
    reservation_id   INTEGER NOT NULL,
    visit_order      INTEGER NOT NULL CHECK (visit_order >= 1),
    destination_id   INTEGER NOT NULL,
    destination_name VARCHAR(100) NOT NULL,
    price            REAL NOT NULL CHECK (price >= 0),
    PRIMARY KEY (reservation_id, visit_order),
    FOREIGN KEY (reservation_id) REFERENCES reservations (id) ON DELETE CASCADE,
    FOREIGN KEY (destination_id) REFERENCES destinations (id) ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS stages (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    reservation_id INTEGER NOT NULL,
    stage_order    INTEGER NOT NULL CHECK (stage_order >= 1),
    name           VARCHAR(100) NOT NULL CHECK (length(trim(name)) > 0 AND length(name) <= 100),
    status         VARCHAR(20) NOT NULL CHECK (status IN ('pending', 'in_progress', 'completed')),
    start_date     DATETIME NOT NULL,
    end_date       DATETIME NOT NULL,
    responsible_id INTEGER NULL,  -- admin que registro el avance
    UNIQUE (reservation_id, stage_order),
    CHECK (end_date >= start_date),
    FOREIGN KEY (reservation_id) REFERENCES reservations (id) ON DELETE CASCADE,
    FOREIGN KEY (responsible_id) REFERENCES users (id) ON DELETE RESTRICT
);

CREATE INDEX IF NOT EXISTS idx_destinations_city        ON destinations (city_id);
CREATE INDEX IF NOT EXISTS idx_pkgdest_destination      ON package_destinations (destination_id);
CREATE INDEX IF NOT EXISTS idx_reservations_user        ON reservations (user_id);
CREATE INDEX IF NOT EXISTS idx_reservations_package     ON reservations (package_id);
CREATE INDEX IF NOT EXISTS idx_passengers_reservation   ON passengers (reservation_id);
CREATE INDEX IF NOT EXISTS idx_stages_reservation       ON stages (reservation_id);
