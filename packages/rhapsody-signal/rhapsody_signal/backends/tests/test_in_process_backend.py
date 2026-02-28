"""
Tests for the InProcessBackend.
"""

import pytest
from unittest.mock import Mock

from ..in_process_backend import InProcessBackend
from ...event import Event


class MockEvent(Event):
    """Test event class."""
    pass


class TestInProcessBackend:
    """Test cases for InProcessBackend."""
    
    def test_init(self):
        """Test backend initialization."""
        backend = InProcessBackend()
        assert backend is not None
    
    def test_add_listener(self):
        """Test adding a listener."""
        backend = InProcessBackend()
        mock_listener = Mock()
        
        backend.add_listener(MockEvent, mock_listener)
        
        assert backend.has_listeners(MockEvent)
        assert mock_listener in backend.get_listeners(MockEvent)
    
    def test_add_listener_with_priority(self):
        """Test adding listeners with different priorities."""
        backend = InProcessBackend()
        low_priority = Mock()
        high_priority = Mock()
        
        backend.add_listener(MockEvent, low_priority, priority=0)
        backend.add_listener(MockEvent, high_priority, priority=10)
        
        listeners = backend.get_listeners(MockEvent)
        assert listeners[0] == high_priority
        assert listeners[1] == low_priority
    
    def test_add_listener_invalid(self):
        """Test adding invalid listener raises error."""
        backend = InProcessBackend()
        
        with pytest.raises(ValueError, match="Listener must be callable"):
            backend.add_listener(MockEvent, "not_callable")
    
    def test_remove_listener(self):
        """Test removing a listener."""
        backend = InProcessBackend()
        mock_listener = Mock()
        
        backend.add_listener(MockEvent, mock_listener)
        assert backend.has_listeners(MockEvent)
        
        backend.remove_listener(MockEvent, mock_listener)
        assert not backend.has_listeners(MockEvent)
    
    def test_remove_listener_multiple_instances(self):
        """Test removing listener that was added multiple times."""
        backend = InProcessBackend()
        mock_listener = Mock()
        
        # Add the same listener multiple times
        backend.add_listener(MockEvent, mock_listener, priority=0)
        backend.add_listener(MockEvent, mock_listener, priority=10)
        
        assert backend.get_listener_count(MockEvent) == 2
        
        # Remove the listener
        backend.remove_listener(MockEvent, mock_listener)
        assert not backend.has_listeners(MockEvent)
    
    def test_get_listeners(self):
        """Test getting listeners for an event."""
        backend = InProcessBackend()
        mock_listener1 = Mock()
        mock_listener2 = Mock()
        
        backend.add_listener(MockEvent, mock_listener1, priority=5)
        backend.add_listener(MockEvent, mock_listener2, priority=10)
        
        listeners = backend.get_listeners(MockEvent)
        assert len(listeners) == 2
        assert listeners[0] == mock_listener2  # Higher priority first
        assert listeners[1] == mock_listener1  # Lower priority second
    
    def test_get_listeners_no_listeners(self):
        """Test getting listeners when none exist."""
        backend = InProcessBackend()
        
        listeners = backend.get_listeners(MockEvent)
        assert listeners == []
    
    def test_has_listeners(self):
        """Test checking if event has listeners."""
        backend = InProcessBackend()
        
        # Initially no listeners
        assert not backend.has_listeners(MockEvent)
        
        # Add a listener
        mock_listener = Mock()
        backend.add_listener(MockEvent, mock_listener)
        assert backend.has_listeners(MockEvent)
        
        # Remove the listener
        backend.remove_listener(MockEvent, mock_listener)
        assert not backend.has_listeners(MockEvent)
    
    def test_dispatch_event(self):
        """Test dispatching an event."""
        backend = InProcessBackend()
        mock_listener = Mock()
        event = MockEvent()
        
        backend.add_listener(MockEvent, mock_listener)
        result = backend.dispatch(event)
        
        mock_listener.assert_called_once_with(event)
        assert result == event
    
    def test_dispatch_event_no_listeners(self):
        """Test dispatching an event with no listeners."""
        backend = InProcessBackend()
        event = MockEvent()
        
        result = backend.dispatch(event)
        
        assert result == event
    
    def test_dispatch_invalid_event(self):
        """Test dispatching invalid event raises error."""
        backend = InProcessBackend()
        
        with pytest.raises(ValueError, match="Event must be an instance of Event"):
            backend.dispatch("invalid")
    
    def test_event_propagation_stop(self):
        """Test that event propagation can be stopped."""
        backend = InProcessBackend()
        
        def first_listener(event):
            event.stop_propagation()
        
        def second_listener(event):
            # This should not be called
            assert False, "Second listener should not be called"
        
        backend.add_listener(MockEvent, first_listener, priority=10)
        backend.add_listener(MockEvent, second_listener, priority=0)
        
        event = MockEvent()
        result = backend.dispatch(event)
        
        assert result.is_propagation_stopped()
    
    def test_dispatch_with_exception(self):
        """Test that exceptions in listeners don't stop other listeners."""
        backend = InProcessBackend()
        
        def failing_listener(event):
            raise Exception("Listener failed")
        
        def working_listener(event):
            event.set_data("processed", True)
        
        backend.add_listener(MockEvent, failing_listener, priority=10)
        backend.add_listener(MockEvent, working_listener, priority=0)
        
        event = MockEvent()
        result = backend.dispatch(event)
        
        # Both listeners should be called despite the exception
        assert result.get_data("processed") is True
    
    def test_clear_listeners(self):
        """Test clearing listeners for a specific event."""
        backend = InProcessBackend()
        mock_listener = Mock()
        
        backend.add_listener(MockEvent, mock_listener)
        assert backend.has_listeners(MockEvent)
        
        backend.clear_listeners(MockEvent)
        assert not backend.has_listeners(MockEvent)
    
    def test_clear_all_listeners(self):
        """Test clearing all listeners."""
        backend = InProcessBackend()
        mock_listener1 = Mock()
        mock_listener2 = Mock()
        
        backend.add_listener(MockEvent, mock_listener1)
        backend.add_listener(Event, mock_listener2)
        
        assert backend.has_listeners(MockEvent)
        assert backend.has_listeners(Event)
        
        backend.clear_all_listeners()
        
        assert not backend.has_listeners(MockEvent)
        assert not backend.has_listeners(Event)
    
    def test_get_listener_count(self):
        """Test getting listener count."""
        backend = InProcessBackend()
        mock_listener1 = Mock()
        mock_listener2 = Mock()
        
        assert backend.get_listener_count(MockEvent) == 0
        
        backend.add_listener(MockEvent, mock_listener1)
        assert backend.get_listener_count(MockEvent) == 1
        
        backend.add_listener(MockEvent, mock_listener2)
        assert backend.get_listener_count(MockEvent) == 2
    
    def test_get_all_event_classes(self):
        """Test getting all event classes with listeners."""
        backend = InProcessBackend()
        mock_listener = Mock()
        
        # Initially no event classes
        assert len(backend.get_all_event_classes()) == 0
        
        # Add listeners for different event classes
        backend.add_listener(MockEvent, mock_listener)
        backend.add_listener(Event, mock_listener)
        
        event_classes = backend.get_all_event_classes()
        assert MockEvent in event_classes
        assert Event in event_classes
        assert len(event_classes) == 2
    
    def test_priority_ordering(self):
        """Test that listeners are properly ordered by priority."""
        backend = InProcessBackend()
        
        # Create listeners with different priorities
        listeners = []
        for i in range(5):
            def create_listener(index):
                def listener(event):
                    listeners.append(index)
                return listener
            
            backend.add_listener(MockEvent, create_listener(i), priority=i)
        
        # Dispatch event
        event = MockEvent()
        backend.dispatch(event)
        
        # Check that listeners were called in priority order (highest first)
        assert listeners == [4, 3, 2, 1, 0]
    
    def test_negative_priority(self):
        """Test that negative priorities work correctly."""
        backend = InProcessBackend()
        mock_listener1 = Mock()
        mock_listener2 = Mock()
        
        backend.add_listener(MockEvent, mock_listener1, priority=-10)
        backend.add_listener(MockEvent, mock_listener2, priority=0)
        
        listeners = backend.get_listeners(MockEvent)
        assert listeners[0] == mock_listener2  # Higher priority first
        assert listeners[1] == mock_listener1  # Lower priority second
