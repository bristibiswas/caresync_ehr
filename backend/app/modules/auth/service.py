from datetime import datetime, timedelta, timezone

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import AuthenticationError
from app.core.security import (
    create_access_token,
    generate_refresh_token,
    hash_token,
    verify_password,
)
from app.modules.auth.models import RefreshToken, User


def _now() -> datetime:
    return datetime.now(timezone.utc)


class AuthService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def login(self, email: str, password: str) -> tuple[str, str]:
        user = self.db.scalar(select(User).where(User.email == email.strip().lower()))
        # One message for every failure, so an attacker can't tell which emails exist.
        if user is None or not user.is_active or not verify_password(password, user.password_hash):
            raise AuthenticationError("Incorrect email or password")
        return self._issue_tokens(user)

    def refresh(self, raw_token: str) -> tuple[str, str]:
        record = self._find(raw_token)
        if record is None:
            raise AuthenticationError("Invalid refresh token")

        if record.revoked_at is not None:
            # An already-used token came back: it may have been stolen.
            # Revoke every token of this user, and COMMIT before raising,
            # because the session is rolled back when the request fails.
            self._revoke_all(record.user_id)
            self.db.commit()
            raise AuthenticationError("Refresh token was already used. Please log in again.")

        if record.expires_at <= _now():
            raise AuthenticationError("Refresh token expired. Please log in again.")

        user = record.user
        if not user.is_active:
            raise AuthenticationError("Invalid refresh token")

        record.revoked_at = _now()  # rotation: the old token is now dead
        return self._issue_tokens(user)

    def logout(self, raw_token: str) -> None:
        record = self._find(raw_token)
        if record is not None and record.revoked_at is None:
            record.revoked_at = _now()
            self.db.commit()

    # --- helpers ---

    def _find(self, raw_token: str) -> RefreshToken | None:
        return self.db.scalar(
            select(RefreshToken).where(RefreshToken.token_hash == hash_token(raw_token))
        )

    def _revoke_all(self, user_id: int) -> None:
        self.db.execute(
            update(RefreshToken)
            .where(RefreshToken.user_id == user_id, RefreshToken.revoked_at.is_(None))
            .values(revoked_at=_now())
        )

    def _issue_tokens(self, user: User) -> tuple[str, str]:
        raw = generate_refresh_token()
        self.db.add(
            RefreshToken(
                user_id=user.id,
                token_hash=hash_token(raw),
                expires_at=_now() + timedelta(days=settings.refresh_token_expire_days),
            )
        )
        self.db.commit()
        return create_access_token(user.id, user.role.name), raw