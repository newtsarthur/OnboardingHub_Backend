"""Shortcuts endpoints."""
from fastapi import APIRouter, Depends

from app.models.shortcuts import ShortcutsResponse
from app.services.data_loader import get_data_loader


router = APIRouter(tags=["Shortcuts"])


@router.get(
    "/shortcuts",
    response_model=ShortcutsResponse,
    summary="Get corporate shortcuts",
    description="Returns the list of corporate shortcuts/links organized by category.",
)
async def get_shortcuts(
    data_loader=Depends(get_data_loader),
) -> ShortcutsResponse:
    """Get all corporate shortcuts."""
    return data_loader.load_shortcuts()