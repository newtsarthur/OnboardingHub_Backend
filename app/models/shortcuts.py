"""Shortcuts domain models."""
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field, HttpUrl


class ShortcutCategory(str, Enum):
    """Categories for shortcuts."""

    IT_SUPPORT = "TI / Suporte"
    HR = "RH"
    CONDUCT = "Conduta / Compliance"
    TOOLS = "Ferramentas"
    COMMUNICATION = "Comunicação"
    OTHER = "Outros"


class Shortcut(BaseModel):
    """Corporate shortcut/link model."""

    id: str = Field(..., description="Unique identifier")
    name: str = Field(..., description="Display name of the shortcut")
    description: str = Field(..., description="Brief description of what this shortcut provides access to")
    url: HttpUrl = Field(..., description="Target URL")
    category: ShortcutCategory = Field(..., description="Category for grouping")
    icon_name: str = Field(..., description="Icon identifier for frontend (e.g., lucide icon name)")

    model_config = {
        "json_schema_extra": {
            "example": {
                "id": "shortcut-001",
                "name": "Portal de Chamados TI",
                "description": "Abra chamados para suporte técnico, acesso a sistemas, hardware, etc.",
                "url": "https://chamados.empresa.com",
                "category": "TI / Suporte",
                "icon_name": "headphones",
            }
        }
    }


class ShortcutsResponse(BaseModel):
    """Response model for shortcuts list."""

    shortcuts: list[Shortcut] = Field(default_factory=list, description="List of corporate shortcuts")