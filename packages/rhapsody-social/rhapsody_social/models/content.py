"""Base Content model."""

from datetime import datetime
from typing import Any

from sqlalchemy import Column, DateTime, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import declared_attr

from rhapsody_core.shortcode import generate_key
from rhapsody_core.uuid import uuid7


class ContentMixin:
    """
    Mixin providing content fields and behavior.

    This mixin provides the base for content that can be attached to activities.

    The consuming model's ``Base`` (via ``BaseModelMeta``) provides the
    ``BigInteger`` primary key automatically.
    """

    @declared_attr
    def uuid(cls) -> Any:
        return Column(
            UUID(as_uuid=True), nullable=False, unique=True, index=True, default=uuid7
        )

    @declared_attr
    def key(cls) -> Any:
        return Column(
            String(16), nullable=False, unique=True, index=True, default=generate_key
        )

    @declared_attr
    def content_type(cls) -> Any:
        return Column(String(50), nullable=False, index=True)

    @declared_attr
    def created(cls) -> Any:
        return Column(DateTime, nullable=False, default=datetime.utcnow)

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__}(id={self.id}, key='{self.key}')>"  # type: ignore[attr-defined]


class Content(ContentMixin):
    """
    Abstract base class for content.

    Content represents media or attachments like images, videos, or links.
    Subclasses should define __tablename__ and inherit from Base.
    """

    __abstract__ = True
