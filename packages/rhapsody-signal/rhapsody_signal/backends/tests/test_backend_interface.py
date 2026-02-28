"""
Tests for the BackendInterface.
"""

import pytest
from abc import ABC

from ..backend_interface import BackendInterface
from ...event import Event


class MockEvent(Event):
    """Test event class."""
    pass


class ConcreteBackend(BackendInterface):
    """Concrete implementation of BackendInterface for testing."""
    
    def __init__(self):
        self._listeners = {}
    
    def add_listener(self, event_class, listener, priority=0):
        if event_class not in self._listeners:
            self._listeners[event_class] = []
        self._listeners[event_class].append((priority, listener))
    
    def remove_listener(self, event_class, listener):
        if event_class in self._listeners:
            self._listeners[event_class] = [
                (priority, lst) for priority, lst in self._listeners[event_class]
                if lst != listener
            ]
    
    def get_listeners(self, event_class):
        if event_class not in self._listeners:
            return []
        return [listener for _, listener in self._listeners[event_class]]
    
    def has_listeners(self, event_class):
        return event_class in self._listeners and len(self._listeners[event_class]) > 0
    
    def dispatch(self, event):
        if not isinstance(event, Event):
            raise ValueError("Event must be an instance of Event")
        return event
    
    def clear_listeners(self, event_class):
        if event_class in self._listeners:
            del self._listeners[event_class]
    
    def clear_all_listeners(self):
        self._listeners.clear()


class TestBackendInterface:
    """Test cases for BackendInterface."""
    
    def test_interface_inheritance(self):
        """Test that BackendInterface is an abstract base class."""
        assert issubclass(BackendInterface, ABC)
    
    def test_concrete_implementation(self):
        """Test that a concrete backend can be instantiated."""
        backend = ConcreteBackend()
        assert isinstance(backend, BackendInterface)
    
    def test_concrete_implementation_methods(self):
        """Test that concrete backend has all required methods."""
        backend = ConcreteBackend()
        
        required_methods = [
            'add_listener',
            'remove_listener',
            'get_listeners',
            'has_listeners',
            'dispatch',
            'clear_listeners',
            'clear_all_listeners'
        ]
        
        for method in required_methods:
            assert hasattr(backend, method)
            assert callable(getattr(backend, method))
    
    def test_interface_cannot_be_instantiated(self):
        """Test that BackendInterface cannot be instantiated directly."""
        with pytest.raises(TypeError):
            BackendInterface()
    
    def test_concrete_backend_functionality(self):
        """Test that concrete backend works correctly."""
        backend = ConcreteBackend()
        event_class = MockEvent
        
        # Test adding listener
        def test_listener(event):
            pass
        
        backend.add_listener(event_class, test_listener)
        assert backend.has_listeners(event_class)
        assert test_listener in backend.get_listeners(event_class)
        
        # Test removing listener
        backend.remove_listener(event_class, test_listener)
        assert not backend.has_listeners(event_class)
        
        # Test clearing listeners
        backend.add_listener(event_class, test_listener)
        backend.clear_listeners(event_class)
        assert not backend.has_listeners(event_class)
        
        # Test clearing all listeners
        backend.add_listener(event_class, test_listener)
        backend.clear_all_listeners()
        assert not backend.has_listeners(event_class)
    
    def test_concrete_backend_dispatch(self):
        """Test that concrete backend can dispatch events."""
        backend = ConcreteBackend()
        event = MockEvent()
        
        result = backend.dispatch(event)
        assert result == event
    
    def test_concrete_backend_dispatch_invalid_event(self):
        """Test that concrete backend validates events."""
        backend = ConcreteBackend()
        
        with pytest.raises(ValueError, match="Event must be an instance of Event"):
            backend.dispatch("invalid")
    
    def test_concrete_backend_priority(self):
        """Test that concrete backend handles priorities correctly."""
        backend = ConcreteBackend()
        event_class = MockEvent
        
        def low_priority_listener(event):
            pass
        
        def high_priority_listener(event):
            pass
        
        # Add listeners with different priorities
        backend.add_listener(event_class, low_priority_listener, priority=0)
        backend.add_listener(event_class, high_priority_listener, priority=10)
        
        listeners = backend.get_listeners(event_class)
        assert len(listeners) == 2
        assert low_priority_listener in listeners
        assert high_priority_listener in listeners
