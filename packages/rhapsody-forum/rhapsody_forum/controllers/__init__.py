"""Rhapsody Forum controller templates."""

from .forum_controller import router as forum_router
from .topic_controller import router as topic_router
from .post_controller import router as post_router

__all__ = ["forum_router", "topic_router", "post_router"]
