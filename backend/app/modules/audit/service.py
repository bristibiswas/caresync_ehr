from collections.abc import Sequence

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.modules.audit.models import AuditLog


class AuditService:
    """Writes and reads the audit trail. Rows are only ever inserted, never changed."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def record(
        self,
        *,
        user_id: int | None,
        action: str,
        entity_type: str,
        entity_id: str | None = None,
        details: dict | None = None,
        ip_address: str | None = None,
    ) -> None:
        self.db.add(
            AuditLog(
                user_id=user_id,
                action=action,
                entity_type=entity_type,
                entity_id=entity_id,
                details=details,
                ip_address=ip_address,
            )
        )
        self.db.commit()

    def search(
        self,
        *,
        user_id: int | None,
        action: str | None,
        entity_type: str | None,
        entity_id: str | None,
        offset: int,
        limit: int,
    ) -> tuple[Sequence[AuditLog], int]:
        stmt = select(AuditLog)
        if user_id is not None:
            stmt = stmt.where(AuditLog.user_id == user_id)
        if action:
            stmt = stmt.where(AuditLog.action == action)
        if entity_type:
            stmt = stmt.where(AuditLog.entity_type == entity_type)
        if entity_id:
            stmt = stmt.where(AuditLog.entity_id == entity_id)

        total = self.db.scalar(select(func.count()).select_from(stmt.subquery()))
        items = self.db.scalars(
            stmt.order_by(AuditLog.id.desc()).offset(offset).limit(limit)
        ).all()
        return items, total