"""FAQs endpoints."""
from typing import Optional

from fastapi import APIRouter, Depends, Query

from app.models.faqs import FAQsResponse, FAQCategory
from app.services.data_loader import get_data_loader


router = APIRouter(tags=["FAQs"])


@router.get(
    "/faqs",
    response_model=FAQsResponse,
    summary="Get FAQs",
    description="Returns all FAQs with optional search and category filtering.",
)
async def get_faqs(
    search: Optional[str] = Query(None, description="Search term to filter FAQs by question, answer, or tags"),
    category: Optional[FAQCategory] = Query(None, description="Filter FAQs by category"),
    data_loader=Depends(get_data_loader),
) -> FAQsResponse:
    """Get FAQs with optional filtering."""
    faqs_response = data_loader.load_faqs()
    faqs = faqs_response.faqs

    if search:
        search_lower = search.lower()
        faqs = [
            faq for faq in faqs
            if search_lower in faq.question.lower()
            or search_lower in faq.answer.lower()
            or any(search_lower in tag.lower() for tag in faq.tags)
        ]

    if category:
        faqs = [faq for faq in faqs if faq.category == category]

    return FAQsResponse(faqs=faqs)