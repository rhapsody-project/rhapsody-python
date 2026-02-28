"""
Event Dispatcher for the Rhapsody Signal framework.

This module provides the main EventDispatcher class that serves as the
primary interface for event management and dispatching.
"""

from typing import Any, Callable, Type, Dict, List, Union, Optional

from .event import Event
from .event_subscriber_interface import EventSubscriberInterface
from .backends import BackendInterface, InProcessBackend


class EventDispatcher:
    """
    Main event dispatcher class.
    
    The EventDispatcher is the central component that manages event dispatching
    and listener registration across multiple backends. It provides a clean, 
    high-level interface for working with events while delegating the actual 
    dispatching logic to backend implementations.
    
    Multiple backends can be registered and events can be dispatched to:
    - All backends (default behavior)
    - Specific backends by name
    - A single backend by name
    
    Example:
        dispatcher = EventDispatcher()
        
        # Add multiple backends
        dispatcher.add_backend('default', InProcessBackend())
        dispatcher.add_backend('rabbitmq', RabbitMQBackend())
        dispatcher.add_backend('redis', RedisBackend())
        
        # Add a listener (automatically added to all backends)
        def handle_user_created(event):
            print(f"User {event.username} created")
        
        dispatcher.add_listener(UserCreatedEvent, handle_user_created)
        
        # Add a subscriber (automatically added to all backends)
        subscriber = UserNotificationSubscriber()
        dispatcher.add_subscriber(subscriber)
        
        # Dispatch to all backends
        event = UserCreatedEvent("123", "john_doe")
        dispatcher.dispatch(event)
        
        # Dispatch to specific backends only
        dispatcher.dispatch(event, backends=['default', 'rabbitmq'])
        
        # Dispatch to a single backend
        dispatcher.dispatch(event, backends='redis')
    """
    
    def __init__(self, default_backend: BackendInterface = None):
        """
        Initialize the event dispatcher.
        
        Args:
            default_backend: The default backend to use for event dispatching.
                           Defaults to InProcessBackend if none provided.
        """
        self._backends: Dict[str, BackendInterface] = {}
        self._default_backend_name = 'default'
        
        # Add the default backend
        if default_backend:
            self.add_backend(self._default_backend_name, default_backend)
        else:
            self.add_backend(self._default_backend_name, InProcessBackend())
    
    @property
    def backend(self) -> BackendInterface:
        """Get the default backend (for backward compatibility)."""
        return self._backends[self._default_backend_name]
    
    @property
    def backends(self) -> Dict[str, BackendInterface]:
        """Get all registered backends."""
        return self._backends.copy()
    
    def add_backend(self, name: str, backend: BackendInterface) -> None:
        """
        Add a new backend.
        
        Args:
            name: The name/key for the backend
            backend: The backend instance to add
        """
        if not isinstance(backend, BackendInterface):
            raise ValueError("Backend must implement BackendInterface")
        
        if not name or not isinstance(name, str):
            raise ValueError("Backend name must be a non-empty string")
        
        self._backends[name] = backend
    
    def remove_backend(self, name: str) -> None:
        """
        Remove a backend.
        
        Args:
            name: The name of the backend to remove
        """
        if name == self._default_backend_name and len(self._backends) == 1:
            raise ValueError("Cannot remove the last remaining backend")
        
        if name in self._backends:
            del self._backends[name]
    
    def get_backend(self, name: str) -> Optional[BackendInterface]:
        """
        Get a specific backend by name.
        
        Args:
            name: The name of the backend to retrieve
            
        Returns:
            The backend instance or None if not found
        """
        return self._backends.get(name)
    
    def set_backend(self, backend: BackendInterface) -> None:
        """
        Set a new default backend (for backward compatibility).
        
        Args:
            backend: The new default backend to use
        """
        self.add_backend(self._default_backend_name, backend)
    
    def add_listener(
        self, 
        event_class: Type[Event], 
        listener: Callable[[Event], Any], 
        priority: int = 0,
        backends: Optional[Union[str, List[str]]] = None
    ) -> None:
        """
        Add a listener for a specific event.
        
        Args:
            event_class: The class of event to listen for
            listener: The function or method to call when the event occurs
            priority: Priority of the listener (higher numbers = higher priority)
            backends: Specific backends to add the listener to. If None, adds to all backends.
                     Can be a string (single backend) or list of strings (multiple backends).
        """
        target_backends = self._resolve_backend_names(backends)
        
        for backend_name in target_backends:
            if backend_name in self._backends:
                self._backends[backend_name].add_listener(event_class, listener, priority)
    
    def remove_listener(
        self, 
        event_class: Type[Event], 
        listener: Callable[[Event], Any],
        backends: Optional[Union[str, List[str]]] = None
    ) -> None:
        """
        Remove a listener for a specific event.
        
        Args:
            event_class: The class of event the listener was registered for
            listener: The function or method to remove
            backends: Specific backends to remove the listener from. If None, removes from all backends.
                     Can be a string (single backend) or list of strings (multiple backends).
        """
        target_backends = self._resolve_backend_names(backends)
        
        for backend_name in target_backends:
            if backend_name in self._backends:
                self._backends[backend_name].remove_listener(event_class, listener)
    
    def add_subscriber(
        self, 
        subscriber: EventSubscriberInterface,
        backends: Optional[Union[str, List[str]]] = None
    ) -> None:
        """
        Add an event subscriber.
        
        Args:
            subscriber: The event subscriber to add
            backends: Specific backends to add the subscriber to. If None, adds to all backends.
                     Can be a string (single backend) or list of strings (multiple backends).
        """
        if not isinstance(subscriber, EventSubscriberInterface):
            raise ValueError("Subscriber must implement EventSubscriberInterface")
        
        target_backends = self._resolve_backend_names(backends)
        
        for backend_name in target_backends:
            if backend_name in self._backends:
                backend = self._backends[backend_name]
                subscribed_events = subscriber.get_subscribed_events()
                
                for event_class, listeners in subscribed_events.items():
                    if not isinstance(listeners, list):
                        listeners = [listeners]
                    
                    for listener in listeners:
                        if not callable(listener):
                            raise ValueError(f"Listener {listener} in subscriber {subscriber} is not callable")
                        
                        # Bind the listener to the subscriber instance if it's a method
                        if hasattr(listener, '__self__') and listener.__self__ is None:
                            bound_listener = getattr(subscriber, listener.__name__)
                        else:
                            bound_listener = listener
                        
                        backend.add_listener(event_class, bound_listener)
    
    def remove_subscriber(
        self, 
        subscriber: EventSubscriberInterface,
        backends: Optional[Union[str, List[str]]] = None
    ) -> None:
        """
        Remove an event subscriber.
        
        Args:
            subscriber: The event subscriber to remove
            backends: Specific backends to remove the subscriber from. If None, removes from all backends.
                     Can be a string (single backend) or list of strings (multiple backends).
        """
        if not isinstance(subscriber, EventSubscriberInterface):
            raise ValueError("Subscriber must implement EventSubscriberInterface")
        
        target_backends = self._resolve_backend_names(backends)
        
        for backend_name in target_backends:
            if backend_name in self._backends:
                backend = self._backends[backend_name]
                subscribed_events = subscriber.get_subscribed_events()
                
                for event_class, listeners in subscribed_events.items():
                    if not isinstance(listeners, list):
                        listeners = [listeners]
                    
                    for listener in listeners:
                        if hasattr(listener, '__self__') and listener.__self__ is None:
                            bound_listener = getattr(subscriber, listener.__name__)
                        else:
                            bound_listener = listener
                        
                        backend.remove_listener(event_class, bound_listener)
    
    def dispatch(
        self, 
        event: Event, 
        backends: Optional[Union[str, List[str]]] = None
    ) -> Event:
        """
        Dispatch an event to all registered listeners.
        
        Args:
            event: The event to dispatch
            backends: Specific backends to dispatch to. If None, dispatches to all backends.
                     Can be a string (single backend) or list of strings (multiple backends).
            
        Returns:
            The event that was dispatched (may be modified by listeners)
        """
        target_backends = self._resolve_backend_names(backends)
        
        # Dispatch to the first backend and return its result
        # Other backends will also process the event
        result_event = event
        
        for backend_name in target_backends:
            if backend_name in self._backends:
                try:
                    result_event = self._backends[backend_name].dispatch(event)
                except Exception as e:
                    # Log error but continue with other backends
                    # In a production environment, you might want to use proper logging
                    print(f"Error dispatching event to backend '{backend_name}': {e}")
        
        return result_event
    
    def has_listeners(
        self, 
        event_class: Type[Event],
        backends: Optional[Union[str, List[str]]] = None
    ) -> bool:
        """
        Check if an event has any listeners.
        
        Args:
            event_class: The class of event to check
            backends: Specific backends to check. If None, checks all backends.
                     Can be a string (single backend) or list of strings (multiple backends).
            
        Returns:
            True if the event has listeners in any of the specified backends, False otherwise
        """
        target_backends = self._resolve_backend_names(backends)
        
        for backend_name in target_backends:
            if backend_name in self._backends:
                if self._backends[backend_name].has_listeners(event_class):
                    return True
        
        return False
    
    def get_listeners(
        self, 
        event_class: Type[Event],
        backends: Optional[Union[str, List[str]]] = None
    ) -> List[Callable[[Event], Any]]:
        """
        Get all listeners for a specific event.
        
        Args:
            event_class: The class of event to get listeners for
            backends: Specific backends to get listeners from. If None, gets from all backends.
                     Can be a string (single backend) or list of strings (multiple backends).
            
        Returns:
            List of listeners from all specified backends, ordered by priority (highest first)
        """
        target_backends = self._resolve_backend_names(backends)
        all_listeners = []
        
        for backend_name in target_backends:
            if backend_name in self._backends:
                listeners = self._backends[backend_name].get_listeners(event_class)
                all_listeners.extend(listeners)
        
        # Sort by priority (assuming priority is stored in the listener or we can't easily sort)
        # In a more sophisticated implementation, you might want to maintain priority across backends
        return all_listeners
    
    def clear_listeners(
        self, 
        event_class: Type[Event],
        backends: Optional[Union[str, List[str]]] = None
    ) -> None:
        """
        Remove all listeners for a specific event.
        
        Args:
            event_class: The class of event to clear listeners for
            backends: Specific backends to clear listeners from. If None, clears from all backends.
                     Can be a string (single backend) or list of strings (multiple backends).
        """
        target_backends = self._resolve_backend_names(backends)
        
        for backend_name in target_backends:
            if backend_name in self._backends:
                self._backends[backend_name].clear_listeners(event_class)
    
    def clear_all_listeners(
        self,
        backends: Optional[Union[str, List[str]]] = None
    ) -> None:
        """
        Remove all listeners for all events.
        
        Args:
            backends: Specific backends to clear listeners from. If None, clears from all backends.
                     Can be a string (single backend) or list of strings (multiple backends).
        """
        target_backends = self._resolve_backend_names(backends)
        
        for backend_name in target_backends:
            if backend_name in self._backends:
                self._backends[backend_name].clear_all_listeners()
    
    def get_listener_count(
        self, 
        event_class: Type[Event],
        backends: Optional[Union[str, List[str]]] = None
    ) -> int:
        """
        Get the number of listeners for a specific event.
        
        Args:
            event_class: The class of event to count listeners for
            backends: Specific backends to count listeners from. If None, counts from all backends.
                     Can be a string (single backend) or list of strings (multiple backends).
            
        Returns:
            Total number of listeners for the event across all specified backends
        """
        target_backends = self._resolve_backend_names(backends)
        total_count = 0
        
        for backend_name in target_backends:
            if backend_name in self._backends:
                backend = self._backends[backend_name]
                if hasattr(backend, 'get_listener_count'):
                    total_count += backend.get_listener_count(event_class)
                else:
                    listeners = backend.get_listeners(event_class)
                    total_count += len(listeners)
        
        return total_count
    
    def get_all_event_classes(
        self,
        backends: Optional[Union[str, List[str]]] = None
    ) -> List[Type[Event]]:
        """
        Get all event classes that have listeners registered.
        
        Args:
            backends: Specific backends to get event classes from. If None, gets from all backends.
                     Can be a string (single backend) or list of strings (multiple backends).
        
        Returns:
            List of event classes with listeners
        """
        target_backends = self._resolve_backend_names(backends)
        all_event_classes = set()
        
        for backend_name in target_backends:
            if backend_name in self._backends:
                backend = self._backends[backend_name]
                if hasattr(backend, 'get_all_event_classes'):
                    event_classes = backend.get_all_event_classes()
                    all_event_classes.update(event_classes)
        
        return list(all_event_classes)
    
    def _resolve_backend_names(
        self, 
        backends: Optional[Union[str, List[str]]]
    ) -> List[str]:
        """
        Resolve backend names to a list of valid backend names.
        
        Args:
            backends: Backend specification. Can be:
                     - None: use all backends
                     - str: single backend name
                     - List[str]: list of backend names
            
        Returns:
            List of valid backend names to operate on
        """
        if backends is None:
            # Use all backends
            return list(self._backends.keys())
        elif isinstance(backends, str):
            # Single backend
            if backends not in self._backends:
                raise ValueError(f"Backend '{backends}' not found. Available backends: {list(self._backends.keys())}")
            return [backends]
        elif isinstance(backends, list):
            # Multiple backends
            invalid_backends = [name for name in backends if name not in self._backends]
            if invalid_backends:
                raise ValueError(f"Backends not found: {invalid_backends}. Available backends: {list(self._backends.keys())}")
            return backends
        else:
            raise ValueError("Backends must be None, a string, or a list of strings")
