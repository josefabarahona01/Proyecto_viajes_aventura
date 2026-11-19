-- Viajes Aventura - physical model v1 (SQLite)
-- Convention: SQL in English, user messages in Spanish.
-- IMPORTANT: SQLite does not enforce foreign keys by default.
-- Every connection must run: PRAGMA foreign_keys = ON (done in connection.py).
-- Dates are stored as text YYYY-MM-DD (VARCHAR(10)) and validated with date().
-- Numeric columns also check typeof() because SQLite would otherwise accept text there.
-- The script is idempotent: it can be executed many times without errors.

CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    name          VARCHAR(100) NOT NULL
                  CHECK (length(trim(name)) BETWEEN 1 AND 100),
    email         VARCHAR(150) NOT NULL UNIQUE
                  CHECK (length(email) BETWEEN 3 AND 150 AND email = lower(email)),
    password_hash VARCHAR(255) NOT NULL
                  CHECK (length(password_hash) BETWEEN 1 AND 255),
    role          VARCHAR(10)  NOT NULL DEFAULT 'customer'
                  CHECK (role IN ('customer', 'admin'))
);

CREATE TABLE IF NOT EXISTS cities (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    name    VARCHAR(100) NOT NULL
            CHECK (length(trim(name)) BETWEEN 1 AND 100),
    country VARCHAR(60) NOT NULL
            CHECK (length(trim(country)) BETWEEN 1 AND 60),
    UNIQUE (name, country)
);

CREATE TABLE IF NOT EXISTS destinations (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    city_id     INTEGER NOT NULL
                REFERENCES cities (id) ON DELETE RESTRICT,
    name        VARCHAR(100) NOT NULL
                CHECK (length(trim(name)) BETWEEN 1 AND 100),
    description VARCHAR(255)
                CHECK (description IS NULL OR length(description) <= 255),
    price       REAL NOT NULL
                CHECK (typeof(price) IN ('real', 'integer') AND price >= 0),
    UNIQUE (city_id, name)
);

CREATE TABLE IF NOT EXISTS packages (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    name            VARCHAR(100) NOT NULL UNIQUE
                    CHECK (length(trim(name)) BETWEEN 1 AND 100),
    description     VARCHAR(255)
                    CHECK (description IS NULL OR length(description) <= 255),
    start_date      VARCHAR(10) NOT NULL
                    CHECK (date(start_date) IS NOT NULL AND date(start_date) = start_date),
    end_date        VARCHAR(10) NOT NULL
                    CHECK (date(end_date) IS NOT NULL AND date(end_date) = end_date),
    total_cost      REAL NOT NULL
                    CHECK (typeof(total_cost) IN ('real', 'integer') AND total_cost >= 0),
    available_slots INTEGER NOT NULL
                    CHECK (typeof(available_slots) = 'integer' AND available_slots >= 0),
    CHECK (end_date >= start_date)
);

CREATE TABLE IF NOT EXISTS package_destinations (
    package_id     INTEGER NOT NULL
                   REFERENCES packages (id) ON DELETE CASCADE,
    destination_id INTEGER NOT NULL
                   REFERENCES destinations (id) ON DELETE RESTRICT,
    PRIMARY KEY (package_id, destination_id)
);

CREATE TABLE IF NOT EXISTS reservations (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id          INTEGER NOT NULL
                     REFERENCES users (id) ON DELETE RESTRICT,
    package_id       INTEGER NOT NULL
                     REFERENCES packages (id) ON DELETE RESTRICT,
    reservation_date VARCHAR(10) NOT NULL
                     CHECK (date(reservation_date) IS NOT NULL
                            AND date(reservation_date) = reservation_date)
);

-- Indexes for foreign keys used in joins and in RESTRICT checks.
CREATE INDEX IF NOT EXISTS idx_destinations_city
    ON destinations (city_id);
CREATE INDEX IF NOT EXISTS idx_package_destinations_destination
    ON package_destinations (destination_id);
CREATE INDEX IF NOT EXISTS idx_reservations_user
    ON reservations (user_id);
CREATE INDEX IF NOT EXISTS idx_reservations_package
    ON reservations (package_id);
