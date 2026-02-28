"""
Tests for the ImmutableEventDispatcher class.
"""

import pytest
from unittest.mock import Mock

from ..event import Event
from ..event_dispatcher import EventDispatcher
from ..immutable_event_dispatcher import ImmutableEventDispatcher


class MockEvent(Event):
    """Test event class."""
    pass


@pytest.fixture
def event_dispatcher():
    """EventDispatcher instance for testing."""
    return EventDispatcher()


@pytest.fixture
def immutable_dispatcher(event_dispatcher):
    """ImmutableEventDispatcher instance wrapping the event dispatcher."""
    return ImmutableEventDispatcher(event_dispatcher)


@pytest.fixture
def test_event():
    """Test event instance."""
    return MockEvent()


@pytest.fixture
def mock_listener():
    """Mock listener for testing."""
    return Mock()


def test_init_with_dispatcher(event_dispatcher):
    """Test initialization with a valid dispatcher."""
    immutable_dispatcher = ImmutableEventDispatcher(event_dispatcher)
    
    assert immutable_dispatcher.backend == event_dispatcher.backend


def test_init_with_invalid_dispatcher():
    """Test initialization with invalid dispatcher raises error."""
    with pytest.raises(ValueError, match="Dispatcher must be an instance of EventDispatcher"):
        ImmutableEventDispatcher("invalid")


def test_dispatch_event(immutable_dispatcher, event_dispatcher, test_event, mock_listener):
    """Test that immutable dispatcher can dispatch events."""
    # Add a listener to the underlying dispatcher
    event_dispatcher.add_listener(MockEvent, mock_listener)
    
    # Dispatch through immutable dispatcher
    result = immutable_dispatcher.dispatch(test_event)
    
    assert result == test_event
    mock_listener.assert_called_once_with(test_event)


def test_has_listeners(immutable_dispatcher, event_dispatcher, test_event, mock_listener):
    """Test checking if event has listeners."""
    # Initially no listeners
    assert not immutable_dispatcher.has_listeners(MockEvent)
    
    # Add listener to underlying dispatcher
    event_dispatcher.add_listener(MockEvent, mock_listener)
    
    # Check through immutable dispatcher
    assert immutable_dispatcher.has_listeners(MockEvent)


def test_get_listeners(immutable_dispatcher, event_dispatcher, test_event):
    """Test getting listeners for an event."""
    # Add listeners to underlying dispatcher
    mock_listener1 = Mock()
    mock_listener2 = Mock()
    event_dispatcher.add_listener(MockEvent, mock_listener1)
    event_dispatcher.add_listener(MockEvent, mock_listener2)
    
    # Get listeners through immutable dispatcher
    listeners = immutable_dispatcher.get_listeners(MockEvent)
    
    assert len(listeners) == 2
    assert mock_listener1 in listeners
    assert mock_listener2 in listeners


def test_get_listener_count(immutable_dispatcher, event_dispatcher, test_event):
    """Test getting listener count."""
    # Initially no listeners
    assert immutable_dispatcher.get_listener_count(MockEvent) == 0
    
    # Add listeners to underlying dispatcher
    mock_listener1 = Mock()
    mock_listener2 = Mock()
    event_dispatcher.add_listener(MockEvent, mock_listener1)
    event_dispatcher.add_listener(MockEvent, mock_listener2)
    
    # Check count through immutable dispatcher
    assert immutable_dispatcher.get_listener_count(MockEvent) == 2


def test_get_all_event_classes(immutable_dispatcher, event_dispatcher, test_event, mock_listener):
    """Test getting all event classes with listeners."""
    # Initially no event classes
    assert len(immutable_dispatcher.get_all_event_classes()) == 0
    
    # Add listeners to underlying dispatcher
    event_dispatcher.add_listener(MockEvent, mock_listener)
    
    # Check event classes through immutable dispatcher
    event_classes = immutable_dispatcher.get_all_event_classes()
    assert MockEvent in event_classes


def test_backend_property(immutable_dispatcher, event_dispatcher):
    """Test that backend property returns the underlying backend."""
    assert immutable_dispatcher.backend == event_dispatcher.backend


def test_string_representation(immutable_dispatcher):
    """Test string representation of immutable dispatcher."""
    str_repr = str(immutable_dispatcher)
    assert "ImmutableEventDispatcher" in str_repr
    assert "wrapping" in str_repr


def test_repr_representation(immutable_dispatcher):
    """Test detailed string representation of immutable dispatcher."""
    repr_str = repr(immutable_dispatcher)
    assert "ImmutableEventDispatcher" in repr_str
    assert "dispatcher" in repr_str


def test_no_modification_methods(immutable_dispatcher):
    """Test that immutable dispatcher doesn't expose modification methods."""
    # These methods should not exist on the immutable dispatcher
    assert not hasattr(immutable_dispatcher, 'add_listener')
    assert not hasattr(immutable_dispatcher, 'remove_listener')
    assert not hasattr(immutable_dispatcher, 'add_subscriber')
    assert not hasattr(immutable_dispatcher, 'remove_subscriber')
    assert not hasattr(immutable_dispatcher, 'clear_listeners')
    assert not hasattr(immutable_dispatcher, 'clear_all_listeners')
    assert not hasattr(immutable_dispatcher, 'set_backend')


def test_read_only_behavior(immutable_dispatcher, event_dispatcher, test_event, mock_listener):
    """Test that immutable dispatcher provides read-only access."""
    # Add listener to underlying dispatcher
    event_dispatcher.add_listener(MockEvent, mock_listener)
    
    # Verify immutable dispatcher can read the state
    assert immutable_dispatcher.has_listeners(MockEvent)
    assert immutable_dispatcher.get_listener_count(MockEvent) == 1
    
    # Remove listener from underlying dispatcher
    event_dispatcher.remove_listener(MockEvent, mock_listener)
    
    # Verify immutable dispatcher reflects the change
    assert not immutable_dispatcher.has_listeners(MockEvent)
    assert immutable_dispatcher.get_listener_count(MockEvent) == 0
