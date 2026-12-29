# CareSync EHR

A full-stack Electronic Health Record (EHR) and clinic management system built as a portfolio project. It covers patient registration, appointment scheduling, clinical consultations with diagnoses and prescriptions, and an admin audit trail, with role-based access for admins, receptionists and doctors.

> **All data is synthetic.** This project is for learning and demonstration. It is not certified for real patient data.

## Features

- **Authentication and RBAC:** JWT access tokens (15 min), rotating refresh tokens, three roles (admin, receptionist, doctor)
- **Patients:** registration, search, pagination, server-generated MRN
- **Appointments:** 30-minute slots, double-booking prevented at the database level, status workflow (scheduled, checked in, completed, cancelled, no show)
- **Clinical records:** consultations, diagnoses, multi-item prescriptions, patient history
- **Audit log:** every access to patient data is recorded (who, what, when, from where) without storing the data itself
- **Role dashboards:** receptionist (register, book, check in), doctor (today's queue, consultations), admin (appointments overview, doctor management, audit viewer)

## Tech stack

| Layer          | Technology                                                           |
| -------------- | -------------------------------------------------------------------- |
| Frontend       | React 19, Vite, React Router, TanStack Query, React Hook Form, Axios |
| Backend        | Python, FastAPI, SQLAlchemy 2.0, Alembic, Pydantic v2                |
| Database       | PostgreSQL 17                                                        |
| Auth           | JWT (PyJWT), Argon2 password hashing, hashed refresh tokens          |
| Infrastructure | Docker, Docker Compose, nginx                                        |
| Testing        | pytest (30 integration tests against a separate database)            |

## Architecture

A modular monolith. Each backend module has its own router, service and models, so modules can be split into services later if needed.

```
Browser -> nginx (React build, :3000)
              |  /api/*  -> FastAPI (:8000) -> PostgreSQL (:5432)
```

nginx serves the React build and forwards `/api/` to the backend, so the browser talks to one origin and no CORS configuration is needed in production.

```
backend/app/
  core/        config, database, security, exceptions
  modules/     auth, patients, doctors, appointments, clinical, pharmacy, audit
backend/migrations/   Alembic migrations
backend/tests/        pytest suite
frontend/src/
  api/  auth/  components/  pages/  routes/
```

## Quick start (Docker)

Requirements: Docker Desktop.

```bash
git clone https://github.com/bristibiswas/caresync_ehr.git
cd caresync_ehr
cp .env.example .env        # Windows PowerShell: Copy-Item .env.example .env
```

Edit `.env`: set a database password and generate a JWT secret:

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Start everything and create the first users:

```bash
docker compose up -d --build
docker compose exec backend python -m scripts.create_admin
docker compose exec backend python -m scripts.seed_medicines
```

| Service            | URL                        |
| ------------------ | -------------------------- |
| App                | http://localhost:3000      |
| API docs (Swagger) | http://localhost:8000/docs |

Log in as the admin, create a doctor under **Doctors**, then create receptionist accounts with `scripts/create_user.py`.

## Roles and permissions

| Area                               | Admin | Receptionist | Doctor            |
| ---------------------------------- | ----- | ------------ | ----------------- |
| Patients: create / update          | yes   | yes          | no                |
| Patients: read                     | yes   | yes          | yes               |
| Doctors: create                    | yes   | no           | no                |
| Appointments: book                 | yes   | yes          | no                |
| Appointments: view / change status | yes   | yes          | yes               |
| Consultations: write               | no    | no           | own patients only |
| Consultations: read                | yes   | no           | yes               |
| Medicines: create                  | yes   | no           | no                |
| Audit log                          | yes   | no           | no                |

## Design decisions

- **Double booking is prevented by the database**, not just application code: a partial unique index on `(doctor_id, start_time)` where the status is not `cancelled`. Concurrent requests can't both succeed, and the API returns `409`.
- **Refresh tokens are stored only as SHA-256 hashes** and rotated on every use. Reusing an old token revokes all of that user's sessions, which limits the damage of a stolen token.
- **The audit log stores no PHI.** It records the action, entity and user, never search text or changed values.
- **MRNs come from a PostgreSQL sequence**, so they are unique and gap-tolerant under concurrency.
- **Schema changes go through Alembic migrations**, which run automatically when the backend container starts.

## Running the tests

The tests need the database container running (`docker compose up -d db`). They use a separate `caresync_test` database and never touch your development data.

```bash
python -m venv .venv
.venv\Scripts\activate            # macOS/Linux: source .venv/bin/activate
pip install -r requirements-dev.txt
cd backend
python -m pytest -q
```

## Local development without Docker

```bash
docker compose up -d db                              # database only, on port 5433
cd backend && python -m uvicorn app.main:app --reload   # API on :8000
cd frontend && npm install && npm run dev               # UI on :5173
```

## Roadmap

- Patient portal (a fourth role with read-only access to their own records)
- Lab tests, billing and pharmacy inventory modules
- Appointment reminders (background jobs)
- Role-scoped analytics dashboard
- httpOnly-cookie refresh tokens and rate limiting on login

## Screenshots

<!-- Add 3-4 images to docs/screenshots/ and link them here -->
