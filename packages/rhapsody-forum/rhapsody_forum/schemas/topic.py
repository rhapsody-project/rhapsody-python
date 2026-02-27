"""Topic schemas."""

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field


class Topic(BaseModel):
    """Topic schema."""

    key: Optional[str] = Field(default=None, description="Short code identifier")
    uuid: Optional[UUID] = Field(default=None, description="UUIDv7 identifier")
    forum_key: Optional[str] = Field(default=None, description="Forum short code")
    category_key: Optional[str] = Field(default=None, description="Category short code")
    poll_key: Optional[str] = Field(default=None, description="Poll short code")
    post_key: Optional[str] = Field(default=None, description="Root post short code")
    last_post_key: Optional[str] = Field(
        default=None, description="Last post short code"
    )
    title: str = Field(description="Topic title")
    slug: Optional[str] = Field(default=None, description="Topic slug")
    type: Optional[str] = Field(default=None, description="Topic type")
    tags: Optional[list[str]] = Field(default=None, description="Topic tags")
    approved: bool = Field(default=True, description="Approval flag")
    locked: bool = Field(default=False, description="Locked flag")
    pinned: bool = Field(default=False, description="Pinned flag")
    reported: bool = Field(default=False, description="Reported flag")
    promotion_days: Optional[int] = Field(default=None, description="Promotion days")
    post_count: int = Field(default=0, description="Post count")
    reply_count: int = Field(default=0, description="Reply count")
    view_count: int = Field(default=0, description="View count")
    created: Optional[datetime] = Field(default=None, description="Created timestamp")
    last_updated: Optional[datetime] = Field(
        default=None, description="Last updated timestamp"
    )
    last_viewed: Optional[datetime] = Field(
        default=None, description="Last viewed timestamp"
    )
    user_id: Optional[str] = Field(default=None, description="User identifier")


class TopicCreate(BaseModel):
    """Topic create schema."""

    forum_key: Optional[str] = Field(default=None, description="Forum short code")
    category_key: Optional[str] = Field(default=None, description="Category short code")
    title: str = Field(description="Topic title")
    text: Optional[str] = Field(default=None, description="Initial post text")
    slug: Optional[str] = Field(default=None, description="Topic slug")
    type: Optional[str] = Field(default=None, description="Topic type")
    tags: Optional[list[str]] = Field(default=None, description="Topic tags")
    user_id: Optional[str] = Field(default=None, description="User identifier")


class TopicResponse(Topic):
    """Topic response schema."""

    class Config:
        from_attributes = True
