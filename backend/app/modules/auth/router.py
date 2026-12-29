from typing import Annotated

from sqlalchemy import select
from app.modules.doctors.models import Doctor

from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.auth.dependencies import CurrentUser
from app.modules.auth.schemas import RefreshRequest, TokenResponse, UserRead
from app.modules.auth.service import AuthService

router = APIRouter(prefix="/auth", tags=["Authentication"])

DbDep = Annotated[Session, Depends(get_db)]


@router.post("/login", response_model=TokenResponse)
def login(form: Annotated[OAuth2PasswordRequestForm, Depends()], db: DbDep):
    # The standard form calls the field "username"; we use it for the email.
    access, refresh = AuthService(db).login(form.username, form.password)
    return TokenResponse(access_token=access, refresh_token=refresh)


@router.post("/refresh", response_model=TokenResponse)
def refresh(data: RefreshRequest, db: DbDep):
    access, new_refresh = AuthService(db).refresh(data.refresh_token)
    return TokenResponse(access_token=access, refresh_token=new_refresh)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(data: RefreshRequest, db: DbDep):
    AuthService(db).logout(data.refresh_token)


@router.get("/me", response_model=UserRead)
def read_me(user: CurrentUser, db: DbDep):
    doctor_id = db.scalar(select(Doctor.id).where(Doctor.user_id == user.id))
    return UserRead(id=user.id, email=user.email, role=user.role.name, doctor_id=doctor_id)
