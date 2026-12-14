"""Importing this module registers every model with SQLAlchemy.

Relationships refer to classes by name (e.g. "Patient"), so all models must be
imported before the first query. Alembic also imports this file.
"""

from app.modules.appointments.models import Appointment  # noqa: F401
from app.modules.audit.models import AuditLog  # noqa: F401
from app.modules.auth.models import RefreshToken, Role, User  # noqa: F401
from app.modules.clinical.models import (  # noqa: F401
    Diagnosis,
    Encounter,
    Prescription,
    PrescriptionItem,
)
from app.modules.doctors.models import Doctor  # noqa: F401
from app.modules.patients.models import Patient  # noqa: F401
from app.modules.pharmacy.models import Medicine  # noqa: F401