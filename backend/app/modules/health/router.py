from fastapi import APIRouter

router = APIRouter(prefix="/health", tags=["Health"])


@router.get("")
def health_check() -> dict:
    """Used by Docker, load balancers and monitoring to check the app is alive."""
    return {"status": "ok"}