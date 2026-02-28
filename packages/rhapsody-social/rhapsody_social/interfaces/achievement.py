"""Achievement interface."""

from typing import Protocol, runtime_checkable
from uuid import UUID


@runtime_checkable
class AchievementInterface(Protocol):
    """
    Interface for achievements/badges.

    Achievements represent badges or accomplishments users can earn
    through participation in the platform.
    """

    @property
    def id(self) -> UUID:
        """Get the achievement's unique identifier."""
        ...

    @property
    def name(self) -> str:
        """Get the achievement name."""
        ...

    @property
    def description(self) -> str:
        """Get the achievement description."""
        ...
