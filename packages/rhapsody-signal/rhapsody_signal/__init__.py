"""
Rhapsody Signal - A Python event dispatcher framework.

This package provides tools that allow your application components to communicate
with each other by dispatching events and listening to them.
"""

from .event import Event
from .event_dispatcher import EventDispatcher
from .event_subscriber_interface import EventSubscriberInterface
from .backends import BackendInterface, InProcessBackend
from .generic_event import GenericEvent
from .immutable_event_dispatcher import ImmutableEventDispatcher

__version__ = "0.1.0"
__all__ = [
    "Event",
    "EventDispatcher", 
    "EventSubscriberInterface",
    "BackendInterface",
    "InProcessBackend",
    "GenericEvent",
    "ImmutableEventDispatcher",
]
