"""Data loading service - loads JSON data files into memory."""
import json
import os
from pathlib import Path
from typing import Any

from app.config import get_settings
from app.models.checklist import ChecklistItem, ChecklistPhase, ChecklistResponse
from app.models.shortcuts import Shortcut, ShortcutsResponse
from app.models.tracks import TrainingTrack, TracksResponse
from app.models.faqs import FAQ, FAQsResponse


class DataLoader:
    """Service for loading and caching data from JSON files."""

    def __init__(self, data_dir: str | None = None):
        """Initialize with data directory path."""
        self.data_dir = Path(data_dir or get_settings().data_dir)
        self._checklist_cache: ChecklistResponse | None = None
        self._shortcuts_cache: ShortcutsResponse | None = None
        self._tracks_cache: TracksResponse | None = None
        self._faqs_cache: FAQsResponse | None = None

    def _load_json(self, filename: str) -> list[dict[str, Any]]:
        """Load and parse a JSON file."""
        file_path = self.data_dir / filename
        if not file_path.exists():
            return []
        with open(file_path, "r", encoding="utf-8") as f:
            return json.load(f)

    def load_checklist(self) -> ChecklistResponse:
        """Load checklist items grouped by phase."""
        if self._checklist_cache is not None:
            return self._checklist_cache

        raw_data = self._load_json("checklist.json")
        items = [ChecklistItem(**item) for item in raw_data]

        response = ChecklistResponse(
            day_1=[item for item in items if item.phase == ChecklistPhase.DAY_1],
            week_1=[item for item in items if item.phase == ChecklistPhase.WEEK_1],
            month_1=[item for item in items if item.phase == ChecklistPhase.MONTH_1],
        )
        self._checklist_cache = response
        return response

    def load_shortcuts(self) -> ShortcutsResponse:
        """Load all shortcuts."""
        if self._shortcuts_cache is not None:
            return self._shortcuts_cache

        raw_data = self._load_json("shortcuts.json")
        shortcuts = [Shortcut(**item) for item in raw_data]
        response = ShortcutsResponse(shortcuts=shortcuts)
        self._shortcuts_cache = response
        return response

    def load_tracks(self) -> TracksResponse:
        """Load all training tracks with modules."""
        if self._tracks_cache is not None:
            return self._tracks_cache

        raw_data = self._load_json("tracks.json")
        tracks = [TrainingTrack(**item) for item in raw_data]
        response = TracksResponse(tracks=tracks)
        self._tracks_cache = response
        return response

    def load_faqs(self) -> FAQsResponse:
        """Load all FAQs."""
        if self._faqs_cache is not None:
            return self._faqs_cache

        raw_data = self._load_json("faqs.json")
        faqs = [FAQ(**item) for item in raw_data]
        response = FAQsResponse(faqs=faqs)
        self._faqs_cache = response
        return response

    def reload_all(self) -> None:
        """Clear all caches to force reload on next access."""
        self._checklist_cache = None
        self._shortcuts_cache = None
        self._tracks_cache = None
        self._faqs_cache = None


# Global instance
_data_loader: DataLoader | None = None


def get_data_loader() -> DataLoader:
    """Get or create the global data loader instance."""
    global _data_loader
    if _data_loader is None:
        _data_loader = DataLoader()
    return _data_loader