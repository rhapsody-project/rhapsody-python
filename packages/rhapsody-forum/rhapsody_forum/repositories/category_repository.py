"""Category repository interface."""

from abc import ABC, abstractmethod
from typing import Any, List, Optional

from ..schemas import Category


class CategoryRepository(ABC):
    """Abstract repository interface for categories."""

    @abstractmethod
    def find_one_by_id(self, category_id: Any) -> Optional[Category]:
        """Find a category by ID."""
        pass

    @abstractmethod
    def find_by_forum(self, forum_id: Any) -> List[Category]:
        """Find categories for a forum."""
        pass

    @abstractmethod
    def save(self, category: Category) -> Category:
        """Persist a category."""
        pass

    @abstractmethod
    def delete(self, category_id: Any) -> bool:
        """Delete a category by ID."""
        pass
