"""Checklist domain models."""
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class ChecklistPhase(str, Enum):
    """Onboarding checklist phases."""

    DAY_1 = "Dia 1"
    WEEK_1 = "Semana 1"
    MONTH_1 = "Mês 1"


class ChecklistItem(BaseModel):
    """Individual checklist task item."""

    id: str = Field(..., description="Unique identifier for the task")
    title: str = Field(..., description="Task title")
    description: str = Field(..., description="Detailed task description")
    phase: ChecklistPhase = Field(..., description="Onboarding phase this task belongs to")
    estimated_minutes: int = Field(..., ge=0, description="Estimated time to complete in minutes")
    required: bool = Field(default=True, description="Whether this task is mandatory")

    model_config = {
        "json_schema_extra": {
            "example": {
                "id": "task-001",
                "title": "Configurar e-mail corporativo",
                "description": "Acessar o portal de e-mail e configurar assinatura, resposta automática e encaminhamentos.",
                "phase": "Dia 1",
                "estimated_minutes": 30,
                "required": True,
            }
        }
    }


class ChecklistResponse(BaseModel):
    """Response model for checklist grouped by phase."""

    day_1: list[ChecklistItem] = Field(default_factory=list, description="Tasks for Day 1")
    week_1: list[ChecklistItem] = Field(default_factory=list, description="Tasks for Week 1")
    month_1: list[ChecklistItem] = Field(default_factory=list, description="Tasks for Month 1")

    model_config = {
        "json_schema_extra": {
            "example": {
                "day_1": [
                    {
                        "id": "task-001",
                        "title": "Configurar e-mail corporativo",
                        "description": "Acessar o portal de e-mail e configurar assinatura...",
                        "phase": "Dia 1",
                        "estimated_minutes": 30,
                        "required": True,
                    }
                ],
                "week_1": [],
                "month_1": [],
            }
        }
    }