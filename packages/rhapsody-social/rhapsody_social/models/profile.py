"""Base Profile model."""

from datetime import datetime
from typing import Any
from uuid import UUID as StdUUID

from sqlalchemy import BigInteger, Column, DateTime, ForeignKey, String
from sqlalchemy.dialects.postgresql import ARRAY, UUID
from sqlalchemy.orm import declared_attr

from rhapsody_core.shortcode import generate_key
from rhapsody_core.uuid import uuid7
from rhapsody_social.interfaces.activity import ActivitySourceInterface


class ProfileMixin:
    """
    Mixin providing user social profile fields and behavior.

    This mixin tracks a user's social presence and following relationships.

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
    def user_id(cls) -> Any:
        return Column(
            BigInteger,
            ForeignKey("users.id"),
            nullable=False,
            unique=True,
            index=True,
        )

    @declared_attr
    def following(cls) -> Any:
        """UUIDs of followed entities (cross-service references)."""
        return Column(ARRAY(UUID(as_uuid=True)), nullable=True, default=list)

    @declared_attr
    def created(cls) -> Any:
        return Column(DateTime, nullable=False, default=datetime.utcnow)

    @declared_attr
    def last_modified(cls) -> Any:
        return Column(
            DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow
        )

    def follow(self, source: ActivitySourceInterface) -> None:
        """Follow an activity source."""
        if self.following is None:
            self.following = []
        if source.uuid not in self.following:  # type: ignore[attr-defined]
            self.following = [*self.following, source.uuid]  # type: ignore[attr-defined]

    def unfollow(self, source_uuid: StdUUID) -> None:
        """Unfollow an activity source."""
        if self.following and source_uuid in self.following:
            self.following = [sid for sid in self.following if sid != source_uuid]

    def is_following(self, source_uuid: StdUUID) -> bool:
        """Check if following a specific source."""
        return self.following is not None and source_uuid in self.following

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__}(id={self.id}, key='{self.key}')>"  # type: ignore[attr-defined]


class Profile(ProfileMixin):
    """
    Abstract base class for user social profiles.

    Profiles track a user's social presence and following relationships.
    Subclasses should define __tablename__ and inherit from Base.
    """

    __abstract__ = True
