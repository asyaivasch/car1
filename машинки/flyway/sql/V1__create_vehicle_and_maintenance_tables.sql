CREATE TABLE cars (
    id BIGSERIAL PRIMARY KEY,
    make VARCHAR(80) NOT NULL,
    model VARCHAR(80) NOT NULL,
    year SMALLINT CHECK (year IS NULL OR year BETWEEN 1950 AND 2100),
    vin VARCHAR(17) UNIQUE,
    mileage INTEGER NOT NULL DEFAULT 0 CHECK (mileage >= 0),
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE maintenance_records (
    id BIGSERIAL PRIMARY KEY,
    car_id BIGINT NOT NULL REFERENCES cars(id) ON DELETE CASCADE,
    maintenance_date DATE NOT NULL,
    mileage INTEGER NOT NULL CHECK (mileage >= 0),
    work_type VARCHAR(120) NOT NULL,
    description TEXT
);

CREATE INDEX idx_maintenance_car_date
    ON maintenance_records(car_id, maintenance_date DESC);
