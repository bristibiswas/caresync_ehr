from getpass import getpass

from sqlalchemy import select

import app.core.model_registry  # noqa: F401
from app.core.database import SessionLocal
from app.core.security import hash_password
from app.modules.auth.models import Role, User

ROLES = ("admin", "doctor", "receptionist", "patient")

email = input("Email: ").strip().lower()
role_name = input(f"Role {ROLES}: ").strip().lower()
password = getpass("Password (at least 8 characters): ")

if role_name not in ROLES:
    raise SystemExit(f"Role must be one of {ROLES}")
if len(password) < 8:
    raise SystemExit("Password is too short.")

with SessionLocal() as db:
    if db.scalar(select(User).where(User.email == email)):
        raise SystemExit("A user with that email already exists.")

    role = db.scalar(select(Role).where(Role.name == role_name))
    db.add(User(email=email, password_hash=hash_password(password), role_id=role.id))
    db.commit()
    print(f"Created {role_name}: {email}")