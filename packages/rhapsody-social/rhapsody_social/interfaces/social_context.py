"""Social context interface."""

from typing import Protocol, runtime_checkable
from uuid import UUID


@runtime_checkable
class SocialContextInterface(Protocol):
    """
    Interface for social contexts.

    A social context represents a space where social interactions occur,
    such as a forum, group, or chronicle.
    """

    @property
    def id(self) -> UUID:
        """Get the social context's unique identifier."""
        ...

    @property
    def context_type(self) -> str:
        """Get the type of social context (e.g., 'forum', 'group', 'chronicle')."""
        ...
