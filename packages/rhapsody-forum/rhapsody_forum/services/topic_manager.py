"""Topic manager service."""

from datetime import datetime
from typing import Any, List, Optional

from ..repositories import PostRepository, TopicRepository
from ..schemas import Topic


class TopicManager:
    """Service for topic operations."""

    def __init__(
        self,
        repository: TopicRepository,
        post_repository: Optional[PostRepository] = None,
    ) -> None:
        self.repository = repository
        self.post_repository = post_repository

    def update_counts(self, topic: Topic) -> Topic:
        """Update post and reply counts for a topic."""
        if self.post_repository is None:
            return topic
        posts = self.post_repository.count_posts_by_topic(topic)
        replies = self.post_repository.count_replies_by_topic(topic)
        topic = self.repository.update_post_count(topic, posts)
        topic = self.repository.update_reply_count(topic, replies)
        return topic

    def mark_topic_as_viewed(self, topic: Topic, user: Optional[Any] = None) -> Topic:
        """Mark a topic as viewed by incrementing view count."""
        topic.last_viewed = datetime.utcnow()
        return self.repository.increment_view_count(topic)

    def find_users_by_topic(self, topic: Topic) -> List[Any]:
        """Return users watching or participating in a topic."""
        raise NotImplementedError("Topic user lookup is not implemented.")
