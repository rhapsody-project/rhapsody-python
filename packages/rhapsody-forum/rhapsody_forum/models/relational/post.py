"""Abstract post models for Rhapsody Forum."""

from datetime import datetime

from sqlalchemy import JSON, Boolean, Column, DateTime, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID

from rhapsody_core.shortcode import generate_key
from rhapsody_core.uuid import uuid7


class RhapsodyPostBase:
    """Abstract base model for posts."""

    __abstract__ = True

    id = Column(Integer, primary_key=True, autoincrement=True)
    uuid = Column(
        UUID(as_uuid=True), nullable=False, unique=True, index=True, default=uuid7
    )
    key = Column(
        String(16), nullable=False, unique=True, index=True, default=generate_key
    )
    forum_id = Column(Integer, nullable=True)
    topic_id = Column(Integer, nullable=True)
    reply_to_id = Column(Integer, nullable=True)
    subject = Column(String(255), nullable=True)
    text = Column(Text, nullable=False)
    slug = Column(String(255), nullable=True, index=True)
    approved = Column(Boolean, nullable=False, default=True)
    author_id = Column(String(255), nullable=True)
    created = Column(DateTime, nullable=False, default=datetime.utcnow)
    last_modified = Column(DateTime, nullable=False, default=datetime.utcnow)
    last_modified_by = Column(String(255), nullable=True)
    edit_count = Column(Integer, nullable=False, default=0)
    endorsement_count = Column(Integer, nullable=False, default=0)
    likes = Column(Integer, nullable=False, default=0)
    score = Column(Integer, nullable=True)
    sort_index = Column(Integer, nullable=True)
    attachments = Column(JSON, nullable=True)

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(id={self.id}, key='{self.key}', subject='{self.subject}')"
