from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.auth.dependencies import CurrentUser
from app.modules.auth.schemas import TokenResponse, UserRead
from app.modules.auth.service import AuthService

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/login", response_model=TokenResponse)
def login(
    form: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: Annotated[Session, Depends(get_db)],
):
    # The standard form calls the field "username"; we use it for the email.
    token = AuthService(db).login(form.username, form.password)
    return TokenResponse(access_token=token)


@router.get("/me", response_model=UserRead)
def read_me(user: CurrentUser):
    return UserRead(id=user.id, email=user.email, role=user.role.name)