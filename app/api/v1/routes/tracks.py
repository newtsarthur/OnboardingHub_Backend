"""Training tracks endpoints."""
from fastapi import APIRouter, Depends

from app.models.tracks import TracksResponse
from app.services.data_loader import get_data_loader


router = APIRouter(tags=["Tracks"])


@router.get(
    "/tracks",
    response_model=TracksResponse,
    summary="Get training tracks",
    description="Returns all available training tracks with their modules and verification questions.",
)
async def get_tracks(
    data_loader=Depends(get_data_loader),
) -> TracksResponse:
    """Get all training tracks."""
    return data_loader.load_tracks()