"""Topic repository interface."""

from abc import ABC, abstractmethod
from typing import Any, List, Optional

from ..schemas import Topic


class TopicRepository(ABC):
    """Abstract repository interface for topics."""

    @abstractmethod
    def count_topics_by_forum(self, forum_id: Any) -> int:
        """Count topics by forum."""
        pass

    @abstractmethod
    def find_all_by_forum(self, forum_id: Any) -> List[Topic]:
        """Find all topics for a forum."""
        pass

    @abstractmethod
    def find_by_forum(
        self,
        forum_id: Any,
        category_id: Optional[Any] = None,
        limit: Optional[int] = None,
        offset: int = 0,
    ) -> List[Topic]:
        """Find topics for a forum, optionally filtered by category."""
        pass

    @abstractmethod
    def find_by_title_search(self, query: str) -> List[Topic]:
        """Find topics by title search."""
        pass

    @abstractmethod
    def find_one_by_category_and_slug(
        self, category_id: Any, slug: str
    ) -> Optional[Topic]:
        """Find a topic by category and slug."""
        pass

    @abstractmethod
    def find_one_by_id(self, topic_id: Any) -> Optional[Topic]:
        """Find a topic by ID."""
        pass

    @abstractmethod
    def find_one_by_slug(self, slug: str) -> Optional[Topic]:
        """Find a topic by slug."""
        pass

    @abstractmethod
    def increment_view_count(self, topic: Topic) -> Topic:
        """Increment view count for a topic."""
        pass

    @abstractmethod
    def update_post_count(self, topic: Topic, posts: int) -> Topic:
        """Update post count for a topic."""
        pass

    @abstractmethod
    def update_reply_count(self, topic: Topic, replies: int) -> Topic:
        """Update reply count for a topic."""
        pass

    @abstractmethod
    def save(self, topic: Topic) -> Topic:
        """Persist a topic."""
        pass
