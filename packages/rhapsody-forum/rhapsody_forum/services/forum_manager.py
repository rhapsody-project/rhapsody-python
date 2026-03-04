"""Forum manager service."""

from datetime import datetime
from typing import Optional

from ..repositories import ForumRepository, TopicRepository
from ..schemas import Forum, Post, Topic


class ForumManager:
    """Service for forum operations."""

    def __init__(
        self,
        repository: ForumRepository,
        topic_repository: Optional[TopicRepository] = None,
    ) -> None:
        self.repository = repository
        self.topic_repository = topic_repository

    def update_forum_activity_stats(
        self, forum: Forum, topic: Topic, post: Post
    ) -> Forum:
        """Update forum stats based on recent topic/post activity."""
        forum.last_topic_id = topic.id  # type: ignore[attr-defined]
        forum.updated_at = datetime.utcnow()
        forum.last_indexed = datetime.utcnow()
        if self.topic_repository is not None:
            forum.topic_count = self.topic_repository.count_topics_by_forum(forum.id)  # type: ignore[attr-defined]
        return self.repository.save(forum)
