"""Factory for forum builders."""

from typing import Callable, Optional, Type

from ..builders.forum_builder import ForumBuilder
from ..schemas import Forum


class ForumBuilderFactory:
    """Factory for forum builders."""

    def __init__(
        self,
        forum_class: Type[Forum] = Forum,
        validator: Optional[Callable[[Forum], None]] = None,
    ) -> None:
        self._forum_class = forum_class
        self._validator = validator

    def create_builder(self) -> ForumBuilder:
        """Create a new forum builder."""
        return ForumBuilder(forum_class=self._forum_class, validator=self._validator)
