from typing import Annotated

from fastapi import APIRouter, Depends, Query, Request, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.audit.service import AuditService
from app.modules.auth.dependencies import require_roles
from app.modules.auth.models import User
from app.modules.patients.schemas import PatientCreate, PatientPage, PatientRead, PatientUpdate
from app.modules.patients.service import PatientService

router = APIRouter(prefix="/patients", tags=["Patients"])

# Who may do what. Each one also gives us the logged-in user for the audit log.
Writer = Annotated[User, Depends(require_roles("admin", "receptionist"))]
Reader = Annotated[User, Depends(require_roles("admin", "receptionist", "doctor"))]


def get_patient_service(db: Annotated[Session, Depends(get_db)]) -> PatientService:
    return PatientService(db)


def get_audit_service(db: Annotated[Session, Depends(get_db)]) -> AuditService:
    return AuditService(db)


ServiceDep = Annotated[PatientService, Depends(get_patient_service)]
AuditDep = Annotated[AuditService, Depends(get_audit_service)]


def client_ip(request: Request) -> str | None:
    return request.client.host if request.client else None


@router.post("", response_model=PatientRead, status_code=status.HTTP_201_CREATED)
def register_patient(
    data: PatientCreate, service: ServiceDep, audit: AuditDep, user: Writer, request: Request
):
    patient = service.register(data)
    audit.record(
        user_id=user.id,
        action="patient.create",
        entity_type="patient",
        entity_id=str(patient.id),
        ip_address=client_ip(request),
    )
    return patient


@router.get("", response_model=PatientPage)
def list_patients(
    service: ServiceDep,
    audit: AuditDep,
    user: Reader,
    request: Request,
    q: Annotated[str | None, Query(description="Search name or MRN")] = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
):
    items, total = service.search(query=q, page=page, page_size=page_size)
    # The search text itself is NOT logged: it can contain a patient's name.
    audit.record(
        user_id=user.id,
        action="patient.search",
        entity_type="patient",
        details={"page": page, "results": len(items)},
        ip_address=client_ip(request),
    )
    return PatientPage(items=items, total=total, page=page, page_size=page_size)


@router.get("/{patient_id}", response_model=PatientRead)
def get_patient(
    patient_id: int, service: ServiceDep, audit: AuditDep, user: Reader, request: Request
):
    patient = service.get(patient_id)
    audit.record(
        user_id=user.id,
        action="patient.view",
        entity_type="patient",
        entity_id=str(patient_id),
        ip_address=client_ip(request),
    )
    return patient


@router.patch("/{patient_id}", response_model=PatientRead)
def update_patient(
    patient_id: int,
    data: PatientUpdate,
    service: ServiceDep,
    audit: AuditDep,
    user: Writer,
    request: Request,
):
    patient = service.update(patient_id, data)
    audit.record(
        user_id=user.id,
        action="patient.update",
        entity_type="patient",
        entity_id=str(patient_id),
        details={"fields": sorted(data.model_dump(exclude_unset=True))},  # names only, never values
        ip_address=client_ip(request),
    )
    return patient