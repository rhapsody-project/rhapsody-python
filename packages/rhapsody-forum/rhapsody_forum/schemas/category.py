"""Category schemas."""

from datetime import datetime
from typing import Any, Optional
from uuid import UUID

from pydantic import BaseModel, Field


class Category(BaseModel):
    """Category schema."""

    key: Optional[str] = Field(default=None, description="Short code identifier")
    uuid: Optional[UUID] = Field(default=None, description="UUIDv7 identifier")
    forum_key: Optional[str] = Field(default=None, description="Forum short code")
    name: str = Field(description="Category name")
    description: Optional[str] = Field(default=None, description="Category description")
    order: Optional[int] = Field(default=None, description="Display order")
    privacy: str = Field(
        default="social.category.privacy.public",
        description="Privacy setting",
    )
    slug: Optional[str] = Field(default=None, description="Category slug")
    tags: Optional[list[str]] = Field(default=None, description="Category tags")
    created: Optional[datetime] = Field(default=None, description="Created timestamp")
    last_indexed: Optional[datetime] = Field(
        default=None, description="Last indexed timestamp"
    )


class CategoryCreate(BaseModel):
    """Category create schema."""

    forum_key: Optional[str] = Field(default=None, description="Forum short code")
    name: str = Field(description="Category name")
    description: Optional[str] = Field(default=None, description="Category description")
    order: Optional[int] = Field(default=None, description="Display order")
    privacy: str = Field(
        default="social.category.privacy.public",
        description="Privacy setting",
    )
    slug: Optional[str] = Field(default=None, description="Category slug")
    tags: Optional[list[str]] = Field(default=None, description="Category tags")


class CategoryResponse(Category):
    """Category response schema."""

    class Config:
        from_attributes = True
