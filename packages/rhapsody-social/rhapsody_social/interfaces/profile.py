"""Profile interface."""

from typing import List, Protocol, runtime_checkable
from uuid import UUID

from rhapsody_social.interfaces.activity import ActivitySourceInterface


@runtime_checkable
class ProfileInterface(Protocol):
    """
    Interface for user social profiles.

    Profiles track a user's social presence including the sources they follow.
    """

    @property
    def id(self) -> UUID:
        """Get the profile's unique identifier."""
        ...

    @property
    def user_id(self) -> UUID:
        """Get the user ID associated with this profile."""
        ...

    @property
    def following(self) -> List[UUID]:
        """Get the list of activity source IDs this profile is following."""
        ...

    def follow(self, source: ActivitySourceInterface) -> None:
        """Follow an activity source."""
        ...

    def unfollow(self, source_id: UUID) -> None:
        """Unfollow an activity source."""
        ...

    def is_following(self, source_id: UUID) -> bool:
        """Check if following a specific source."""
        ...
