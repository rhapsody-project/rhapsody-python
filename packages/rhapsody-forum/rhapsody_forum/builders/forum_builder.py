"""Forum builder."""

from typing import Callable, Optional, Type

from ..schemas import Forum


class ForumBuilder:
    """Builder for forum objects."""

    def __init__(
        self,
        forum_class: Type[Forum] = Forum,
        validator: Optional[Callable[[Forum], None]] = None,
    ) -> None:
        self._forum_class = forum_class
        self._validator = validator
        self._forum = forum_class(name="")

    def build(self) -> Forum:
        """Return the built forum instance."""
        if self._validator is not None:
            self._validator(self._forum)
        return self._forum

    def set_name(self, name: str) -> "ForumBuilder":
        """Set the forum name."""
        self._forum.name = name
        return self
