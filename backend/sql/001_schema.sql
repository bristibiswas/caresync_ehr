-- CareSync EHR: initial schema (roles, users, doctors, patients, appointments)
-- Run once on an EMPTY database.

CREATE TABLE roles (
    id    SMALLINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name  VARCHAR(30) NOT NULL UNIQUE
);

INSERT INTO roles (name) VALUES
    ('admin'), ('doctor'), ('receptionist'), ('patient');

CREATE TABLE users (
    id             BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    email          VARCHAR(255) NOT NULL UNIQUE,
    password_hash  VARCHAR(255) NOT NULL,
    role_id        SMALLINT NOT NULL REFERENCES roles(id),
    is_active      BOOLEAN NOT NULL DEFAULT TRUE,
    created_at     TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE doctors (
    id              BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id         BIGINT NOT NULL UNIQUE REFERENCES users(id),
    first_name      VARCHAR(80) NOT NULL,
    last_name       VARCHAR(80) NOT NULL,
    specialization  VARCHAR(100) NOT NULL,
    license_number  VARCHAR(50) NOT NULL UNIQUE,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE patients (
    id             BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    mrn            VARCHAR(20) NOT NULL UNIQUE,
    user_id        BIGINT UNIQUE REFERENCES users(id),
    first_name     VARCHAR(80) NOT NULL,
    last_name      VARCHAR(80) NOT NULL,
    date_of_birth  DATE NOT NULL CHECK (date_of_birth <= CURRENT_DATE),
    gender         VARCHAR(10) NOT NULL CHECK (gender IN ('male', 'female', 'other')),
    phone          VARCHAR(20),
    email          VARCHAR(255),
    address        TEXT,
    created_at     TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE appointments (
    id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    patient_id  BIGINT NOT NULL REFERENCES patients(id),
    doctor_id   BIGINT NOT NULL REFERENCES doctors(id),
    start_time  TIMESTAMPTZ NOT NULL,
    end_time    TIMESTAMPTZ NOT NULL,
    status      VARCHAR(20) NOT NULL DEFAULT 'scheduled'
                CHECK (status IN ('scheduled','checked_in','completed','cancelled','no_show')),
    reason      TEXT,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
    CHECK (end_time > start_time)
);

-- Double-booking guard: one active appointment per doctor per start time.
-- Cancelled appointments don't block the slot ("partial" index).
CREATE UNIQUE INDEX uq_doctor_active_slot
    ON appointments (doctor_id, start_time)
    WHERE status <> 'cancelled';

CREATE INDEX idx_appointments_patient ON appointments (patient_id);
CREATE INDEX idx_patients_last_name ON patients (last_name);