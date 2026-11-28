"""Onboarding overview endpoint - consolidated data for fast frontend loading."""
from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.models.checklist import ChecklistResponse
from app.models.shortcuts import ShortcutsResponse
from app.models.tracks import TracksResponse
from app.models.faqs import FAQsResponse
from app.services.data_loader import get_data_loader


router = APIRouter(tags=["Onboarding"])


class OnboardingOverviewResponse(BaseModel):
    """Consolidated onboarding data for single-call frontend loading."""

    checklist: ChecklistResponse
    shortcuts: ShortcutsResponse
    tracks: TracksResponse
    faqs: FAQsResponse


@router.get(
    "/onboarding/overview",
    response_model=OnboardingOverviewResponse,
    summary="Get complete onboarding overview",
    description="Returns all onboarding data (checklist, shortcuts, tracks, FAQs) in a single call for ultra-fast frontend loading.",
)
async def get_onboarding_overview(
    data_loader=Depends(get_data_loader),
) -> OnboardingOverviewResponse:
    """Get consolidated onboarding data."""
    return OnboardingOverviewResponse(
        checklist=data_loader.load_checklist(),
        shortcuts=data_loader.load_shortcuts(),
        tracks=data_loader.load_tracks(),
        faqs=data_loader.load_faqs(),
    )