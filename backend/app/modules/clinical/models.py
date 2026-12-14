from datetime import datetime

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Identity,
    SmallInteger,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base, CreatedAtMixin


class Encounter(CreatedAtMixin, Base):
    """One clinical visit."""

    __tablename__ = "encounters"

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    patient_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("patients.id"), index=True)
    doctor_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("doctors.id"), index=True)
    # One encounter per appointment (NULL for walk-ins).
    appointment_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("appointments.id"), unique=True
    )
    visit_time: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    chief_complaint: Mapped[str] = mapped_column(Text)
    notes: Mapped[str | None] = mapped_column(Text)

    patient: Mapped["Patient"] = relationship()
    doctor: Mapped["Doctor"] = relationship()
    diagnoses: Mapped[list["Diagnosis"]] = relationship(back_populates="encounter")
    prescriptions: Mapped[list["Prescription"]] = relationship(back_populates="encounter")


class Diagnosis(CreatedAtMixin, Base):
    __tablename__ = "diagnoses"

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    encounter_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("encounters.id"), index=True)
    icd_code: Mapped[str | None] = mapped_column(String(20))
    description: Mapped[str] = mapped_column(String(255))

    encounter: Mapped["Encounter"] = relationship(back_populates="diagnoses")


class Prescription(CreatedAtMixin, Base):
    __tablename__ = "prescriptions"

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    encounter_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("encounters.id"), index=True)

    encounter: Mapped["Encounter"] = relationship(back_populates="prescriptions")
    items: Mapped[list["PrescriptionItem"]] = relationship(back_populates="prescription")


class PrescriptionItem(Base):
    """One medicine line inside a prescription."""

    __tablename__ = "prescription_items"
    __table_args__ = (CheckConstraint("duration_days > 0", name="duration_positive"),)

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    prescription_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("prescriptions.id"), index=True
    )
    medicine_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("medicines.id"))
    dosage: Mapped[str] = mapped_column(String(100))
    frequency: Mapped[str] = mapped_column(String(100))
    duration_days: Mapped[int] = mapped_column(SmallInteger)
    instructions: Mapped[str | None] = mapped_column(Text)

    prescription: Mapped["Prescription"] = relationship(back_populates="items")
    medicine: Mapped["Medicine"] = relationship()