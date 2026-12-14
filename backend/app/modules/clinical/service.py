from collections.abc import Sequence

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app.core.exceptions import ConflictError, NotFoundError, PermissionDeniedError
from app.modules.appointments.models import Appointment
from app.modules.auth.models import User
from app.modules.clinical.models import Diagnosis, Encounter, Prescription, PrescriptionItem
from app.modules.clinical.schemas import DiagnosisCreate, EncounterCreate, PrescriptionCreate
from app.modules.doctors.models import Doctor
from app.modules.patients.models import Patient
from app.modules.pharmacy.models import Medicine


class ClinicalService:
    def __init__(self, db: Session) -> None:
        self.db = db

    # --- reading ---

    def get(self, encounter_id: int) -> Encounter:
        # selectinload fetches each child list in ONE extra query,
        # instead of one query per row (the "N+1 problem").
        stmt = (
            select(Encounter)
            .options(
                selectinload(Encounter.diagnoses),
                selectinload(Encounter.prescriptions)
                .selectinload(Prescription.items)
                .selectinload(PrescriptionItem.medicine),
            )
            .where(Encounter.id == encounter_id)
        )
        encounter = self.db.scalar(stmt)
        if encounter is None:
            raise NotFoundError("Encounter", encounter_id)
        return encounter

    def history(
        self, *, patient_id: int, offset: int, limit: int
    ) -> tuple[Sequence[Encounter], int]:
        if self.db.get(Patient, patient_id) is None:
            raise NotFoundError("Patient", patient_id)
        stmt = select(Encounter).where(Encounter.patient_id == patient_id)
        total = self.db.scalar(select(func.count()).select_from(stmt.subquery()))
        items = self.db.scalars(
            stmt.options(selectinload(Encounter.diagnoses))
            .order_by(Encounter.visit_time.desc(), Encounter.id.desc())
            .offset(offset)
            .limit(limit)
        ).all()
        return items, total

    # --- writing (treating doctor only) ---

    def start_encounter(self, user: User, data: EncounterCreate) -> Encounter:
        doctor = self._doctor_for(user)
        if self.db.get(Patient, data.patient_id) is None:
            raise NotFoundError("Patient", data.patient_id)

        if data.appointment_id is not None:
            appointment = self.db.get(Appointment, data.appointment_id)
            if appointment is None:
                raise NotFoundError("Appointment", data.appointment_id)
            if appointment.patient_id != data.patient_id or appointment.doctor_id != doctor.id:
                raise ConflictError("The appointment does not belong to this patient and doctor")
            if appointment.status in ("cancelled", "no_show"):
                raise ConflictError(f"The appointment is {appointment.status}")

        encounter = Encounter(
            patient_id=data.patient_id,
            doctor_id=doctor.id,
            appointment_id=data.appointment_id,
            chief_complaint=data.chief_complaint,
            notes=data.notes,
        )
        self.db.add(encounter)
        try:
            self.db.commit()
        except IntegrityError as exc:  # one encounter per appointment (unique)
            self.db.rollback()
            raise ConflictError("An encounter already exists for this appointment") from exc
        return self.get(encounter.id)

    def add_diagnosis(self, user: User, encounter_id: int, data: DiagnosisCreate) -> Encounter:
        self._own_encounter(user, encounter_id)
        self.db.add(
            Diagnosis(
                encounter_id=encounter_id, icd_code=data.icd_code, description=data.description
            )
        )
        self.db.commit()
        return self.get(encounter_id)

    def add_prescription(
        self, user: User, encounter_id: int, data: PrescriptionCreate
    ) -> Encounter:
        self._own_encounter(user, encounter_id)

        wanted = {item.medicine_id for item in data.items}
        found = set(
            self.db.scalars(
                select(Medicine.id).where(Medicine.id.in_(wanted), Medicine.is_active.is_(True))
            )
        )
        missing = wanted - found
        if missing:
            raise NotFoundError("Medicine", min(missing))

        # One transaction: the prescription and ALL its items are saved together or not at all.
        prescription = Prescription(
            encounter_id=encounter_id,
            items=[
                PrescriptionItem(
                    medicine_id=item.medicine_id,
                    dosage=item.dosage,
                    frequency=item.frequency,
                    duration_days=item.duration_days,
                    instructions=item.instructions,
                )
                for item in data.items
            ],
        )
        self.db.add(prescription)
        self.db.commit()
        return self.get(encounter_id)

    # --- helpers ---

    def _doctor_for(self, user: User) -> Doctor:
        doctor = self.db.scalar(select(Doctor).where(Doctor.user_id == user.id))
        if doctor is None:
            raise PermissionDeniedError("Your account has no doctor profile")
        return doctor

    def _own_encounter(self, user: User, encounter_id: int) -> Encounter:
        doctor = self._doctor_for(user)
        encounter = self.db.get(Encounter, encounter_id)
        if encounter is None:
            raise NotFoundError("Encounter", encounter_id)
        if encounter.doctor_id != doctor.id:
            raise PermissionDeniedError("Only the treating doctor can change this record")
        return encounter