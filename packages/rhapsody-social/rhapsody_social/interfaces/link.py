"""Link interface."""

from typing import List, Optional, Protocol, runtime_checkable
from uuid import UUID


@runtime_checkable
class LinkInterface(Protocol):
    """
    Interface for shareable URL links.

    Links represent URLs that can be shared in activities,
    with optional preview metadata.
    """

    @property
    def id(self) -> UUID:
        """Get the link's unique identifier."""
        ...

    @property
    def url(self) -> str:
        """Get the URL."""
        ...

    @property
    def summary(self) -> Optional[str]:
        """Get the link summary/description."""
        ...

    @property
    def preview_images(self) -> List[str]:
        """Get preview image URLs."""
        ...

    @property
    def link_type(self) -> Optional[str]:
        """Get the link type (e.g., 'video', 'article')."""
        ...
