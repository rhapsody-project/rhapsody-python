"""Abstract topic models for Rhapsody Forum."""

from datetime import datetime

from sqlalchemy import JSON, Boolean, Column, DateTime, Integer, String
from sqlalchemy.dialects.postgresql import UUID

from rhapsody_core.shortcode import generate_key
from rhapsody_core.uuid import uuid7


class RhapsodyTopicBase:
    """Abstract base model for topics."""

    __abstract__ = True

    id = Column(Integer, primary_key=True, autoincrement=True)
    uuid = Column(
        UUID(as_uuid=True), nullable=False, unique=True, index=True, default=uuid7
    )
    key = Column(
        String(16), nullable=False, unique=True, index=True, default=generate_key
    )
    forum_id = Column(Integer, nullable=True)
    category_id = Column(Integer, nullable=True)
    poll_id = Column(Integer, nullable=True)
    post_id = Column(Integer, nullable=True)
    last_post_id = Column(Integer, nullable=True)
    title = Column(String(255), nullable=False)
    slug = Column(String(255), nullable=True, index=True)
    type = Column(String(50), nullable=True)
    tags = Column(JSON, nullable=True)
    approved = Column(Boolean, nullable=False, default=True)
    locked = Column(Boolean, nullable=False, default=False)
    pinned = Column(Boolean, nullable=False, default=False)
    reported = Column(Boolean, nullable=False, default=False)
    promotion_days = Column(Integer, nullable=True)
    post_count = Column(Integer, nullable=False, default=0)
    reply_count = Column(Integer, nullable=False, default=0)
    view_count = Column(Integer, nullable=False, default=0)
    created = Column(DateTime, nullable=False, default=datetime.utcnow)
    last_updated = Column(DateTime, nullable=False, default=datetime.utcnow)
    last_viewed = Column(DateTime, nullable=True)
    user_id = Column(String(255), nullable=True)

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(id={self.id}, key='{self.key}', title='{self.title}')"
