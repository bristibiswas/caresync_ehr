from typing import Annotated

from fastapi import APIRouter, Depends, Query, Request, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.audit.service import AuditService
from app.modules.auth.dependencies import require_roles
from app.modules.auth.models import User
from app.modules.doctors.schemas import DoctorCreate, DoctorPage, DoctorRead
from app.modules.doctors.service import DoctorService

router = APIRouter(prefix="/doctors", tags=["Doctors"])

AdminUser = Annotated[User, Depends(require_roles("admin"))]
StaffUser = Annotated[User, Depends(require_roles("admin", "receptionist", "doctor"))]
DbDep = Annotated[Session, Depends(get_db)]


def client_ip(request: Request) -> str | None:
    return request.client.host if request.client else None


@router.post("", response_model=DoctorRead, status_code=status.HTTP_201_CREATED)
def create_doctor(data: DoctorCreate, db: DbDep, user: AdminUser, request: Request):
    doctor = DoctorService(db).create(data)
    AuditService(db).record(
        user_id=user.id,
        action="doctor.create",
        entity_type="doctor",
        entity_id=str(doctor.id),
        ip_address=client_ip(request),
    )
    return doctor


@router.get("", response_model=DoctorPage)
def list_doctors(
    db: DbDep,
    user: StaffUser,
    specialization: str | None = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
):
    items, total = DoctorService(db).search(
        specialization=specialization, offset=(page - 1) * page_size, limit=page_size
    )
    return DoctorPage(items=items, total=total, page=page, page_size=page_size)


@router.get("/{doctor_id}", response_model=DoctorRead)
def get_doctor(doctor_id: int, db: DbDep, user: StaffUser):
    return DoctorService(db).get(doctor_id)