"""Abstract post revision models for Rhapsody Forum."""

from datetime import datetime

from sqlalchemy import Column, DateTime, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID

from rhapsody_core.shortcode import generate_key
from rhapsody_core.uuid import uuid7


class RhapsodyPostRevisionBase:
    """Abstract base model for post revisions."""

    __abstract__ = True

    id = Column(Integer, primary_key=True, autoincrement=True)
    uuid = Column(
        UUID(as_uuid=True), nullable=False, unique=True, index=True, default=uuid7
    )
    key = Column(
        String(16), nullable=False, unique=True, index=True, default=generate_key
    )
    post_id = Column(Integer, nullable=True)
    author_id = Column(String(255), nullable=True)
    comment = Column(String(255), nullable=True)
    text = Column(Text, nullable=False)
    created = Column(DateTime, nullable=False, default=datetime.utcnow)

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(id={self.id}, key='{self.key}', post_id={self.post_id})"
