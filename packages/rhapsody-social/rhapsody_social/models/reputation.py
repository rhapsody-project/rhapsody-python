"""Base Reputation model."""

from datetime import datetime

from sqlalchemy import BigInteger, Column, DateTime, ForeignKey, Integer, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import declared_attr

from rhapsody_core.shortcode import generate_key
from rhapsody_core.uuid import uuid7


class ReputationMixin:
    """
    Mixin providing user reputation/karma fields and behavior.

    This mixin tracks a user's standing in the community.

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
    def value(cls):
        return Column(Integer, nullable=False, default=0)

    @declared_attr
    def total_earned(cls):
        return Column(Integer, nullable=False, default=0)

    @declared_attr
    def created(cls):
        return Column(DateTime, nullable=False, default=datetime.utcnow)

    @declared_attr
    def last_modified(cls):
        return Column(
            DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow
        )

    def add(self, amount: int) -> None:
        """Add to the reputation value."""
        self.value += amount
        if amount > 0:
            self.total_earned += amount

    def subtract(self, amount: int) -> None:
        """Subtract from the reputation value."""
        self.value -= amount

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__}(id={self.id}, key='{self.key}', value={self.value})>"


class Reputation(ReputationMixin):
    """
    Abstract base class for user reputation.

    Reputation tracks a user's standing in the community.
    Subclasses should define __tablename__ and inherit from Base.
    """

    __abstract__ = True
