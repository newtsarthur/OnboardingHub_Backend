"""Feedback domain models."""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, field_validator


class FeedbackCreate(BaseModel):
    """Input model for submitting feedback."""

    rating: int = Field(..., ge=1, le=5, description="Rating from 1 to 5")
    department: str = Field(..., min_length=1, max_length=100, description="Department/sector of the submitter")
    comment: Optional[str] = Field(default=None, max_length=2000, description="Optional comment or suggestion")

    @field_validator("department")
    @classmethod
    def validate_department(cls, v: str) -> str:
        """Normalize department name."""
        return v.strip().title()

    model_config = {
        "json_schema_extra": {
            "example": {
                "rating": 5,
                "department": "Engenharia",
                "comment": "Ferramenta muito útil para onboarding! O checklist ajudou muito no primeiro dia.",
            }
        }
    }


class FeedbackResponse(BaseModel):
    """Response model for submitted feedback."""

    id: str = Field(..., description="Unique feedback identifier")
    rating: int = Field(..., description="Rating from 1 to 5")
    department: str = Field(..., description="Department of submitter")
    comment: Optional[str] = Field(default=None, description="Optional comment")
    submitted_at: datetime = Field(..., description="Submission timestamp")
    message: str = Field(default="Feedback recebido com sucesso!", description="Confirmation message")

    model_config = {
        "json_schema_extra": {
            "example": {
                "id": "fb-abc123",
                "rating": 5,
                "department": "Engenharia",
                "comment": "Ferramenta muito útil!",
                "submitted_at": "2026-01-15T10:30:00Z",
                "message": "Feedback recebido com sucesso!",
            }
        }
    }


class FeedbackStats(BaseModel):
    """Aggregated feedback statistics."""

    total_submissions: int = Field(..., description="Total number of feedback submissions")
    average_rating: float = Field(..., description="Average rating (1-5)")
    rating_distribution: dict[int, int] = Field(..., description="Count per rating value")
    by_department: dict[str, int] = Field(..., description="Submission count per department")

    model_config = {
        "json_schema_extra": {
            "example": {
                "total_submissions": 42,
                "average_rating": 4.3,
                "rating_distribution": {1: 1, 2: 2, 3: 5, 4: 12, 5: 22},
                "by_department": {"Engenharia": 15, "RH": 8, "Vendas": 10, "Marketing": 9},
            }
        }
    }