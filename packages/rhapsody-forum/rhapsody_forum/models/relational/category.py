"""Abstract category models for Rhapsody Forum."""

from datetime import datetime

from sqlalchemy import JSON, Column, DateTime, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID

from rhapsody_core.shortcode import generate_key
from rhapsody_core.uuid import uuid7


class RhapsodyCategoryBase:
    """Abstract base model for categories."""

    __abstract__ = True

    id = Column(Integer, primary_key=True, autoincrement=True)
    uuid = Column(
        UUID(as_uuid=True), nullable=False, unique=True, index=True, default=uuid7
    )
    key = Column(
        String(16), nullable=False, unique=True, index=True, default=generate_key
    )
    forum_id = Column(Integer, nullable=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    order = Column(Integer, nullable=True)
    privacy = Column(
        String(100), nullable=False, default="social.category.privacy.public"
    )
    slug = Column(String(255), nullable=True, index=True)
    tags = Column(JSON, nullable=True)
    created = Column(DateTime, nullable=False, default=datetime.utcnow)
    last_indexed = Column(DateTime, nullable=False, default=datetime.utcnow)

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(id={self.id}, key='{self.key}', name='{self.name}')"
