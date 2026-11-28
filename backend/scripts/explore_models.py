from sqlalchemy import select

import app.core.model_registry  # noqa: F401  (registers all models)
from app.core.database import SessionLocal
from app.modules.appointments.models import Appointment
from app.modules.patients.models import Patient

with SessionLocal() as db:
    print("--- Patients and their appointment counts ---")
    patients = db.scalars(select(Patient).order_by(Patient.last_name)).all()
    for p in patients:
        print(p.mrn, p.first_name, p.last_name, "->", len(p.appointments), "appointment(s)")

    print("--- First appointment, navigating relationships ---")
    appt = db.scalars(select(Appointment).order_by(Appointment.start_time)).first()
    print(appt.patient.first_name, "sees Dr.", appt.doctor.last_name, "at", appt.start_time)