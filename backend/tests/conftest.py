import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

# Point the app at a separate test database BEFORE any app module is imported.
os.environ["POSTGRES_DB"] = "caresync_test"

import psycopg  # noqa: E402
from alembic import command  # noqa: E402
from alembic.config import Config  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import select, text  # noqa: E402

from app.core.config import settings  # noqa: E402
from app.core.database import SessionLocal, engine  # noqa: E402
from app.core.security import hash_password  # noqa: E402
from app.main import app  # noqa: E402
from app.modules.auth.models import Role, User  # noqa: E402

BACKEND = Path(__file__).resolve().parents[1]
PASSWORD = "Passw0rd!"
API = "/api/v1"
TABLES = (
    "refresh_tokens, audit_logs, prescription_items, prescriptions, diagnoses, "
    "encounters, appointments, patients, doctors, users, medicines"
)

PATIENT = {
    "first_name": "Divya",
    "last_name": "Nair",
    "date_of_birth": "1990-05-12",
    "gender": "female",
    "phone": "9000000010",
    "email": "divya.nair@example.com",
}


def _create_test_database() -> None:
    conn = psycopg.connect(
        host=settings.postgres_host,
        port=settings.postgres_port,
        user=settings.postgres_user,
        password=settings.postgres_password,
        dbname="postgres",
        autocommit=True,
    )
    with conn:
        exists = conn.execute(
            "SELECT 1 FROM pg_database WHERE datname = %s", (settings.postgres_db,)
        ).fetchone()
        if not exists:
            conn.execute(f'CREATE DATABASE "{settings.postgres_db}"')


@pytest.fixture(scope="session", autouse=True)
def _database():
    # Safety: never run destructive test setup against the real database.
    assert settings.postgres_db == "caresync_test"
    _create_test_database()
    with engine.begin() as conn:
        conn.execute(text("DROP SCHEMA public CASCADE"))
        conn.execute(text("CREATE SCHEMA public"))
    cfg = Config(str(BACKEND / "alembic.ini"))
    cfg.set_main_option("script_location", str(BACKEND / "migrations"))
    command.upgrade(cfg, "head")  # builds the schema, MRN sequence and roles
    yield
    engine.dispose()


@pytest.fixture(autouse=True)
def _clean():
    yield
    with engine.begin() as conn:
        conn.execute(text(f"TRUNCATE {TABLES} RESTART IDENTITY CASCADE"))
        conn.execute(text("ALTER SEQUENCE patient_mrn_seq RESTART WITH 1001"))


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


# ---------- helpers ----------


def make_user(email: str, role: str) -> None:
    with SessionLocal() as db:
        role_row = db.scalar(select(Role).where(Role.name == role))
        db.add(User(email=email, password_hash=hash_password(PASSWORD), role_id=role_row.id))
        db.commit()


def login(client: TestClient, email: str) -> dict:
    response = client.post(f"{API}/auth/login", data={"username": email, "password": PASSWORD})
    assert response.status_code == 200, response.text
    return response.json()


def auth(client: TestClient, email: str) -> dict:
    return {"Authorization": f"Bearer {login(client, email)['access_token']}"}


def future_slot(days: int = 30, hour: int = 10, minute: int = 0) -> str:
    moment = datetime.now(timezone.utc) + timedelta(days=days)
    return moment.replace(hour=hour, minute=minute, second=0, microsecond=0).isoformat()


def create_doctor(client: TestClient, admin_headers: dict, number: int) -> dict:
    email = f"doctor{number}@example.com"
    response = client.post(
        f"{API}/doctors",
        headers=admin_headers,
        json={
            "email": email,
            "password": PASSWORD,
            "first_name": "Rohan",
            "last_name": f"Mehta{number}",
            "specialization": "Cardiology",
            "license_number": f"LIC-{number}000",
        },
    )
    assert response.status_code == 201, response.text
    return {"id": response.json()["id"], "headers": auth(client, email)}


# ---------- fixtures ----------


@pytest.fixture
def admin_headers(client):
    make_user("admin@test.local", "admin")
    return auth(client, "admin@test.local")


@pytest.fixture
def receptionist_headers(client):
    make_user("desk@test.local", "receptionist")
    return auth(client, "desk@test.local")


@pytest.fixture
def doctor(client, admin_headers):
    return create_doctor(client, admin_headers, 1)


@pytest.fixture
def other_doctor(client, admin_headers):
    return create_doctor(client, admin_headers, 2)


@pytest.fixture
def patient(client, receptionist_headers):
    response = client.post(f"{API}/patients", headers=receptionist_headers, json=PATIENT)
    assert response.status_code == 201, response.text
    return response.json()