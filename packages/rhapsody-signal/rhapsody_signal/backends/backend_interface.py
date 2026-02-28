"""
Backend Interface for the Rhapsody Signal framework.

This module defines the interface that different event dispatching backends
must implement. This allows for flexibility in how events are processed.
"""

from abc import ABC, abstractmethod
from typing import Any, Callable, Dict, List, Type

from ..event import Event


class BackendInterface(ABC):
    """
    Interface for event dispatching backends.
    
    Different backends can implement this interface to provide various
    ways of dispatching events, such as:
    - In-process synchronous dispatching
    - Asynchronous dispatching via message queues
    - Database-backed event stores
    - External event brokers
    """
    
    @abstractmethod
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
        pass
    
    @abstractmethod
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
        pass
    
    @abstractmethod
    def get_listeners(self, event_class: Type[Event]) -> List[Callable[[Event], Any]]:
        """
        Get all listeners for a specific event.
        
        Args:
            event_class: The class of event to get listeners for
            
        Returns:
            List of listeners, ordered by priority (highest first)
        """
        pass
    
    @abstractmethod
    def has_listeners(self, event_class: Type[Event]) -> bool:
        """
        Check if an event has any listeners.
        
        Args:
            event_class: The class of event to check
            
        Returns:
            True if the event has listeners, False otherwise
        """
        pass
    
    @abstractmethod
    def dispatch(self, event: Event) -> Event:
        """
        Dispatch an event to all registered listeners.
        
        Args:
            event: The event to dispatch
            
        Returns:
            The event that was dispatched (may be modified by listeners)
        """
        pass
    
    @abstractmethod
    def clear_listeners(self, event_class: Type[Event]) -> None:
        """
        Remove all listeners for a specific event.
        
        Args:
            event_class: The class of event to clear listeners for
        """
        pass
    
    @abstractmethod
    def clear_all_listeners(self) -> None:
        """Remove all listeners for all events."""
        pass
