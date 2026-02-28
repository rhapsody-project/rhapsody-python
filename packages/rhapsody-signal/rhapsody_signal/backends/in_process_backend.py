"""
In-Process Backend for the Rhapsody Signal framework.

This module provides the default backend implementation that dispatches
events synchronously within the Python process. This is the fastest
and most straightforward way to handle events.
"""

from typing import Any, Callable, Dict, List, Type
from collections import defaultdict

from ..event import Event
from .backend_interface import BackendInterface


class InProcessBackend(BackendInterface):
    """
    In-process backend for event dispatching.
    
    This backend provides fast, synchronous event dispatching within
    the Python process. It's the default backend and is suitable for
    most use cases where you want immediate event processing.
    
    Features:
    - Synchronous event dispatching
    - Priority-based listener ordering
    - Fast in-memory storage
    - Event propagation control
    """
    
    def __init__(self):
        """Initialize the in-process backend."""
        # Dictionary mapping event classes to lists of (priority, listener) tuples
        self._listeners: Dict[Type[Event], List[tuple[int, Callable[[Event], Any]]]] = defaultdict(list)
    
    def add_listener(
        self, 
        event_class: Type[Event], 
        listener: Callable[[Event], Any], 
        priority: int = 0
    ) -> None:
        """
        Add a listener for a specific event.
        
        Args:
            event_class: The class of event to listen for
            listener: The function or method to call when the event occurs
            priority: Priority of the listener (higher numbers = higher priority)
        """
        if not callable(listener):
            raise ValueError("Listener must be callable")
        
        # Add the listener with its priority
        self._listeners[event_class].append((priority, listener))
        
        # Sort by priority (highest first)
        self._listeners[event_class].sort(key=lambda x: x[0], reverse=True)
    
    def remove_listener(
        self, 
        event_class: Type[Event], 
        listener: Callable[[Event], Any]
    ) -> None:
        """
        Remove a listener for a specific event.
        
        Args:
            event_class: The class of event the listener was registered for
            listener: The function or method to remove
        """
        if event_class in self._listeners:
            # Remove all instances of this listener (in case it was added multiple times)
            self._listeners[event_class] = [
                (priority, lst) for priority, lst in self._listeners[event_class]
                if lst != listener
            ]
    
    def get_listeners(self, event_class: Type[Event]) -> List[Callable[[Event], Any]]:
        """
        Get all listeners for a specific event.
        
        Args:
            event_class: The class of event to get listeners for
            
        Returns:
            List of listeners, ordered by priority (highest first)
        """
        if event_class not in self._listeners:
            return []
        
        # Return just the listeners (without priorities)
        return [listener for _, listener in self._listeners[event_class]]
    
    def has_listeners(self, event_class: Type[Event]) -> bool:
        """
        Check if an event has any listeners.
        
        Args:
            event_class: The class of event to check
            
        Returns:
            True if the event has listeners, False otherwise
        """
        return event_class in self._listeners and len(self._listeners[event_class]) > 0
    
    def dispatch(self, event: Event) -> Event:
        """
        Dispatch an event to all registered listeners.
        
        Args:
            event: The event to dispatch
            
        Returns:
            The event that was dispatched (may be modified by listeners)
        """
        if not isinstance(event, Event):
            raise ValueError("Event must be an instance of Event")
        
        event_class = type(event)
        
        # Get all listeners for this event and its parent classes
        all_listeners = []
        
        # Check for listeners registered for this exact event class and all parent classes
        current_class = event_class
        while current_class is not None and issubclass(current_class, Event):
            if current_class in self._listeners:
                # Add listeners for this class with their priorities
                for priority, listener in self._listeners[current_class]:
                    all_listeners.append((priority, listener))
            current_class = current_class.__bases__[0] if current_class.__bases__ else None
        
        if not all_listeners:
            return event
        
        # Sort by priority (highest first)
        all_listeners.sort(key=lambda x: x[0], reverse=True)
        
        # Call each listener
        for priority, listener in all_listeners:
            try:
                listener(event)
                
                # Check if propagation was stopped
                if event.is_propagation_stopped():
                    break
                    
            except Exception as e:
                # Log the error but continue with other listeners
                # In a production environment, you might want to use a proper logging system
                print(f"Error in event listener {listener.__name__}: {e}")
                continue
        
        return event
    
    def clear_listeners(self, event_class: Type[Event]) -> None:
        """
        Remove all listeners for a specific event.
        
        Args:
            event_class: The class of event to clear listeners for
        """
        if event_class in self._listeners:
            del self._listeners[event_class]
    
    def clear_all_listeners(self) -> None:
        """Remove all listeners for all events."""
        self._listeners.clear()
    
    def get_listener_count(self, event_class: Type[Event]) -> int:
        """
        Get the number of listeners for a specific event.
        
        Args:
            event_class: The class of event to count listeners for
            
        Returns:
            Number of listeners for the event
        """
        if event_class not in self._listeners:
            return 0
        return len(self._listeners[event_class])
    
    def get_all_event_classes(self) -> List[Type[Event]]:
        """
        Get all event classes that have listeners registered.
        
        Returns:
            List of event classes with listeners
        """
        return list(self._listeners.keys())
