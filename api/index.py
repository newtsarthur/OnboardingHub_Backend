"""Vercel Serverless Function entrypoint for Onboarding Hub API."""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1 import create_api_router
from app.api.v1.routes.health import router as health_router
from app.config import get_settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    # Startup: any initialization can go here
    yield
    # Shutdown: cleanup if needed


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    settings = get_settings()

    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description="Onboarding Hub API - Internal onboarding & training portal backend",
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        lifespan=lifespan,
    )

    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        allow_headers=["*"],
    )

    # Health routes at root level (for load balancer checks)
    app.include_router(health_router, prefix="", tags=["Health"])

    # API v1 routes
    api_router = create_api_router()
    app.include_router(api_router)

    return app


# Create the app instance for Vercel
app = create_app()