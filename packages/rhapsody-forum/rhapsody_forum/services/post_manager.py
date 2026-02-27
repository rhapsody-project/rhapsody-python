"""Post manager service."""

from typing import Optional

from ..repositories import PostRepository
from ..schemas import Post, Topic


class PostManager:
    """Service for post operations."""

    def __init__(self, repository: PostRepository) -> None:
        self.repository = repository

    def create_post(self) -> Post:
        """Create a new post instance."""
        return self.repository.create_new_post()

    def save_post(self, post: Post) -> Post:
        """Persist a post."""
        return self.repository.save(post)

    def count_posts_by_topic(self, topic: Topic) -> int:
        """Count posts for a topic."""
        return self.repository.count_posts_by_topic(topic)

    def count_replies_by_topic(self, topic: Topic) -> int:
        """Count replies for a topic."""
        return self.repository.count_replies_by_topic(topic)

    def find_by_topic(
        self, topic: Topic, limit: Optional[int] = None, offset: int = 0
    ) -> list[Post]:
        """Find posts by topic."""
        return self.repository.find_by_topic(topic, limit=limit, offset=offset)
