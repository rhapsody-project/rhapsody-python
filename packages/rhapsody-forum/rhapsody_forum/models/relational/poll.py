"""Abstract poll models for Rhapsody Forum."""

from datetime import datetime

from sqlalchemy import JSON, Boolean, Column, DateTime, Integer, String
from sqlalchemy.dialects.postgresql import UUID

from rhapsody_core.shortcode import generate_key
from rhapsody_core.uuid import uuid7


class RhapsodyPollBase:
    """Abstract base model for polls."""

    __abstract__ = True

    id = Column(Integer, primary_key=True, autoincrement=True)
    uuid = Column(
        UUID(as_uuid=True), nullable=False, unique=True, index=True, default=uuid7
    )
    key = Column(
        String(16), nullable=False, unique=True, index=True, default=generate_key
    )
    topic_id = Column(Integer, nullable=True)
    question = Column(String(255), nullable=False)
    options = Column(JSON, nullable=True)
    votes = Column(JSON, nullable=True)
    multiple_choice = Column(Boolean, nullable=False, default=False)
    closes_at = Column(DateTime, nullable=True)
    created = Column(DateTime, nullable=False, default=datetime.utcnow)

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(id={self.id}, key='{self.key}', question='{self.question}')"
