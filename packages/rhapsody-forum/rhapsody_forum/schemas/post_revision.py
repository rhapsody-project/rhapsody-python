"""Post revision schemas."""

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field


class PostRevision(BaseModel):
    """Post revision schema."""

    key: Optional[str] = Field(default=None, description="Short code identifier")
    uuid: Optional[UUID] = Field(default=None, description="UUIDv7 identifier")
    post_key: Optional[str] = Field(default=None, description="Post short code")
    author_id: Optional[str] = Field(default=None, description="Author identifier")
    comment: Optional[str] = Field(default=None, description="Revision comment")
    text: str = Field(description="Revision text")
    created: Optional[datetime] = Field(default=None, description="Created timestamp")


class PostRevisionCreate(BaseModel):
    """Post revision create schema."""

    post_key: Optional[str] = Field(default=None, description="Post short code")
    author_id: Optional[str] = Field(default=None, description="Author identifier")
    comment: Optional[str] = Field(default=None, description="Revision comment")
    text: str = Field(description="Revision text")


class PostRevisionResponse(PostRevision):
    """Post revision response schema."""

    class Config:
        from_attributes = True
