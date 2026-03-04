"""Base Comment model."""

from datetime import datetime
from typing import Any

from sqlalchemy import BigInteger, Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import declared_attr

from rhapsody_core.shortcode import generate_key
from rhapsody_core.uuid import uuid7


class CommentMixin:
    """
    Mixin providing comment fields and behavior.

    This mixin can be applied to any SQLAlchemy model to add
    comment capabilities.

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
    def text(cls) -> Any:
        return Column(Text, nullable=False)

    @declared_attr
    def user_id(cls) -> Any:
        return Column(BigInteger, ForeignKey("users.id"), nullable=False, index=True)

    @declared_attr
    def parent_id(cls) -> Any:
        """Polymorphic reference to the commented entity (stored as UUID)."""
        return Column(UUID(as_uuid=True), nullable=False, index=True)

    @declared_attr
    def parent_type(cls) -> Any:
        return Column(String(100), nullable=False, index=True)

    @declared_attr
    def endorsement_count(cls) -> Any:
        return Column(Integer, nullable=False, default=0)

    @declared_attr
    def created(cls) -> Any:
        return Column(DateTime, nullable=False, default=datetime.utcnow)

    def increment_endorsement_count(self) -> None:
        """Increment the endorsement count."""
        self.endorsement_count += 1

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__}(id={self.id}, key='{self.key}')>"  # type: ignore[attr-defined]


class Comment(CommentMixin):
    """
    Abstract base class for comments.

    Comments can be attached to any content that supports commenting.
    Subclasses should define __tablename__ and inherit from Base.
    """

    __abstract__ = True
