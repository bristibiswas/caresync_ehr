from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.auth.dependencies import require_roles
from app.modules.auth.models import User
from app.modules.pharmacy.schemas import MedicineCreate, MedicinePage, MedicineRead
from app.modules.pharmacy.service import MedicineService

router = APIRouter(prefix="/medicines", tags=["Medicines"])

AdminUser = Annotated[User, Depends(require_roles("admin"))]
ClinicalUser = Annotated[User, Depends(require_roles("admin", "doctor"))]
DbDep = Annotated[Session, Depends(get_db)]


@router.post("", response_model=MedicineRead, status_code=status.HTTP_201_CREATED)
def create_medicine(data: MedicineCreate, db: DbDep, user: AdminUser):
    return MedicineService(db).create(data)


@router.get("", response_model=MedicinePage)
def list_medicines(
    db: DbDep,
    user: ClinicalUser,
    q: str | None = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
):
    items, total = MedicineService(db).search(q=q, offset=(page - 1) * page_size, limit=page_size)
    return MedicinePage(items=items, total=total, page=page, page_size=page_size)