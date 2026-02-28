"""
Generic Event for the Rhapsody Signal framework.

This module provides a GenericEvent class that allows for flexible event
creation with a subject and arguments, similar to Symfony's GenericEvent.
"""

from typing import Any, Dict, Optional

from .event import Event


class GenericEvent(Event):
    """
    Generic event class that provides a flexible way to create events.
    
    This class is useful when you need to create events quickly without
    defining a specific event class. It's similar to Symfony's GenericEvent.
    
    Example:
        event = GenericEvent("user", {"user_id": "123", "username": "john"})
        dispatcher.dispatch(event)
        
        # In a listener
        def handle_user_event(event):
            subject = event.subject
            user_id = event.get_argument("user_id")
            username = event.get_argument("username")
    """
    
    def __init__(self, subject: Any = None, arguments: Optional[Dict[str, Any]] = None):
        """
        Initialize a generic event.
        
        Args:
            subject: The subject of the event (e.g., the object being acted upon)
            arguments: Dictionary of arguments associated with the event
        """
        super().__init__(arguments or {})
        self._subject = subject
    
    @property
    def subject(self) -> Any:
        """Get the subject of this event."""
        return self._subject
    
    def set_subject(self, subject: Any) -> None:
        """
        Set the subject of this event.
        
        Args:
            subject: The new subject
        """
        self._subject = subject
    
    def get_argument(self, key: str, default: Any = None) -> Any:
        """
        Get an argument value from this event.
        
        Args:
            key: The argument key
            default: Default value if key doesn't exist
            
        Returns:
            The argument value or default
        """
        return self.get_data(key, default)
    
    def set_argument(self, key: str, value: Any) -> None:
        """
        Set an argument value for this event.
        
        Args:
            key: The argument key
            value: The argument value
        """
        self.set_data(key, value)
    
    def has_argument(self, key: str) -> bool:
        """
        Check if this event has a specific argument.
        
        Args:
            key: The argument key to check
            
        Returns:
            True if the argument exists, False otherwise
        """
        return key in self._data
    
    def remove_argument(self, key: str) -> None:
        """
        Remove an argument from this event.
        
        Args:
            key: The argument key to remove
        """
        if key in self._data:
            del self._data[key]
    
    def get_arguments(self) -> Dict[str, Any]:
        """
        Get all arguments for this event.
        
        Returns:
            Copy of all arguments
        """
        return self.data
    
    def set_arguments(self, arguments: Dict[str, Any]) -> None:
        """
        Set all arguments for this event.
        
        Args:
            arguments: Dictionary of arguments to set
        """
        self._data = arguments.copy()
    
    def __str__(self) -> str:
        """String representation of the generic event."""
        return f"{self.__class__.__name__}(subject={self._subject}, arguments={self._data})"
    
    def __repr__(self) -> str:
        """Detailed string representation of the generic event."""
        return (
            f"{self.__class__.__name__}("
            f"subject={self._subject}, "
            f"arguments={self._data}, "
            f"propagation_stopped={self._propagation_stopped}"
            f")"
        )
