from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import AuthenticationError
from app.core.security import create_access_token, verify_password
from app.modules.auth.models import User


class AuthService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def login(self, email: str, password: str) -> str:
        user = self.db.scalar(select(User).where(User.email == email.strip().lower()))
        # One message for every failure, so an attacker can't tell which emails exist.
        if user is None or not user.is_active or not verify_password(password, user.password_hash):
            raise AuthenticationError("Incorrect email or password")
        return create_access_token(user.id, user.role.name)