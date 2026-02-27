"""Search model for Rhapsody Forum."""

from dataclasses import dataclass
from typing import Optional


@dataclass
class Search:
    """Simple search model."""

    query: Optional[str] = None

    def get_query(self) -> Optional[str]:
        return self.query

    def set_query(self, query: str) -> "Search":
        self.query = query
        return self
