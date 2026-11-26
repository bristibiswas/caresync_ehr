from fastapi import FastAPI

from app.modules.health.router import router as health_router

app = FastAPI(
    title="EHR Healthcare Management System",
    description="Modular monolith EHR API (synthetic data only).",
    version="0.1.0",
)

# Every module registers its router here, under one versioned prefix.
app.include_router(health_router, prefix="/api/v1")