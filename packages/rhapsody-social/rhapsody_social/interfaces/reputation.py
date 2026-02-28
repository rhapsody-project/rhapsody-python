"""Reputation interface."""

from typing import Protocol, runtime_checkable
from uuid import UUID


@runtime_checkable
class ReputationInterface(Protocol):
    """
    Interface for user reputation/karma tracking.

    Reputation tracks a user's standing in the community based on their
    contributions and interactions.
    """

    @property
    def id(self) -> UUID:
        """Get the reputation record's unique identifier."""
        ...

    @property
    def user_id(self) -> UUID:
        """Get the user ID associated with this reputation."""
        ...

    @property
    def value(self) -> int:
        """Get the current reputation value."""
        ...

    @property
    def total_earned(self) -> int:
        """Get the total lifetime earned reputation."""
        ...

    def add(self, amount: int) -> None:
        """Add to the reputation value."""
        ...

    def subtract(self, amount: int) -> None:
        """Subtract from the reputation value."""
        ...
