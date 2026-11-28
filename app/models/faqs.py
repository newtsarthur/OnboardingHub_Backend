"""FAQs domain models."""
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class FAQCategory(str, Enum):
    """Categories for FAQs."""

    GENERAL = "Geral"
    IT = "TI / Sistemas"
    HR = "RH / Benefícios"
    POLICIES = "Políticas / Conduta"
    TOOLS = "Ferramentas"
    SECURITY = "Segurança"


class FAQ(BaseModel):
    """Frequently asked question model."""

    id: str = Field(..., description="Unique identifier")
    question: str = Field(..., description="The question text")
    answer: str = Field(..., description="Answer in Markdown format")
    category: FAQCategory = Field(..., description="FAQ category for filtering")
    tags: list[str] = Field(default_factory=list, description="Search tags")
    order: int = Field(default=0, description="Display order within category")

    model_config = {
        "json_schema_extra": {
            "example": {
                "id": "faq-001",
                "question": "Como acesso o VPN da empresa?",
                "answer": "Para acessar o VPN:\n1. Baixe o cliente Cisco AnyConnect...\n2. Use suas credenciais corporativas...",
                "category": "TI / Sistemas",
                "tags": ["vpn", "acesso remoto", "rede"],
                "order": 1,
            }
        }
    }


class FAQsResponse(BaseModel):
    """Response model for FAQs list."""

    faqs: list[FAQ] = Field(default_factory=list, description="List of frequently asked questions")