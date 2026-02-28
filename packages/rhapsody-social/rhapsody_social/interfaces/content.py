"""Content interface."""

from typing import Optional, Protocol, runtime_checkable
from uuid import UUID


@runtime_checkable
class ContentInterface(Protocol):
    """
    Interface for content that can be attached to activities.

    Content represents media or other attachments like images, videos, or links.
    """

    @property
    def id(self) -> UUID:
        """Get the content's unique identifier."""
        ...

    @property
    def content_type(self) -> str:
        """Get the type of content (e.g., 'image', 'video', 'link')."""
        ...
