"""Health check endpoints."""
from datetime import datetime

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.config import get_settings


router = APIRouter(tags=["Health"])


class HealthResponse(BaseModel):
    """Health check response model."""

    status: str = "ok"
    version: str
    timestamp: datetime
    service: str


@router.get(
    "/",
    response_model=HealthResponse,
    summary="Health check",
    description="Returns the API health status, version and timestamp.",
)
async def health_check(settings=Depends(get_settings)) -> HealthResponse:
    """Health check endpoint."""
    return HealthResponse(
        status="ok",
        version=settings.app_version,
        timestamp=datetime.utcnow(),
        service=settings.app_name,
    )


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Health check (alias)",
    description="Alias for the root health check endpoint.",
)
async def health_check_alias(settings=Depends(get_settings)) -> HealthResponse:
    """Health check alias endpoint."""
    return HealthResponse(
        status="ok",
        version=settings.app_version,
        timestamp=datetime.utcnow(),
        service=settings.app_name,
    )