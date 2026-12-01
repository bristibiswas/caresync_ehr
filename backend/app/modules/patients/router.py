from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.auth.dependencies import require_roles
from app.modules.patients.schemas import PatientCreate, PatientPage, PatientRead, PatientUpdate
from app.modules.patients.service import PatientService

router = APIRouter(prefix="/patients", tags=["Patients"])

# Who may do what (the access rules from the table above).
CAN_WRITE = Depends(require_roles("admin", "receptionist"))
CAN_READ = Depends(require_roles("admin", "receptionist", "doctor"))


def get_patient_service(db: Annotated[Session, Depends(get_db)]) -> PatientService:
    return PatientService(db)


ServiceDep = Annotated[PatientService, Depends(get_patient_service)]


@router.post(
    "", response_model=PatientRead, status_code=status.HTTP_201_CREATED, dependencies=[CAN_WRITE]
)
def register_patient(data: PatientCreate, service: ServiceDep):
    return service.register(data)


@router.get("", response_model=PatientPage, dependencies=[CAN_READ])
def list_patients(
    service: ServiceDep,
    q: Annotated[str | None, Query(description="Search name or MRN")] = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
):
    items, total = service.search(query=q, page=page, page_size=page_size)
    return PatientPage(items=items, total=total, page=page, page_size=page_size)


@router.get("/{patient_id}", response_model=PatientRead, dependencies=[CAN_READ])
def get_patient(patient_id: int, service: ServiceDep):
    return service.get(patient_id)


@router.patch("/{patient_id}", response_model=PatientRead, dependencies=[CAN_WRITE])
def update_patient(patient_id: int, data: PatientUpdate, service: ServiceDep):
    return service.update(patient_id, data)