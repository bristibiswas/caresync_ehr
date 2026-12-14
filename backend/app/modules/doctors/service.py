from collections.abc import Sequence

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, NotFoundError
from app.core.security import hash_password
from app.modules.auth.models import Role, User
from app.modules.doctors.models import Doctor
from app.modules.doctors.schemas import DoctorCreate


class DoctorService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, data: DoctorCreate) -> Doctor:
        """Creates the login account AND the doctor profile in ONE transaction."""
        email = data.email.strip().lower()
        if self.db.scalar(select(User.id).where(User.email == email)) is not None:
            raise ConflictError("A user with this email already exists")
        if self.db.scalar(select(Doctor.id).where(Doctor.license_number == data.license_number)):
            raise ConflictError("A doctor with this license number already exists")

        role = self.db.scalar(select(Role).where(Role.name == "doctor"))
        user = User(email=email, password_hash=hash_password(data.password), role_id=role.id)
        doctor = Doctor(
            user=user,
            first_name=data.first_name,
            last_name=data.last_name,
            specialization=data.specialization,
            license_number=data.license_number,
        )
        self.db.add(doctor)
        try:
            self.db.commit()  # both rows are saved together, or neither is
        except IntegrityError as exc:  # two requests raced past the checks above
            self.db.rollback()
            raise ConflictError("Email or license number already exists") from exc
        self.db.refresh(doctor)
        return doctor

    def get(self, doctor_id: int) -> Doctor:
        doctor = self.db.get(Doctor, doctor_id)
        if doctor is None:
            raise NotFoundError("Doctor", doctor_id)
        return doctor

    def search(
        self, *, specialization: str | None, offset: int, limit: int
    ) -> tuple[Sequence[Doctor], int]:
        stmt = select(Doctor)
        if specialization:
            stmt = stmt.where(Doctor.specialization.ilike(f"%{specialization}%"))
        total = self.db.scalar(select(func.count()).select_from(stmt.subquery()))
        items = self.db.scalars(
            stmt.order_by(Doctor.last_name, Doctor.id).offset(offset).limit(limit)
        ).all()
        return items, total