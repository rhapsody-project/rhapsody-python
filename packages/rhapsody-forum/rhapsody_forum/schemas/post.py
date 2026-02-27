"""Post schemas."""

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field


class Post(BaseModel):
    """Post schema."""

    key: Optional[str] = Field(default=None, description="Short code identifier")
    uuid: Optional[UUID] = Field(default=None, description="UUIDv7 identifier")
    forum_key: Optional[str] = Field(default=None, description="Forum short code")
    topic_key: Optional[str] = Field(default=None, description="Topic short code")
    reply_to_key: Optional[str] = Field(
        default=None, description="Reply-to post short code"
    )
    subject: Optional[str] = Field(default=None, description="Post subject")
    text: str = Field(description="Post text")
    slug: Optional[str] = Field(default=None, description="Post slug")
    approved: bool = Field(default=True, description="Approval flag")
    author_id: Optional[str] = Field(default=None, description="Author identifier")
    created: Optional[datetime] = Field(default=None, description="Created timestamp")
    last_modified: Optional[datetime] = Field(
        default=None, description="Last modified timestamp"
    )
    last_modified_by: Optional[str] = Field(
        default=None, description="Last modified by"
    )
    edit_count: int = Field(default=0, description="Edit count")
    endorsement_count: int = Field(default=0, description="Endorsement count")
    likes: int = Field(default=0, description="Likes")
    score: Optional[int] = Field(default=None, description="Score")
    sort_index: Optional[int] = Field(default=None, description="Sort index")
    attachments: Optional[list[dict[str, str]]] = Field(
        default=None, description="Attachments"
    )


class PostCreate(BaseModel):
    """Post create schema."""

    forum_key: Optional[str] = Field(default=None, description="Forum short code")
    topic_key: Optional[str] = Field(default=None, description="Topic short code")
    reply_to_key: Optional[str] = Field(
        default=None, description="Reply-to post short code"
    )
    subject: Optional[str] = Field(default=None, description="Post subject")
    text: str = Field(description="Post text")
    author_id: Optional[str] = Field(default=None, description="Author identifier")
    attachments: Optional[list[dict[str, str]]] = Field(
        default=None, description="Attachments"
    )


class PostResponse(Post):
    """Post response schema."""

    class Config:
        from_attributes = True
