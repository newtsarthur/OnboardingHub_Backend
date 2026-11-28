"""Training tracks domain models."""
from typing import Optional

from pydantic import BaseModel, Field


class VerificationQuestion(BaseModel):
    """Verification question for a training module."""

    id: str = Field(..., description="Unique identifier for the question")
    question: str = Field(..., description="The verification question text")
    options: list[str] = Field(..., min_length=2, description="Multiple choice options")
    correct_answer: int = Field(..., ge=0, description="Index of the correct option (0-based)")

    model_config = {
        "json_schema_extra": {
            "example": {
                "id": "vq-001",
                "question": "Qual é o prazo padrão para resposta a chamados de prioridade alta?",
                "options": ["4 horas", "8 horas", "24 horas", "48 horas"],
                "correct_answer": 1,
            }
        }
    }


class TrackModule(BaseModel):
    """Individual module within a training track."""

    id: str = Field(..., description="Unique module identifier")
    title: str = Field(..., description="Module title")
    content_markdown: str = Field(..., description="Module content in Markdown format")
    estimated_minutes: int = Field(..., ge=0, description="Estimated completion time in minutes")
    verification_questions: list[VerificationQuestion] = Field(
        default_factory=list, description="Questions to verify understanding"
    )

    model_config = {
        "json_schema_extra": {
            "example": {
                "id": "mod-001",
                "title": "Introdução à Cultura da Empresa",
                "content_markdown": "# Bem-vindo!\n\nNossa cultura baseia-se em...",
                "estimated_minutes": 45,
                "verification_questions": [
                    {
                        "id": "vq-001",
                        "question": "Qual dos seguintes é um valor central?",
                        "options": ["Inovação", "Burocracia", "Hierarquia rígida", "Individualismo"],
                        "correct_answer": 0,
                    }
                ],
            }
        }
    }


class TrainingTrack(BaseModel):
    """Complete training track with modules."""

    id: str = Field(..., description="Unique track identifier")
    title: str = Field(..., description="Track title")
    description: str = Field(..., description="Track description and objectives")
    target_audience: str = Field(..., description="Intended audience (e.g., 'Todos', 'Desenvolvedores', 'Gestores')")
    estimated_total_minutes: int = Field(..., ge=0, description="Total estimated time for all modules")
    modules: list[TrackModule] = Field(default_factory=list, description="Ordered list of modules")

    model_config = {
        "json_schema_extra": {
            "example": {
                "id": "track-001",
                "title": "Onboarding Geral",
                "description": "Trilha obrigatória para todos os novos colaboradores",
                "target_audience": "Todos",
                "estimated_total_minutes": 180,
                "modules": [],
            }
        }
    }


class TracksResponse(BaseModel):
    """Response model for training tracks list."""

    tracks: list[TrainingTrack] = Field(default_factory=list, description="List of available training tracks")