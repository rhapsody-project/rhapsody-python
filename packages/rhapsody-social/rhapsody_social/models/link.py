"""Base Link model."""

from datetime import datetime
from typing import List, Optional

from lorecall_core.shortcode import generate_key
from lorecall_core.uuid import uuid7
from sqlalchemy import Column, DateTime, String, Text
from sqlalchemy.dialects.postgresql import ARRAY, UUID
from sqlalchemy.orm import declared_attr


class LinkMixin:
    """
    Mixin providing link fields and behavior.

    This mixin provides fields for shareable URL links with preview metadata.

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
    def url(cls):
        return Column(String(2048), nullable=False)

    @declared_attr
    def summary(cls):
        return Column(Text, nullable=True)

    @declared_attr
    def preview_images(cls):
        return Column(ARRAY(String), nullable=True, default=list)

    @declared_attr
    def link_type(cls):
        return Column(String(50), nullable=True)

    @declared_attr
    def created(cls):
        return Column(DateTime, nullable=False, default=datetime.utcnow)

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__}(id={self.id}, key='{self.key}')>"


class Link(LinkMixin):
    """
    Abstract base class for shareable links.

    Links represent URLs that can be shared in activities.
    Subclasses should define __tablename__ and inherit from Base.
    """

    __abstract__ = True
