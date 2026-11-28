"""API routes package."""
from app.api.v1.routes import health, onboarding, checklist, shortcuts, tracks, faqs, feedback

__all__ = [
    "health",
    "onboarding",
    "checklist",
    "shortcuts",
    "tracks",
    "faqs",
    "feedback",
]