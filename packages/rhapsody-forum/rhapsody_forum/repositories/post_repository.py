"""Post repository interface."""

from abc import ABC, abstractmethod
from typing import Any, List, Optional

from ..schemas import Post, Topic


class PostRepository(ABC):
    """Abstract repository interface for posts."""

    @abstractmethod
    def count_posts_by_topic(self, topic: Topic) -> int:
        """Count posts for a topic."""
        pass

    @abstractmethod
    def count_replies_by_topic(self, topic: Topic) -> int:
        """Count replies for a topic."""
        pass

    @abstractmethod
    def find_by_topic(
        self, topic: Topic, limit: Optional[int] = None, offset: int = 0
    ) -> List[Post]:
        """Find posts for a topic."""
        pass

    @abstractmethod
    def find_next_by_post(self, post: Post) -> Optional[Post]:
        """Find the post following the given post."""
        pass

    @abstractmethod
    def find_one_by_id(self, post_id: Any) -> Optional[Post]:
        """Find a post by ID."""
        pass

    @abstractmethod
    def find_position_by_topic_and_post(
        self, topic: Topic, post: Post
    ) -> Optional[int]:
        """Find the position of a post in a topic."""
        pass

    @abstractmethod
    def find_previous_by_post(self, post: Post) -> Optional[Post]:
        """Find the post preceding the given post."""
        pass

    @abstractmethod
    def find_recent_by_topic(
        self, topic: Topic, limit: Optional[int] = None
    ) -> List[Post]:
        """Find recent posts for a topic."""
        pass

    @abstractmethod
    def search(self, query: str) -> List[Post]:
        """Search posts by query."""
        pass

    @abstractmethod
    def create_new_post(self) -> Post:
        """Create a new post instance."""
        pass

    @abstractmethod
    def save(self, post: Post) -> Post:
        """Persist a post."""
        pass
