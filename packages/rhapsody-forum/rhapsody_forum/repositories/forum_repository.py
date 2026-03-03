"""Forum repository interface."""

from abc import ABC, abstractmethod
from typing import Any, List, Optional

from ..schemas import Forum


class ForumRepository(ABC):
    """Abstract repository interface for forums."""

    @abstractmethod
    def find_one_by_id(self, forum_id: Any) -> Optional[Forum]:
        """Find a forum by ID."""
        pass

    @abstractmethod
    def find_all(self) -> List[Forum]:
        """Return all forums."""
        pass

    @abstractmethod
    def save(self, forum: Forum) -> Forum:
        """Persist a forum."""
        pass

    @abstractmethod
    def delete(self, forum_id: Any) -> bool:
        """Delete a forum by ID."""
        pass
