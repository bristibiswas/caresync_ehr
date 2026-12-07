from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.audit.schemas import AuditLogPage
from app.modules.audit.service import AuditService
from app.modules.auth.dependencies import require_roles

router = APIRouter(
    prefix="/audit-logs",
    tags=["Audit"],
    dependencies=[Depends(require_roles("admin"))],
)


@router.get("", response_model=AuditLogPage)
def list_audit_logs(
    db: Annotated[Session, Depends(get_db)],
    user_id: int | None = None,
    action: str | None = None,
    entity_type: str | None = None,
    entity_id: str | None = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
):
    items, total = AuditService(db).search(
        user_id=user_id,
        action=action,
        entity_type=entity_type,
        entity_id=entity_id,
        offset=(page - 1) * page_size,
        limit=page_size,
    )
    return AuditLogPage(items=items, total=total, page=page, page_size=page_size)