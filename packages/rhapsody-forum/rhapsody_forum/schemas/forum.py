"""Forum schemas."""

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field


class Forum(BaseModel):
    """Forum schema."""

    key: Optional[str] = Field(default=None, description="Short code identifier")
    uuid: Optional[UUID] = Field(default=None, description="UUIDv7 identifier")
    name: str = Field(description="Forum name")
    description: Optional[str] = Field(default=None, description="Forum description")
    order: Optional[int] = Field(default=None, description="Display order")
    privacy: str = Field(
        default="forum.forum.privacy.public",
        description="Privacy setting",
    )
    enabled: bool = Field(default=True, description="Whether the forum is enabled")
    topic_count: int = Field(default=0, description="Number of topics")
    last_topic_id: Optional[int] = Field(default=None, description="Last topic ID")
    last_indexed: Optional[datetime] = Field(
        default=None, description="Last indexed timestamp"
    )
    created_at: Optional[datetime] = Field(
        default=None, description="Created timestamp"
    )
    updated_at: Optional[datetime] = Field(
        default=None, description="Updated timestamp"
    )

    def is_enabled(self) -> bool:
        return self.enabled


class ForumCreate(BaseModel):
    """Forum create schema."""

    name: str = Field(description="Forum name")
    description: Optional[str] = Field(default=None, description="Forum description")
    order: Optional[int] = Field(default=None, description="Display order")
    privacy: str = Field(
        default="forum.forum.privacy.public",
        description="Privacy setting",
    )
    enabled: bool = Field(default=True, description="Whether the forum is enabled")


class ForumResponse(Forum):
    """Forum response schema."""

    class Config:
        from_attributes = True
