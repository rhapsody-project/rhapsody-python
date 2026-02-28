"""Endorsement-related interfaces."""

from datetime import datetime
from typing import List, Protocol, runtime_checkable
from uuid import UUID


@runtime_checkable
class EndorsementInterface(Protocol):
    """
    Interface for endorsements (likes/upvotes).

    An endorsement records when a user endorses (likes/upvotes) content.
    """

    @property
    def id(self) -> UUID:
        """Get the endorsement's unique identifier."""
        ...

    @property
    def user_id(self) -> UUID:
        """Get the ID of the user who made the endorsement."""
        ...

    @property
    def endorsed_id(self) -> UUID:
        """Get the ID of the endorsed object."""
        ...

    @property
    def endorsed_type(self) -> str:
        """Get the type of the endorsed object (e.g., 'activity', 'comment')."""
        ...

    @property
    def date(self) -> datetime:
        """Get the date of the endorsement."""
        ...


@runtime_checkable
class EndorsableInterface(Protocol):
    """
    Interface for objects that can be endorsed (liked/upvoted).

    Any object implementing this protocol can receive endorsements.
    """

    @property
    def endorsement_count(self) -> int:
        """Get the number of endorsements on this object."""
        ...

    @property
    def endorsements(self) -> List[EndorsementInterface]:
        """Get the list of endorsements on this object."""
        ...

    def add_endorsement(self, endorsement: EndorsementInterface) -> None:
        """Add an endorsement to this object."""
        ...

    def increment_endorsement_count(self) -> None:
        """Increment the endorsement count."""
        ...
