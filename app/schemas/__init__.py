"""API Schemas - Re-exports domain models for API contracts."""
from app.models.checklist import ChecklistItem, ChecklistResponse, ChecklistPhase
from app.models.shortcuts import Shortcut, ShortcutsResponse, ShortcutCategory
from app.models.tracks import (
    TrainingTrack,
    TrackModule,
    VerificationQuestion,
    TracksResponse,
)
from app.models.faqs import FAQ, FAQsResponse, FAQCategory
from app.models.feedback import FeedbackCreate, FeedbackResponse, FeedbackStats

__all__ = [
    # Checklist
    "ChecklistItem",
    "ChecklistResponse",
    "ChecklistPhase",
    # Shortcuts
    "Shortcut",
    "ShortcutsResponse",
    "ShortcutCategory",
    # Tracks
    "TrainingTrack",
    "TrackModule",
    "VerificationQuestion",
    "TracksResponse",
    # FAQs
    "FAQ",
    "FAQsResponse",
    "FAQCategory",
    # Feedback
    "FeedbackCreate",
    "FeedbackResponse",
    "FeedbackStats",
]