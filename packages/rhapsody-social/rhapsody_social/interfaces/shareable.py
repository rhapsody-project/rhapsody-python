"""Shareable interface."""

from typing import Protocol, runtime_checkable
from uuid import UUID


@runtime_checkable
class ShareableInterface(Protocol):
    """
    Interface for content that can be shared.

    Any object implementing this protocol can be shared by users.
    """

    @property
    def id(self) -> UUID:
        """Get the shareable object's unique identifier."""
        ...

    @property
    def share_count(self) -> int:
        """Get the number of times this object has been shared."""
        ...

    def increment_share_count(self) -> None:
        """Increment the share count."""
        ...
