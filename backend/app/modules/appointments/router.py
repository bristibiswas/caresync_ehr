from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, Query, Request, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.appointments.schemas import (
    AppointmentCreate,
    AppointmentPage,
    AppointmentRead,
    AppointmentStatusUpdate,
)
from app.modules.appointments.service import AppointmentService
from app.modules.audit.service import AuditService
from app.modules.auth.dependencies import require_roles
from app.modules.auth.models import User

router = APIRouter(prefix="/appointments", tags=["Appointments"])

Booker = Annotated[User, Depends(require_roles("admin", "receptionist"))]
StaffUser = Annotated[User, Depends(require_roles("admin", "receptionist", "doctor"))]
DbDep = Annotated[Session, Depends(get_db)]


def client_ip(request: Request) -> str | None:
    return request.client.host if request.client else None


@router.post("", response_model=AppointmentRead, status_code=status.HTTP_201_CREATED)
def book_appointment(data: AppointmentCreate, db: DbDep, user: Booker, request: Request):
    appointment = AppointmentService(db).book(data)
    AuditService(db).record(
        user_id=user.id,
        action="appointment.create",
        entity_type="appointment",
        entity_id=str(appointment.id),
        details={"patient_id": data.patient_id, "doctor_id": data.doctor_id},
        ip_address=client_ip(request),
    )
    return appointment


@router.get("", response_model=AppointmentPage)
def list_appointments(
    db: DbDep,
    user: StaffUser,
    doctor_id: int | None = None,
    patient_id: int | None = None,
    appt_status: Annotated[str | None, Query(alias="status")] = None,
    start_from: datetime | None = None,
    start_to: datetime | None = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
):
    items, total = AppointmentService(db).search(
        doctor_id=doctor_id,
        patient_id=patient_id,
        appt_status=appt_status,
        start_from=start_from,
        start_to=start_to,
        offset=(page - 1) * page_size,
        limit=page_size,
    )
    return AppointmentPage(items=items, total=total, page=page, page_size=page_size)


@router.patch("/{appointment_id}/status", response_model=AppointmentRead)
def change_status(
    appointment_id: int,
    data: AppointmentStatusUpdate,
    db: DbDep,
    user: StaffUser,
    request: Request,
):
    appointment = AppointmentService(db).update_status(appointment_id, data.status)
    AuditService(db).record(
        user_id=user.id,
        action="appointment.update_status",
        entity_type="appointment",
        entity_id=str(appointment_id),
        details={"status": data.status},
        ip_address=client_ip(request),
    )
    return appointment