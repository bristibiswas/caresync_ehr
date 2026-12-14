from sqlalchemy import BigInteger, Boolean, Identity, String, UniqueConstraint, true
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base, CreatedAtMixin


class Medicine(CreatedAtMixin, Base):
    """Catalogue entry, e.g. Paracetamol 500 mg tablet."""

    __tablename__ = "medicines"
    __table_args__ = (UniqueConstraint("name", "strength", "form", name="uq_medicines_identity"),)

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    name: Mapped[str] = mapped_column(String(150), index=True)
    strength: Mapped[str] = mapped_column(String(50))
    form: Mapped[str] = mapped_column(String(30))  # tablet, syrup, injection...
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, server_default=true())