"""Base Profile model."""

from datetime import datetime
from typing import List

from lorecall_core.shortcode import generate_key
from lorecall_core.uuid import uuid7
from sqlalchemy import BigInteger, Column, DateTime, ForeignKey, String
from sqlalchemy.dialects.postgresql import ARRAY, UUID
from sqlalchemy.orm import declared_attr

from rhapsody_social.interfaces.activity import ActivitySourceInterface


class ProfileMixin:
    """
    Mixin providing user social profile fields and behavior.

    This mixin tracks a user's social presence and following relationships.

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
    def user_id(cls):
        return Column(
            BigInteger,
            ForeignKey("users.id"),
            nullable=False,
            unique=True,
            index=True,
        )

    @declared_attr
    def following(cls):
        """UUIDs of followed entities (cross-service references)."""
        return Column(ARRAY(UUID(as_uuid=True)), nullable=True, default=list)

    @declared_attr
    def created(cls):
        return Column(DateTime, nullable=False, default=datetime.utcnow)

    @declared_attr
    def last_modified(cls):
        return Column(
            DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow
        )

    def follow(self, source: ActivitySourceInterface) -> None:
        """Follow an activity source."""
        if self.following is None:
            self.following = []
        if source.uuid not in self.following:
            self.following = [*self.following, source.uuid]

    def unfollow(self, source_uuid: "UUID") -> None:
        """Unfollow an activity source."""
        if self.following and source_uuid in self.following:
            self.following = [sid for sid in self.following if sid != source_uuid]

    def is_following(self, source_uuid: "UUID") -> bool:
        """Check if following a specific source."""
        return self.following is not None and source_uuid in self.following

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__}(id={self.id}, key='{self.key}')>"


class Profile(ProfileMixin):
    """
    Abstract base class for user social profiles.

    Profiles track a user's social presence and following relationships.
    Subclasses should define __tablename__ and inherit from Base.
    """

    __abstract__ = True
