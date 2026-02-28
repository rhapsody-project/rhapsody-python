"""Comment-related interfaces."""

from datetime import datetime
from typing import TYPE_CHECKING, List, Optional, Protocol, runtime_checkable
from uuid import UUID


@runtime_checkable
class CommentInterface(Protocol):
    """
    Interface for comments on content.

    Comments can be attached to any content that implements CommentableInterface.
    """

    @property
    def id(self) -> UUID:
        """Get the comment's unique identifier."""
        ...

    @property
    def text(self) -> str:
        """Get the comment text."""
        ...

    @property
    def user_id(self) -> UUID:
        """Get the ID of the user who posted the comment."""
        ...

    @property
    def parent_id(self) -> Optional[UUID]:
        """Get the ID of the parent object this comment is attached to."""
        ...

    @property
    def endorsement_count(self) -> int:
        """Get the number of endorsements on this comment."""
        ...

    @property
    def created(self) -> datetime:
        """Get the creation timestamp."""
        ...


@runtime_checkable
class CommentableInterface(Protocol):
    """
    Interface for objects that can receive comments.

    Any object implementing this protocol can have comments attached to it.
    """

    @property
    def comments(self) -> List[CommentInterface]:
        """Get the list of comments on this object."""
        ...

    def add_comment(self, comment: CommentInterface) -> None:
        """Add a comment to this object."""
        ...
