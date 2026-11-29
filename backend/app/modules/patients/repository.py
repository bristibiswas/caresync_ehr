from collections.abc import Sequence

from sqlalchemy import func, or_, select, text
from sqlalchemy.orm import Session

from app.modules.patients.models import Patient


class PatientRepository:
    """All database access for patients. No business rules here."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def next_mrn_number(self) -> int:
        return self.db.scalar(text("SELECT nextval('patient_mrn_seq')"))

    def add(self, patient: Patient) -> Patient:
        self.db.add(patient)
        self.db.flush()  # sends the INSERT now, so database errors surface here
        return patient

    def get(self, patient_id: int) -> Patient | None:
        return self.db.get(Patient, patient_id)

    def search(
        self, *, query: str | None, offset: int, limit: int
    ) -> tuple[Sequence[Patient], int]:
        stmt = select(Patient)
        if query:
            pattern = f"%{query}%"
            stmt = stmt.where(
                or_(
                    Patient.first_name.ilike(pattern),
                    Patient.last_name.ilike(pattern),
                    Patient.mrn.ilike(pattern),
                )
            )
        total = self.db.scalar(select(func.count()).select_from(stmt.subquery()))
        page = self.db.scalars(
            stmt.order_by(Patient.last_name, Patient.id).offset(offset).limit(limit)
        ).all()
        return page, total