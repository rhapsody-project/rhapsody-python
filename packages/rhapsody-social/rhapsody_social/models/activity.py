"""Base Activity model."""

from datetime import datetime
from typing import TYPE_CHECKING, List, Optional

from lorecall_core.shortcode import generate_key
from lorecall_core.uuid import uuid7
from sqlalchemy import BigInteger, Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import declared_attr, relationship

if TYPE_CHECKING:
    from rhapsody_social.models.comment import Comment
    from rhapsody_social.models.content import Content
    from rhapsody_social.models.endorsement import Endorsement


class ActivityMixin:
    """
    Mixin providing activity fields and behavior.

    This mixin can be applied to any SQLAlchemy model to add social
    activity capabilities.

    The consuming model's ``Base`` (via ``BaseModelMeta``) provides the
    ``BigInteger`` primary key automatically.
    """

    @declared_attr
    def uuid(cls):
        return Column(
            UUID(as_uuid=True), nullable=False, unique=True, index=True, default=uuid7
        )

    @declared_attr
    def key(cls):
        return Column(
            String(16), nullable=False, unique=True, index=True, default=generate_key
        )

    @declared_attr
    def text(cls):
        return Column(Text, nullable=True)

    @declared_attr
    def activity_type(cls):
        return Column(String(50), nullable=False, default="post", index=True)

    @declared_attr
    def user_id(cls):
        return Column(BigInteger, ForeignKey("users.id"), nullable=False, index=True)

    @declared_attr
    def source_id(cls):
        """Polymorphic cross-service reference (stored as UUID)."""
        return Column(UUID(as_uuid=True), nullable=True, index=True)

    @declared_attr
    def source_type(cls):
        return Column(String(100), nullable=True)

    @declared_attr
    def content_id(cls):
        """Polymorphic cross-service reference (stored as UUID)."""
        return Column(UUID(as_uuid=True), nullable=True)

    @declared_attr
    def endorsement_count(cls):
        return Column(Integer, nullable=False, default=0)

    @declared_attr
    def share_count(cls):
        return Column(Integer, nullable=False, default=0)

    @declared_attr
    def created(cls):
        return Column(DateTime, nullable=False, default=datetime.utcnow)

    @declared_attr
    def last_modified(cls):
        return Column(
            DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow
        )

    def increment_endorsement_count(self) -> None:
        """Increment the endorsement count."""
        self.endorsement_count += 1

    def increment_share_count(self) -> None:
        """Increment the share count."""
        self.share_count += 1

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__}(id={self.id}, key='{self.key}')>"


class Activity(ActivityMixin):
    """
    Abstract base class for social activities.

    Activities represent user-generated content in a social feed.
    Subclasses should define __tablename__ and inherit from Base.
    """

    __abstract__ = True
