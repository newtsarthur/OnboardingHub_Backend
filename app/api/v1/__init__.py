"""API v1 package - aggregates all v1 routes."""
from fastapi import APIRouter

from app.api.v1.routes import health, onboarding, checklist, shortcuts, tracks, faqs, feedback


def create_api_router() -> APIRouter:
    """Create the main API router with all v1 endpoints."""
    api_router = APIRouter(prefix="/api/v1")

    # Include all route modules
    api_router.include_router(health.router, tags=["Health"])
    api_router.include_router(onboarding.router, tags=["Onboarding"])
    api_router.include_router(checklist.router, tags=["Checklist"])
    api_router.include_router(shortcuts.router, tags=["Shortcuts"])
    api_router.include_router(tracks.router, tags=["Tracks"])
    api_router.include_router(faqs.router, tags=["FAQs"])
    api_router.include_router(feedback.router, tags=["Feedback"])

    return api_router