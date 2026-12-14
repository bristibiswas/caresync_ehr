from collections.abc import Sequence
from datetime import datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, NotFoundError
from app.modules.appointments.models import Appointment
from app.modules.appointments.schemas import AppointmentCreate
from app.modules.doctors.models import Doctor
from app.modules.patients.models import Patient

SLOT = timedelta(minutes=30)

# Allowed status changes. Anything not listed is final.
TRANSITIONS = {
    "scheduled": {"checked_in", "cancelled", "no_show"},
    "checked_in": {"completed", "cancelled"},
}


class AppointmentService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def book(self, data: AppointmentCreate) -> Appointment:
        if self.db.get(Patient, data.patient_id) is None:
            raise NotFoundError("Patient", data.patient_id)
        if self.db.get(Doctor, data.doctor_id) is None:
            raise NotFoundError("Doctor", data.doctor_id)

        appointment = Appointment(
            patient_id=data.patient_id,
            doctor_id=data.doctor_id,
            start_time=data.start_time,
            end_time=data.start_time + SLOT,
            reason=data.reason,
        )
        self.db.add(appointment)
        try:
            self.db.commit()
        except IntegrityError as exc:
            self.db.rollback()
            # The DATABASE decided the slot was taken (uq_doctor_active_slot),
            # so this is safe even when two receptionists click at the same moment.
            if "uq_doctor_active_slot" in str(exc.orig):
                raise ConflictError(
                    "This time slot is no longer available. Please select another slot."
                ) from exc
            raise
        self.db.refresh(appointment)
        return appointment

    def update_status(self, appointment_id: int, new_status: str) -> Appointment:
        appointment = self.db.get(Appointment, appointment_id)
        if appointment is None:
            raise NotFoundError("Appointment", appointment_id)
        if new_status not in TRANSITIONS.get(appointment.status, set()):
            raise ConflictError(
                f"Cannot change an appointment from '{appointment.status}' to '{new_status}'"
            )
        appointment.status = new_status
        self.db.commit()
        self.db.refresh(appointment)
        return appointment

    def search(
        self,
        *,
        doctor_id: int | None,
        patient_id: int | None,
        appt_status: str | None,
        start_from: datetime | None,
        start_to: datetime | None,
        offset: int,
        limit: int,
    ) -> tuple[Sequence[Appointment], int]:
        stmt = select(Appointment)
        if doctor_id is not None:
            stmt = stmt.where(Appointment.doctor_id == doctor_id)
        if patient_id is not None:
            stmt = stmt.where(Appointment.patient_id == patient_id)
        if appt_status:
            stmt = stmt.where(Appointment.status == appt_status)
        if start_from is not None:
            stmt = stmt.where(Appointment.start_time >= start_from)
        if start_to is not None:
            stmt = stmt.where(Appointment.start_time < start_to)

        total = self.db.scalar(select(func.count()).select_from(stmt.subquery()))
        items = self.db.scalars(
            stmt.order_by(Appointment.start_time, Appointment.id).offset(offset).limit(limit)
        ).all()
        return items, total