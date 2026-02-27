"""Rhapsody Forum - base library for forum features."""

__version__ = "1.0.0"

from .events import RhapsodyForumEvents, PostEvent, TopicEvent
from .schemas import (
    Forum,
    ForumCreate,
    ForumResponse,
    Category,
    CategoryCreate,
    CategoryResponse,
    Topic,
    TopicCreate,
    TopicResponse,
    Post,
    PostCreate,
    PostResponse,
    Poll,
    PollCreate,
    PollResponse,
    PostRevision,
    PostRevisionCreate,
    PostRevisionResponse,
    Search,
)
from .services import ForumManager, TopicManager, PostManager, CategoryManager
from .builders import ForumBuilder
from .factories import ForumBuilderFactory, TemplateFactory
from .repositories import (
    ForumRepository,
    CategoryRepository,
    TopicRepository,
    PostRepository,
    PollRepository,
)

__all__ = [
    "RhapsodyForumEvents",
    "PostEvent",
    "TopicEvent",
    "Forum",
    "ForumCreate",
    "ForumResponse",
    "Category",
    "CategoryCreate",
    "CategoryResponse",
    "Topic",
    "TopicCreate",
    "TopicResponse",
    "Post",
    "PostCreate",
    "PostResponse",
    "Poll",
    "PollCreate",
    "PollResponse",
    "PostRevision",
    "PostRevisionCreate",
    "PostRevisionResponse",
    "Search",
    "ForumManager",
    "TopicManager",
    "PostManager",
    "CategoryManager",
    "ForumBuilder",
    "ForumBuilderFactory",
    "TemplateFactory",
    "ForumRepository",
    "CategoryRepository",
    "TopicRepository",
    "PostRepository",
    "PollRepository",
]
