from typing import Annotated

from fastapi import APIRouter, Depends, Query, Request, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.audit.service import AuditService
from app.modules.auth.dependencies import require_roles
from app.modules.auth.models import User
from app.modules.clinical.schemas import (
    DiagnosisCreate,
    EncounterCreate,
    EncounterPage,
    EncounterRead,
    PrescriptionCreate,
)
from app.modules.clinical.service import ClinicalService

router = APIRouter(prefix="/encounters", tags=["Clinical records"])

DoctorUser = Annotated[User, Depends(require_roles("doctor"))]
ReaderUser = Annotated[User, Depends(require_roles("doctor", "admin"))]
DbDep = Annotated[Session, Depends(get_db)]


def client_ip(request: Request) -> str | None:
    return request.client.host if request.client else None


@router.post("", response_model=EncounterRead, status_code=status.HTTP_201_CREATED)
def start_encounter(data: EncounterCreate, db: DbDep, user: DoctorUser, request: Request):
    encounter = ClinicalService(db).start_encounter(user, data)
    AuditService(db).record(
        user_id=user.id,
        action="encounter.create",
        entity_type="encounter",
        entity_id=str(encounter.id),
        details={"patient_id": data.patient_id},
        ip_address=client_ip(request),
    )
    return encounter


@router.get("", response_model=EncounterPage)
def patient_history(
    db: DbDep,
    user: ReaderUser,
    request: Request,
    patient_id: int,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
):
    items, total = ClinicalService(db).history(
        patient_id=patient_id, offset=(page - 1) * page_size, limit=page_size
    )
    AuditService(db).record(
        user_id=user.id,
        action="patient.history_view",
        entity_type="patient",
        entity_id=str(patient_id),
        ip_address=client_ip(request),
    )
    return EncounterPage(items=items, total=total, page=page, page_size=page_size)


@router.get("/{encounter_id}", response_model=EncounterRead)
def get_encounter(encounter_id: int, db: DbDep, user: ReaderUser, request: Request):
    encounter = ClinicalService(db).get(encounter_id)
    AuditService(db).record(
        user_id=user.id,
        action="encounter.view",
        entity_type="encounter",
        entity_id=str(encounter_id),
        ip_address=client_ip(request),
    )
    return encounter


@router.post(
    "/{encounter_id}/diagnoses", response_model=EncounterRead, status_code=status.HTTP_201_CREATED
)
def add_diagnosis(
    encounter_id: int, data: DiagnosisCreate, db: DbDep, user: DoctorUser, request: Request
):
    encounter = ClinicalService(db).add_diagnosis(user, encounter_id, data)
    AuditService(db).record(
        user_id=user.id,
        action="diagnosis.add",
        entity_type="encounter",
        entity_id=str(encounter_id),
        ip_address=client_ip(request),
    )
    return encounter


@router.post(
    "/{encounter_id}/prescriptions",
    response_model=EncounterRead,
    status_code=status.HTTP_201_CREATED,
)
def add_prescription(
    encounter_id: int, data: PrescriptionCreate, db: DbDep, user: DoctorUser, request: Request
):
    encounter = ClinicalService(db).add_prescription(user, encounter_id, data)
    AuditService(db).record(
        user_id=user.id,
        action="prescription.create",
        entity_type="encounter",
        entity_id=str(encounter_id),
        details={"items": len(data.items)},
        ip_address=client_ip(request),
    )
    return encounter