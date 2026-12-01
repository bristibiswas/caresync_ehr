from getpass import getpass

from sqlalchemy import select

import app.core.model_registry  # noqa: F401
from app.core.database import SessionLocal
from app.core.security import hash_password
from app.modules.auth.models import Role, User

email = input("Admin email: ").strip().lower()
password = getpass("Password (at least 8 characters): ")

if len(password) < 8:
    raise SystemExit("Password is too short.")

with SessionLocal() as db:
    if db.scalar(select(User).where(User.email == email)):
        raise SystemExit("A user with that email already exists.")

    admin_role = db.scalar(select(Role).where(Role.name == "admin"))
    if admin_role is None:
        raise SystemExit("The 'admin' role is missing. Run: alembic upgrade head")

    db.add(User(email=email, password_hash=hash_password(password), role_id=admin_role.id))
    db.commit()
    print("Admin created:", email)