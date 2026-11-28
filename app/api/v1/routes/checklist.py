"""Checklist endpoints."""
from fastapi import APIRouter, Depends

from app.models.checklist import ChecklistResponse
from app.services.data_loader import get_data_loader


router = APIRouter(tags=["Checklist"])


@router.get(
    "/checklist",
    response_model=ChecklistResponse,
    summary="Get onboarding checklist",
    description="Returns the complete onboarding checklist grouped by phase (Day 1, Week 1, Month 1).",
)
async def get_checklist(
    data_loader=Depends(get_data_loader),
) -> ChecklistResponse:
    """Get onboarding checklist grouped by phase."""
    return data_loader.load_checklist()