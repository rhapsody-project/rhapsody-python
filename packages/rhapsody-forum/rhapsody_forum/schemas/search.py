"""Search schemas."""

from typing import Optional

from pydantic import BaseModel, Field


class Search(BaseModel):
    """Search schema."""

    query: Optional[str] = Field(default=None, description="Search query")
