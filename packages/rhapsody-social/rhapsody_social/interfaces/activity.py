"""Activity-related interfaces."""

from datetime import datetime
from typing import TYPE_CHECKING, Any, List, Optional, Protocol, runtime_checkable
from uuid import UUID

if TYPE_CHECKING:
    from rhapsody_social.interfaces.content import ContentInterface


@runtime_checkable
class ActivitySourceInterface(Protocol):
    """
    Interface for objects that can generate activities.

    Any object that implements this protocol can be the source of an activity
    in the social feed (e.g., users, groups, forums, chronicles).
    """

    @property
    def id(self) -> UUID:
        """Get the unique identifier of this activity source."""
        ...


@runtime_checkable
class ActivityInterface(Protocol):
    """
    Interface for social activity/feed items.

    Activities represent user-generated content in a social feed, such as
    posts, status updates, or actions.
    """

    @property
    def id(self) -> UUID:
        """Get the activity's unique identifier."""
        ...

    @property
    def text(self) -> Optional[str]:
        """Get the text content of the activity."""
        ...

    @property
    def activity_type(self) -> str:
        """Get the type of activity (e.g., 'post', 'share', 'comment')."""
        ...

    @property
    def source(self) -> Optional[ActivitySourceInterface]:
        """Get the source of this activity."""
        ...

    @property
    def user_id(self) -> UUID:
        """Get the ID of the user who created this activity."""
        ...

    @property
    def content(self) -> Optional["ContentInterface"]:
        """Get associated content (image, link, video, etc.)."""
        ...

    @property
    def endorsement_count(self) -> int:
        """Get the number of endorsements (likes) on this activity."""
        ...

    @property
    def share_count(self) -> int:
        """Get the number of times this activity has been shared."""
        ...

    @property
    def created(self) -> datetime:
        """Get the creation timestamp."""
        ...

    @property
    def last_modified(self) -> datetime:
        """Get the last modification timestamp."""
        ...
