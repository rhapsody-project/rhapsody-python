"""Base Achievement model."""

from datetime import datetime
from typing import Any

from sqlalchemy import Column, DateTime, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import declared_attr

from rhapsody_core.shortcode import generate_key
from rhapsody_core.uuid import uuid7


class AchievementMixin:
    """
    Mixin providing achievement/badge fields and behavior.

    This mixin provides gamification capabilities through achievements.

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
    def name(cls) -> Any:
        return Column(String(255), nullable=False)

    @declared_attr
    def description(cls) -> Any:
        return Column(Text, nullable=True)

    @declared_attr
    def icon(cls) -> Any:
        return Column(String(512), nullable=True)

    @declared_attr
    def created(cls) -> Any:
        return Column(DateTime, nullable=False, default=datetime.utcnow)

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__}(id={self.id}, key='{self.key}', name='{self.name}')>"  # type: ignore[attr-defined]


class Achievement(AchievementMixin):
    """
    Abstract base class for achievements/badges.

    Achievements represent accomplishments users can earn.
    Subclasses should define __tablename__ and inherit from Base.
    """

    __abstract__ = True
