"""UUID generation utilities."""

from uuid import UUID

from uuid_utils import uuid7 as _uuid7


def uuid7() -> UUID:
    """Generate a UUIDv7."""
    return _uuid7()
