"""
Base Event class for the Rhapsody Signal framework.

This module provides the Event base class that all events should inherit from.
Events can carry data and provide propagation control.
"""

from typing import Any, Dict, Optional


class Event:
    """
    Base class for all events.
    
    Events are objects that represent something that happened in your application.
    They can carry data and are dispatched to notify listeners.
    
    Attributes:
        _propagation_stopped: Whether event propagation has been stopped
        _data: Optional data associated with the event
    """
    
    def __init__(self, data: Optional[Dict[str, Any]] = None):
        """
        Initialize a new Event.
        
        Args:
            data: Optional dictionary of data to associate with the event
        """
        self._propagation_stopped = False
        self._data = data or {}
    
    @property
    def data(self) -> Dict[str, Any]:
        """Get the data associated with this event."""
        return self._data.copy()
    
    def set_data(self, key: str, value: Any) -> None:
        """
        Set a data value for this event.
        
        Args:
            key: The data key
            value: The data value
        """
        self._data[key] = value
    
    def get_data(self, key: str, default: Any = None) -> Any:
        """
        Get a data value from this event.
        
        Args:
            key: The data key
            default: Default value if key doesn't exist
            
        Returns:
            The data value or default
        """
        return self._data.get(key, default)
    
    def stop_propagation(self) -> None:
        """
        Stop the propagation of this event.
        
        When called, no more listeners will be notified about this event.
        """
        self._propagation_stopped = True
    
    def is_propagation_stopped(self) -> bool:
        """
        Check if event propagation has been stopped.
        
        Returns:
            True if propagation is stopped, False otherwise
        """
        return self._propagation_stopped
    
    def __str__(self) -> str:
        """String representation of the event."""
        return f"{self.__class__.__name__}(data={self._data})"
    
    def __repr__(self) -> str:
        """Detailed string representation of the event."""
        return f"{self.__class__.__name__}(data={self._data}, propagation_stopped={self._propagation_stopped})"
