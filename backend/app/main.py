from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

import app.core.model_registry  # noqa: F401  (registers all ORM models)
from app.core.exceptions import NotFoundError
from app.modules.health.router import router as health_router
from app.modules.patients.router import router as patients_router

app = FastAPI(
    title="CareSync EHR API",
    description="Modular monolith EHR API (synthetic data only).",
    version="0.1.0",
)


@app.exception_handler(NotFoundError)
async def not_found_handler(request: Request, exc: NotFoundError) -> JSONResponse:
    """Centralized error handling: any NotFoundError becomes a clean 404."""
    return JSONResponse(status_code=404, content={"detail": str(exc)})


app.include_router(health_router, prefix="/api/v1")
app.include_router(patients_router, prefix="/api/v1")