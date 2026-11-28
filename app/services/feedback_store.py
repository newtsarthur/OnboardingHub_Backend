"""Feedback storage service - stores feedback in memory with JSON persistence."""
import json
import os
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any

from app.config import get_settings
from app.models.feedback import FeedbackCreate, FeedbackResponse, FeedbackStats


class FeedbackStore:
    """Service for storing and retrieving feedback with JSON file persistence.

    Handles Vercel's read-only filesystem by falling back to /tmp or in-memory storage.
    """

    def __init__(self, storage_path: str | None = None):
        """Initialize with storage file path."""
        # Determine the best storage path for the environment
        self.storage_path = self._resolve_storage_path(storage_path)
        self._feedback: list[dict[str, Any]] = []
        self._load()

    def _resolve_storage_path(self, storage_path: str | None) -> Path:
        """Resolve the storage path, with fallbacks for serverless environments."""
        if storage_path:
            return Path(storage_path)

        data_dir = Path(get_settings().data_dir)
        primary_path = data_dir / "feedback.json"

        # Check if we can write to the primary path
        try:
            primary_path.parent.mkdir(parents=True, exist_ok=True)
            # Test write permission
            test_file = primary_path.parent / ".write_test"
            test_file.touch()
            test_file.unlink()
            return primary_path
        except (OSError, PermissionError):
            # Fallback to /tmp for serverless environments (Vercel, AWS Lambda, etc.)
            tmp_path = Path("/tmp") / "feedback.json"
            try:
                tmp_path.parent.mkdir(parents=True, exist_ok=True)
                test_file = tmp_path.parent / ".write_test"
                test_file.touch()
                test_file.unlink()
                return tmp_path
            except (OSError, PermissionError):
                # Final fallback: in-memory only (no persistence)
                return None

    def _load(self) -> None:
        """Load feedback from JSON file."""
        if self.storage_path and self.storage_path.exists():
            try:
                with open(self.storage_path, "r", encoding="utf-8") as f:
                    self._feedback = json.load(f)
            except (json.JSONDecodeError, OSError):
                self._feedback = []
        else:
            self._feedback = []

    def _save(self) -> None:
        """Save feedback to JSON file."""
        if self.storage_path is None:
            # In-memory only mode - skip file persistence
            return
        try:
            self.storage_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.storage_path, "w", encoding="utf-8") as f:
                json.dump(self._feedback, f, ensure_ascii=False, indent=2, default=str)
        except (OSError, PermissionError):
            # If save fails, continue with in-memory storage
            pass

    def add_feedback(self, feedback: FeedbackCreate) -> FeedbackResponse:
        """Add new feedback and return confirmation."""
        feedback_id = f"fb-{uuid.uuid4().hex[:8]}"
        now = datetime.utcnow()

        record = {
            "id": feedback_id,
            "rating": feedback.rating,
            "department": feedback.department,
            "comment": feedback.comment,
            "submitted_at": now.isoformat() + "Z",
        }

        self._feedback.append(record)
        self._save()

        return FeedbackResponse(
            id=feedback_id,
            rating=feedback.rating,
            department=feedback.department,
            comment=feedback.comment,
            submitted_at=now,
            message="Feedback recebido com sucesso!",
        )

    def get_all_feedback(self) -> list[FeedbackResponse]:
        """Get all feedback entries."""
        return [
            FeedbackResponse(
                id=item["id"],
                rating=item["rating"],
                department=item["department"],
                comment=item.get("comment"),
                submitted_at=datetime.fromisoformat(item["submitted_at"].replace("Z", "+00:00")),
                message="Feedback recebido com sucesso!",
            )
            for item in self._feedback
        ]

    def get_stats(self) -> FeedbackStats:
        """Get aggregated feedback statistics."""
        if not self._feedback:
            return FeedbackStats(
                total_submissions=0,
                average_rating=0.0,
                rating_distribution={1: 0, 2: 0, 3: 0, 4: 0, 5: 0},
                by_department={},
            )

        total = len(self._feedback)
        rating_sum = sum(item["rating"] for item in self._feedback)
        avg_rating = round(rating_sum / total, 2)

        rating_dist = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
        dept_dist: dict[str, int] = {}

        for item in self._feedback:
            rating_dist[item["rating"]] = rating_dist.get(item["rating"], 0) + 1
            dept = item["department"]
            dept_dist[dept] = dept_dist.get(dept, 0) + 1

        return FeedbackStats(
            total_submissions=total,
            average_rating=avg_rating,
            rating_distribution=rating_dist,
            by_department=dept_dist,
        )


# Global instance
_feedback_store: FeedbackStore | None = None


def get_feedback_store() -> FeedbackStore:
    """Get or create the global feedback store instance."""
    global _feedback_store
    if _feedback_store is None:
        _feedback_store = FeedbackStore()
    return _feedback_store