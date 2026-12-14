from datetime import datetime, timezone
from typing import Literal

from pydantic import BaseModel, ConfigDict, field_validator


class AppointmentCreate(BaseModel):
    patient_id: int
    doctor_id: int
    start_time: datetime
    reason: str | None = None

    @field_validator("start_time")
    @classmethod
    def valid_slot(cls, value: datetime) -> datetime:
        if value.tzinfo is None:
            raise ValueError("start_time needs a time zone, e.g. 2026-12-20T10:00:00+05:30")
        if value <= datetime.now(timezone.utc):
            raise ValueError("start_time must be in the future")
        if value.minute not in (0, 30) or value.second != 0 or value.microsecond != 0:
            raise ValueError("Appointments use 30-minute slots starting on the hour or half hour")
        return value


class AppointmentStatusUpdate(BaseModel):
    status: Literal["checked_in", "completed", "cancelled", "no_show"]


class AppointmentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    patient_id: int
    doctor_id: int
    start_time: datetime
    end_time: datetime
    status: str
    reason: str | None
    created_at: datetime


class AppointmentPage(BaseModel):
    items: list[AppointmentRead]
    total: int
    page: int
    page_size: int