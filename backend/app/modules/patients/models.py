from datetime import date

from sqlalchemy import BigInteger, CheckConstraint, Date, ForeignKey, Identity, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base, CreatedAtMixin


class Patient(CreatedAtMixin, Base):
    __tablename__ = "patients"
    __table_args__ = (
        CheckConstraint("date_of_birth <= CURRENT_DATE", name="dob_not_in_future"),
        CheckConstraint("gender IN ('male', 'female', 'other')", name="gender_valid"),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    mrn: Mapped[str] = mapped_column(String(20), unique=True)
    user_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("users.id"), unique=True)
    first_name: Mapped[str] = mapped_column(String(80))
    last_name: Mapped[str] = mapped_column(String(80), index=True)
    date_of_birth: Mapped[date] = mapped_column(Date)
    gender: Mapped[str] = mapped_column(String(10))
    phone: Mapped[str | None] = mapped_column(String(20))
    email: Mapped[str | None] = mapped_column(String(255))
    address: Mapped[str | None] = mapped_column(Text)

    user: Mapped["User | None"] = relationship()
    appointments: Mapped[list["Appointment"]] = relationship(back_populates="patient")