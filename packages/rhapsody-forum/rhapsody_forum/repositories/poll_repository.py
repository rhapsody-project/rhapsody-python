"""Poll repository interface."""

from abc import ABC, abstractmethod
from typing import Any, List, Optional

from ..schemas import Poll


class PollRepository(ABC):
    """Abstract repository interface for polls."""

    @abstractmethod
    def find_one_by_id(self, poll_id: Any) -> Optional[Poll]:
        """Find a poll by ID."""

    @abstractmethod
    def find_by_topic(self, topic_id: Any) -> List[Poll]:
        """Find polls for a topic."""

    @abstractmethod
    def save(self, poll: Poll) -> Poll:
        """Persist a poll."""

    @abstractmethod
    def delete(self, poll_id: Any) -> bool:
        """Delete a poll by ID."""
