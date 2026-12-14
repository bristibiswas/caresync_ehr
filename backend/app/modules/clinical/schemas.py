from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from app.modules.pharmacy.schemas import MedicineRead


class EncounterCreate(BaseModel):
    patient_id: int
    appointment_id: int | None = None
    chief_complaint: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=3, max_length=2000)
    ]
    notes: str | None = None


class DiagnosisCreate(BaseModel):
    icd_code: Annotated[str, StringConstraints(strip_whitespace=True, max_length=20)] | None = None
    description: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=2, max_length=255)
    ]


class PrescriptionItemCreate(BaseModel):
    medicine_id: int
    dosage: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]
    frequency: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]
    duration_days: int = Field(ge=1, le=365)
    instructions: str | None = None


class PrescriptionCreate(BaseModel):
    items: list[PrescriptionItemCreate] = Field(min_length=1, max_length=20)


class DiagnosisRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    icd_code: str | None
    description: str
    created_at: datetime


class PrescriptionItemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    medicine: MedicineRead
    dosage: str
    frequency: str
    duration_days: int
    instructions: str | None


class PrescriptionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    items: list[PrescriptionItemRead]


class EncounterRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    patient_id: int
    doctor_id: int
    appointment_id: int | None
    visit_time: datetime
    chief_complaint: str
    notes: str | None
    created_at: datetime
    diagnoses: list[DiagnosisRead]
    prescriptions: list[PrescriptionRead]


class EncounterSummary(BaseModel):
    """Short form for history lists."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    doctor_id: int
    visit_time: datetime
    chief_complaint: str
    diagnoses: list[DiagnosisRead]


class EncounterPage(BaseModel):
    items: list[EncounterSummary]
    total: int
    page: int
    page_size: int