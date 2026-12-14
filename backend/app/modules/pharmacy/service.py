from collections.abc import Sequence

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError
from app.modules.pharmacy.models import Medicine
from app.modules.pharmacy.schemas import MedicineCreate


class MedicineService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, data: MedicineCreate) -> Medicine:
        medicine = Medicine(**data.model_dump())
        self.db.add(medicine)
        try:
            self.db.commit()
        except IntegrityError as exc:
            self.db.rollback()
            raise ConflictError("This medicine already exists") from exc
        self.db.refresh(medicine)
        return medicine

    def search(self, *, q: str | None, offset: int, limit: int) -> tuple[Sequence[Medicine], int]:
        stmt = select(Medicine).where(Medicine.is_active.is_(True))
        if q:
            stmt = stmt.where(Medicine.name.ilike(f"%{q}%"))
        total = self.db.scalar(select(func.count()).select_from(stmt.subquery()))
        items = self.db.scalars(
            stmt.order_by(Medicine.name, Medicine.id).offset(offset).limit(limit)
        ).all()
        return items, total