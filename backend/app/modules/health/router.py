from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.database import get_db

router = APIRouter(prefix="/health", tags=["Health"])


@router.get("")
def health_check() -> dict:
    """Used by Docker, load balancers and monitoring to check the app is alive."""
    return {"status": "ok"}


@router.get("/version")
def version() -> dict:
    return {"version": "0.1.0"}


@router.get("/db")
def database_health(db: Annotated[Session, Depends(get_db)]) -> dict:
    """Checks the API can reach PostgreSQL."""
    db.execute(text("SELECT 1"))
    return {"database": "ok"}