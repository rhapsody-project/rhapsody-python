"""Event constants and payloads for Rhapsody Forum."""

from dataclasses import dataclass
from typing import Any, Optional


class RhapsodyForumEvents:
    """Event names matching the PHP RhapsodyForumEvents constants."""

    NEW_TOPIC = "rhapsody.forum.event.topic.new"
    POST_EDITED = "rhapsody.forum.event.post.edited"
    REPLY_TO_TOPIC = "rhapsody.forum.event.topic.reply"
    VIEW_TOPIC = "rhapsody.forum.event.topic.view"


@dataclass
class TopicEvent:
    """Event payload for topic-related actions."""

    topic: Any
    post: Optional[Any] = None
    user: Optional[Any] = None
    forum: Optional[Any] = None


@dataclass
class PostEvent:
    """Event payload for post-related actions."""

    post: Any
    topic: Optional[Any] = None
    user: Optional[Any] = None
    forum: Optional[Any] = None
