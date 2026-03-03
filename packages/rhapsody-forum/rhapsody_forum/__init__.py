"""Rhapsody Forum - base library for forum features."""

__version__ = "1.0.0"

from .builders import ForumBuilder
from .events import PostEvent, RhapsodyForumEvents, TopicEvent
from .factories import ForumBuilderFactory, TemplateFactory
from .repositories import (
    CategoryRepository,
    ForumRepository,
    PollRepository,
    PostRepository,
    TopicRepository,
)
from .schemas import (
    Category,
    CategoryCreate,
    CategoryResponse,
    Forum,
    ForumCreate,
    ForumResponse,
    Poll,
    PollCreate,
    PollResponse,
    Post,
    PostCreate,
    PostResponse,
    PostRevision,
    PostRevisionCreate,
    PostRevisionResponse,
    Search,
    Topic,
    TopicCreate,
    TopicResponse,
)
from .services import CategoryManager, ForumManager, PostManager, TopicManager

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
