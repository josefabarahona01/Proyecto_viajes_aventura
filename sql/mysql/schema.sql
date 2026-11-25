-- Viajes Aventura - Modelo físico v2 (MySQL 8.0.16 o superior, por los CHECK)
-- Crear antes la base y el usuario (ver README). Este script no contiene punto y coma dentro de textos.

CREATE TABLE IF NOT EXISTS users (
    id            INT NOT NULL AUTO_INCREMENT,
    name          VARCHAR(100) NOT NULL,
    email         VARCHAR(150) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role          VARCHAR(10)  NOT NULL,
    PRIMARY KEY (id),
    UNIQUE KEY uq_users_email (email),
    CONSTRAINT chk_users_name  CHECK (CHAR_LENGTH(TRIM(name)) > 0),
    CONSTRAINT chk_users_email CHECK (email = LOWER(email) AND INSTR(email, '@') > 1),
    CONSTRAINT chk_users_role  CHECK (role IN ('admin', 'customer'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS cities (
    id      INT NOT NULL AUTO_INCREMENT,
    name    VARCHAR(100) NOT NULL,
    country VARCHAR(60)  NOT NULL,
    PRIMARY KEY (id),
    UNIQUE KEY uq_cities_name_country (name, country),
    CONSTRAINT chk_cities_name    CHECK (CHAR_LENGTH(TRIM(name)) > 0),
    CONSTRAINT chk_cities_country CHECK (CHAR_LENGTH(TRIM(country)) > 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS destinations (
    id          INT NOT NULL AUTO_INCREMENT,
    city_id     INT NOT NULL,
    name        VARCHAR(100) NOT NULL,
    description VARCHAR(255) NULL,
    price       REAL NOT NULL,
    PRIMARY KEY (id),
    UNIQUE KEY uq_destinations_city_name (city_id, name),
    CONSTRAINT fk_destinations_city FOREIGN KEY (city_id) REFERENCES cities (id) ON DELETE RESTRICT,
    CONSTRAINT chk_destinations_name  CHECK (CHAR_LENGTH(TRIM(name)) > 0),
    CONSTRAINT chk_destinations_price CHECK (price >= 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS packages (
    id              INT NOT NULL AUTO_INCREMENT,
    name            VARCHAR(100) NOT NULL,
    description     VARCHAR(255) NULL,
    start_date      VARCHAR(10) NOT NULL,
    end_date        VARCHAR(10) NOT NULL,
    total_cost      REAL NOT NULL,
    available_slots INT NOT NULL,
    PRIMARY KEY (id),
    UNIQUE KEY uq_packages_name (name),
    CONSTRAINT chk_packages_name   CHECK (CHAR_LENGTH(TRIM(name)) > 0),
    CONSTRAINT chk_packages_start  CHECK (start_date REGEXP '^[0-9]{4}-[0-9]{2}-[0-9]{2}$'),
    CONSTRAINT chk_packages_end    CHECK (end_date REGEXP '^[0-9]{4}-[0-9]{2}-[0-9]{2}$'),
    CONSTRAINT chk_packages_dates  CHECK (end_date >= start_date),
    CONSTRAINT chk_packages_cost   CHECK (total_cost >= 0),
    CONSTRAINT chk_packages_slots  CHECK (available_slots >= 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS package_destinations (
    package_id     INT NOT NULL,
    destination_id INT NOT NULL,
    visit_order    INT NOT NULL,
    PRIMARY KEY (package_id, destination_id),
    UNIQUE KEY uq_pkgdest_order (package_id, visit_order),
    CONSTRAINT fk_pkgdest_package     FOREIGN KEY (package_id)     REFERENCES packages (id)     ON DELETE CASCADE,
    CONSTRAINT fk_pkgdest_destination FOREIGN KEY (destination_id) REFERENCES destinations (id) ON DELETE RESTRICT,
    CONSTRAINT chk_pkgdest_order CHECK (visit_order >= 1)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS reservations (
    id               INT NOT NULL AUTO_INCREMENT,
    user_id          INT NOT NULL,
    package_id       INT NOT NULL,
    reservation_date VARCHAR(10) NOT NULL,
    unit_price       REAL NOT NULL,
    total_price      REAL NOT NULL,
    status           VARCHAR(20) NOT NULL DEFAULT 'pending',
    PRIMARY KEY (id),
    CONSTRAINT fk_reservations_user    FOREIGN KEY (user_id)    REFERENCES users (id)    ON DELETE RESTRICT,
    CONSTRAINT fk_reservations_package FOREIGN KEY (package_id) REFERENCES packages (id) ON DELETE RESTRICT,
    CONSTRAINT chk_reservations_date   CHECK (reservation_date REGEXP '^[0-9]{4}-[0-9]{2}-[0-9]{2}$'),
    CONSTRAINT chk_reservations_unit   CHECK (unit_price >= 0),
    CONSTRAINT chk_reservations_total  CHECK (total_price >= 0),
    CONSTRAINT chk_reservations_status CHECK (status IN ('pending', 'traveling', 'finished', 'cancelled'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS passengers (
    id              INT NOT NULL AUTO_INCREMENT,
    reservation_id  INT NOT NULL,
    full_name       VARCHAR(100) NOT NULL,
    document_number VARCHAR(20)  NOT NULL,
    PRIMARY KEY (id),
    UNIQUE KEY uq_passengers_document (reservation_id, document_number),
    CONSTRAINT fk_passengers_reservation FOREIGN KEY (reservation_id) REFERENCES reservations (id) ON DELETE CASCADE,
    CONSTRAINT chk_passengers_name CHECK (CHAR_LENGTH(TRIM(full_name)) > 0),
    CONSTRAINT chk_passengers_doc  CHECK (CHAR_LENGTH(TRIM(document_number)) > 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS reservation_destinations (
    reservation_id   INT NOT NULL,
    visit_order      INT NOT NULL,
    destination_id   INT NOT NULL,
    destination_name VARCHAR(100) NOT NULL,
    price            REAL NOT NULL,
    PRIMARY KEY (reservation_id, visit_order),
    CONSTRAINT fk_resdest_reservation FOREIGN KEY (reservation_id) REFERENCES reservations (id) ON DELETE CASCADE,
    CONSTRAINT fk_resdest_destination FOREIGN KEY (destination_id) REFERENCES destinations (id) ON DELETE RESTRICT,
    CONSTRAINT chk_resdest_order CHECK (visit_order >= 1),
    CONSTRAINT chk_resdest_price CHECK (price >= 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS stages (
    id             INT NOT NULL AUTO_INCREMENT,
    reservation_id INT NOT NULL,
    stage_order    INT NOT NULL,
    name           VARCHAR(100) NOT NULL,
    status         VARCHAR(20) NOT NULL,
    start_date     DATETIME NOT NULL,
    end_date       DATETIME NOT NULL,
    responsible_id INT NULL,
    PRIMARY KEY (id),
    UNIQUE KEY uq_stages_order (reservation_id, stage_order),
    CONSTRAINT fk_stages_reservation FOREIGN KEY (reservation_id) REFERENCES reservations (id) ON DELETE CASCADE,
    CONSTRAINT fk_stages_responsible FOREIGN KEY (responsible_id) REFERENCES users (id) ON DELETE RESTRICT,
    CONSTRAINT chk_stages_order  CHECK (stage_order >= 1),
    CONSTRAINT chk_stages_name   CHECK (CHAR_LENGTH(TRIM(name)) > 0),
    CONSTRAINT chk_stages_status CHECK (status IN ('pending', 'in_progress', 'completed')),
    CONSTRAINT chk_stages_dates  CHECK (end_date >= start_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
