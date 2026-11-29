from datetime import date, datetime
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, EmailStr, StringConstraints, field_validator

Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=80)]
Phone = Annotated[str, StringConstraints(pattern=r"^\+?\d{7,15}$")]


class PatientCreate(BaseModel):
    """What a client may send when registering a patient."""

    first_name: Name
    last_name: Name
    date_of_birth: date
    gender: Literal["male", "female", "other"]
    phone: Phone | None = None
    email: EmailStr | None = None
    address: str | None = None

    @field_validator("date_of_birth")
    @classmethod
    def dob_not_in_future(cls, value: date) -> date:
        if value > date.today():
            raise ValueError("date_of_birth cannot be in the future")
        return value


class PatientRead(BaseModel):
    """What the API returns. Includes server-generated fields."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    mrn: str
    first_name: str
    last_name: str
    date_of_birth: date
    gender: str
    phone: str | None
    email: str | None
    address: str | None
    created_at: datetime


class PatientPage(BaseModel):
    """A page of results plus the info a UI needs to build pagination."""

    items: list[PatientRead]
    total: int
    page: int
    page_size: int




class PatientUpdate(BaseModel):
    """Fields a receptionist may change. Identity fields (MRN, birth date) are excluded."""

    phone: Phone | None = None
    email: EmailStr | None = None
    address: str | None = None