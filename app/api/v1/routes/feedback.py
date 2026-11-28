"""Feedback endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status

from app.models.feedback import FeedbackCreate, FeedbackResponse, FeedbackStats
from app.services.feedback_store import get_feedback_store


router = APIRouter(tags=["Feedback"])


@router.post(
    "/feedback",
    response_model=FeedbackResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Submit feedback",
    description="Submit new feedback with rating (1-5), department, and optional comment.",
)
async def submit_feedback(
    feedback: FeedbackCreate,
    feedback_store=Depends(get_feedback_store),
) -> FeedbackResponse:
    """Submit new feedback."""
    try:
        return feedback_store.add_feedback(feedback)
    except OSError as e:
        # Handle Vercel read-only filesystem - fallback to in-memory only
        if "Read-only file system" in str(e) or "EROFS" in str(e):
            # Store in memory only
            import uuid
            from datetime import datetime

            feedback_id = f"fb-{uuid.uuid4().hex[:8]}"
            now = datetime.utcnow()

            record = {
                "id": feedback_id,
                "rating": feedback.rating,
                "department": feedback.department,
                "comment": feedback.comment,
                "submitted_at": now.isoformat() + "Z",
            }

            # Access the internal list directly for in-memory storage
            feedback_store._feedback.append(record)

            return FeedbackResponse(
                id=feedback_id,
                rating=feedback.rating,
                department=feedback.department,
                comment=feedback.comment,
                submitted_at=now,
                message="Feedback recebido com sucesso! (Armazenado em memória - servidor serverless)",
            )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Erro ao salvar feedback",
        )


@router.get(
    "/feedback/stats",
    response_model=FeedbackStats,
    summary="Get feedback statistics",
    description="Returns aggregated feedback statistics including average rating, distribution, and department breakdown.",
)
async def get_feedback_stats(
    feedback_store=Depends(get_feedback_store),
) -> FeedbackStats:
    """Get aggregated feedback statistics."""
    return feedback_store.get_stats()