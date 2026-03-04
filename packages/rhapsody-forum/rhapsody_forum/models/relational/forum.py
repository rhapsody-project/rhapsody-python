"""Abstract forum models for Rhapsody Forum."""

from datetime import datetime

from sqlalchemy import Boolean, Column, DateTime, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID

from rhapsody_core.shortcode import generate_key
from rhapsody_core.uuid import uuid7


class RhapsodyForumBase:
    """Abstract base model for forums."""

    __abstract__ = True

    id = Column(Integer, primary_key=True, autoincrement=True)
    uuid = Column(
        UUID(as_uuid=True), nullable=False, unique=True, index=True, default=uuid7
    )
    key = Column(
        String(16), nullable=False, unique=True, index=True, default=generate_key
    )
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    order = Column(Integer, nullable=True)
    privacy = Column(String(100), nullable=False, default="forum.forum.privacy.public")
    enabled = Column(Boolean, nullable=False, default=True)
    topic_count = Column(Integer, nullable=False, default=0)
    last_topic_id = Column(Integer, nullable=True)
    last_indexed = Column(DateTime, nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    @property
    def context_type(self) -> str:
        return "forum"

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(id={self.id}, key='{self.key}', name='{self.name}')"
