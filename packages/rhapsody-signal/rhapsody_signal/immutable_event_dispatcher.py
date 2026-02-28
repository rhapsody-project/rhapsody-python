"""
Immutable Event Dispatcher for the Rhapsody Signal framework.

This module provides an ImmutableEventDispatcher class that provides a
read-only view of an existing EventDispatcher, preventing modifications
to the underlying dispatcher.
"""

from typing import Any, Callable, Type

from .event import Event
from .event_dispatcher import EventDispatcher
from .event_subscriber_interface import EventSubscriberInterface


class ImmutableEventDispatcher:
    """
    Immutable event dispatcher that provides a read-only view.
    
    This class wraps an existing EventDispatcher and prevents any
    modifications to the underlying dispatcher. It's useful when you
    want to pass a dispatcher to code that shouldn't be able to
    modify it.
    
    Example:
        dispatcher = EventDispatcher()
        # ... add listeners and subscribers ...
        
        # Create an immutable view
        immutable_dispatcher = ImmutableEventDispatcher(dispatcher)
        
        # Pass to code that shouldn't modify the dispatcher
        some_function(immutable_dispatcher)
    """
    
    def __init__(self, dispatcher: EventDispatcher):
        """
        Initialize the immutable event dispatcher.
        
        Args:
            dispatcher: The underlying event dispatcher to wrap
        """
        if not isinstance(dispatcher, EventDispatcher):
            raise ValueError("Dispatcher must be an instance of EventDispatcher")
        
        self._dispatcher = dispatcher
    
    def dispatch(self, event: Event) -> Event:
        """
        Dispatch an event to all registered listeners.
        
        Args:
            event: The event to dispatch
            
        Returns:
            The event that was dispatched (may be modified by listeners)
        """
        return self._dispatcher.dispatch(event)
    
    def has_listeners(self, event_class: Type[Event]) -> bool:
        """
        Check if an event has any listeners.
        
        Args:
            event_class: The class of event to check
            
        Returns:
            True if the event has listeners, False otherwise
        """
        return self._dispatcher.has_listeners(event_class)
    
    def get_listeners(self, event_class: Type[Event]) -> list[Callable[[Event], Any]]:
        """
        Get all listeners for a specific event.
        
        Args:
            event_class: The class of event to get listeners for
            
        Returns:
            List of listeners, ordered by priority (highest first)
        """
        return self._dispatcher.get_listeners(event_class)
    
    def get_listener_count(self, event_class: Type[Event]) -> int:
        """
        Get the number of listeners for a specific event.
        
        Args:
            event_class: The class of event to count listeners for
            
        Returns:
            Number of listeners for the event
        """
        return self._dispatcher.get_listener_count(event_class)
    
    def get_all_event_classes(self) -> list[Type[Event]]:
        """
        Get all event classes that have listeners registered.
        
        Returns:
            List of event classes with listeners
        """
        return self._dispatcher.get_all_event_classes()
    
    @property
    def backend(self):
        """Get the current backend (read-only)."""
        return self._dispatcher.backend
    
    def __str__(self) -> str:
        """String representation of the immutable event dispatcher."""
        return f"ImmutableEventDispatcher(wrapping={self._dispatcher})"
    
    def __repr__(self) -> str:
        """Detailed string representation of the immutable event dispatcher."""
        return f"ImmutableEventDispatcher(dispatcher={self._dispatcher})"
