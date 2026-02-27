"""Poll schemas."""

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field


class Poll(BaseModel):
    """Poll schema."""

    key: Optional[str] = Field(default=None, description="Short code identifier")
    uuid: Optional[UUID] = Field(default=None, description="UUIDv7 identifier")
    topic_key: Optional[str] = Field(default=None, description="Topic short code")
    question: str = Field(description="Poll question")
    options: Optional[list[str]] = Field(default=None, description="Poll options")
    votes: Optional[dict[str, int]] = Field(default=None, description="Vote counts")
    multiple_choice: bool = Field(default=False, description="Multiple choice flag")
    closes_at: Optional[datetime] = Field(default=None, description="Closing timestamp")
    created: Optional[datetime] = Field(default=None, description="Created timestamp")


class PollCreate(BaseModel):
    """Poll create schema."""

    topic_key: Optional[str] = Field(default=None, description="Topic short code")
    question: str = Field(description="Poll question")
    options: Optional[list[str]] = Field(default=None, description="Poll options")
    multiple_choice: bool = Field(default=False, description="Multiple choice flag")
    closes_at: Optional[datetime] = Field(default=None, description="Closing timestamp")


class PollResponse(Poll):
    """Poll response schema."""

    class Config:
        from_attributes = True
