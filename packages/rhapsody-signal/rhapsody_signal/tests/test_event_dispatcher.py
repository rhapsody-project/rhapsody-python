"""
Tests for the EventDispatcher class.
"""

from typing import Any, Callable, List, Optional, Type
from unittest.mock import Mock

import pytest

from ..backends import BackendInterface
from ..event import Event
from ..event_dispatcher import EventDispatcher
from ..event_subscriber_interface import EventSubscriberInterface


class MockEvent(Event):
    """Test event class."""


class MockEventSubscriber(EventSubscriberInterface):
    """Test event subscriber."""

    def __init__(self) -> None:
        self.user_created_called = False
        self.user_deleted_called = False

    def get_subscribed_events(self) -> dict:
        return {MockEvent: [self.on_test_event]}

    def on_test_event(self, event: Event) -> None:
        self.user_created_called = True


class MockBackend(BackendInterface):
    """Mock backend that implements BackendInterface for testing."""

    def __init__(self, name: str = "mock") -> None:
        self.name = name
        self.listeners: dict = {}

    def add_listener(
        self,
        event_class: Type[Event],
        listener: Callable[[Event], Any],
        priority: int = 0,
    ) -> None:
        if event_class not in self.listeners:
            self.listeners[event_class] = []
        self.listeners[event_class].append((listener, priority))
        # Sort by priority (highest first)
        self.listeners[event_class].sort(key=lambda x: x[1], reverse=True)

    def remove_listener(
        self, event_class: Type[Event], listener: Callable[[Event], Any]
    ) -> None:
        if event_class in self.listeners:
            self.listeners[event_class] = [
                (lstnr, p)
                for lstnr, p in self.listeners[event_class]
                if lstnr != listener
            ]

    def get_listeners(self, event_class: Type[Event]) -> List[Callable[[Event], Any]]:
        if event_class in self.listeners:
            return [listener for listener, _ in self.listeners[event_class]]
        return []

    def has_listeners(self, event_class: Type[Event]) -> bool:
        return event_class in self.listeners and len(self.listeners[event_class]) > 0

    def dispatch(self, event: Event) -> Event:
        # Check for listeners registered to the exact event type and all parent classes
        event_type = type(event)
        event_classes_to_check = [event_type]

        # Add all parent classes
        current_class: Optional[type] = event_type.__bases__[0]
        while current_class is not None and current_class != object:
            event_classes_to_check.append(current_class)
            current_class = (
                current_class.__bases__[0] if current_class.__bases__ else None
            )

        # Call listeners for all matching event classes
        for event_class in event_classes_to_check:
            if event_class in self.listeners:
                for listener, _ in self.listeners[event_class]:
                    listener(event)

        return event

    def clear_listeners(self, event_class: Type[Event]) -> None:
        if event_class in self.listeners:
            del self.listeners[event_class]

    def clear_all_listeners(self) -> None:
        self.listeners.clear()

    def get_all_event_classes(self) -> List[Type[Event]]:
        """Get all event classes that have listeners registered."""
        return list(self.listeners.keys())


class FailingBackend(MockBackend):
    """Mock backend that fails during dispatch for testing error handling."""

    def dispatch(self, event: Event) -> Event:
        raise Exception(f"Backend {self.name} failed to dispatch event")


@pytest.fixture
def event_dispatcher() -> EventDispatcher:
    """EventDispatcher instance for testing."""
    return EventDispatcher()


@pytest.fixture
def custom_backend_dispatcher() -> EventDispatcher:
    """EventDispatcher with custom backend."""
    mock_backend = MockBackend()
    return EventDispatcher(default_backend=mock_backend)


@pytest.fixture
def multi_backend_dispatcher() -> EventDispatcher:
    """EventDispatcher with multiple backends for testing."""
    dispatcher = EventDispatcher()

    # Add multiple backends
    dispatcher.add_backend("default", MockBackend("default"))
    dispatcher.add_backend("rabbitmq", MockBackend("rabbitmq"))
    dispatcher.add_backend("redis", MockBackend("redis"))

    return dispatcher


@pytest.fixture
def test_event() -> MockEvent:
    """Test event instance."""
    return MockEvent()


@pytest.fixture
def test_subscriber() -> MockEventSubscriber:
    """Test event subscriber instance."""
    return MockEventSubscriber()


@pytest.fixture
def mock_listener() -> Mock:
    """Mock listener for testing."""
    return Mock()


# Basic initialization tests
def test_init_default_backend(event_dispatcher: EventDispatcher) -> None:
    """Test that EventDispatcher initializes with default backend."""
    assert event_dispatcher.backend is not None
    assert hasattr(event_dispatcher.backend, "add_listener")
    assert "default" in event_dispatcher.backends
    assert len(event_dispatcher.backends) == 1


def test_init_custom_backend(custom_backend_dispatcher: EventDispatcher) -> None:
    """Test that EventDispatcher can use custom backend."""
    assert custom_backend_dispatcher.backend is not None
    assert hasattr(custom_backend_dispatcher.backend, "add_listener")
    assert "default" in custom_backend_dispatcher.backends


def test_init_no_backend() -> None:
    """Test that EventDispatcher initializes with InProcessBackend when no backend provided."""
    dispatcher = EventDispatcher()
    assert "default" in dispatcher.backends
    assert len(dispatcher.backends) == 1


# Multiple backend management tests
def test_add_backend(multi_backend_dispatcher: EventDispatcher) -> None:
    """Test adding a new backend."""
    dispatcher = EventDispatcher()

    # Add a new backend
    mock_backend = MockBackend("new_backend")
    dispatcher.add_backend("new_backend", mock_backend)

    assert "new_backend" in dispatcher.backends
    assert dispatcher.get_backend("new_backend") == mock_backend


def test_add_backend_invalid_interface() -> None:
    """Test that adding invalid backend raises error."""
    dispatcher = EventDispatcher()

    with pytest.raises(ValueError, match="Backend must implement BackendInterface"):
        dispatcher.add_backend("invalid", "not_a_backend")  # type: ignore[arg-type]


def test_add_backend_invalid_name() -> None:
    """Test that adding backend with invalid name raises error."""
    dispatcher = EventDispatcher()
    mock_backend = MockBackend()

    with pytest.raises(ValueError, match="Backend name must be a non-empty string"):
        dispatcher.add_backend("", mock_backend)

    with pytest.raises(ValueError, match="Backend name must be a non-empty string"):
        dispatcher.add_backend(None, mock_backend)  # type: ignore[arg-type]


def test_remove_backend(multi_backend_dispatcher: EventDispatcher) -> None:
    """Test removing a backend."""
    dispatcher = multi_backend_dispatcher

    # Remove a backend
    dispatcher.remove_backend("redis")
    assert "redis" not in dispatcher.backends
    assert dispatcher.get_backend("redis") is None


def test_remove_backend_not_found(multi_backend_dispatcher: EventDispatcher) -> None:
    """Test removing a non-existent backend."""
    dispatcher = multi_backend_dispatcher

    # Should not raise an error
    dispatcher.remove_backend("non_existent")
    assert len(dispatcher.backends) == 3


def test_remove_last_backend() -> None:
    """Test that removing the last backend raises error."""
    dispatcher = EventDispatcher()

    with pytest.raises(ValueError, match="Cannot remove the last remaining backend"):
        dispatcher.remove_backend("default")


def test_get_backend(multi_backend_dispatcher: EventDispatcher) -> None:
    """Test getting a specific backend."""
    dispatcher = multi_backend_dispatcher

    backend = dispatcher.get_backend("rabbitmq")
    assert backend is not None
    assert backend.name == "rabbitmq"  # type: ignore[attr-defined]

    # Test getting non-existent backend
    assert dispatcher.get_backend("non_existent") is None


def test_backends_property(multi_backend_dispatcher: EventDispatcher) -> None:
    """Test the backends property returns a copy."""
    dispatcher = multi_backend_dispatcher

    backends = dispatcher.backends
    assert len(backends) == 3
    assert "default" in backends
    assert "rabbitmq" in backends
    assert "redis" in backends

    # Verify it's a copy, not the original
    backends["new"] = MockBackend()
    assert "new" not in dispatcher.backends


# Backend-specific listener management tests
def test_add_listener_to_specific_backend(
    multi_backend_dispatcher: EventDispatcher, mock_listener: Mock
) -> None:
    """Test adding a listener to a specific backend."""
    dispatcher = multi_backend_dispatcher

    # Add listener to specific backend
    dispatcher.add_listener(MockEvent, mock_listener, backends="rabbitmq")

    # Check that only the specified backend has the listener
    assert dispatcher.has_listeners(MockEvent, backends="rabbitmq")
    assert not dispatcher.has_listeners(MockEvent, backends="default")
    assert not dispatcher.has_listeners(MockEvent, backends="redis")


def test_add_listener_to_multiple_backends(
    multi_backend_dispatcher: EventDispatcher, mock_listener: Mock
) -> None:
    """Test adding a listener to multiple specific backends."""
    dispatcher = multi_backend_dispatcher

    # Add listener to multiple backends
    dispatcher.add_listener(MockEvent, mock_listener, backends=["default", "redis"])

    # Check that specified backends have the listener
    assert dispatcher.has_listeners(MockEvent, backends="default")
    assert dispatcher.has_listeners(MockEvent, backends="redis")
    assert not dispatcher.has_listeners(MockEvent, backends="rabbitmq")


def test_add_listener_to_all_backends(
    multi_backend_dispatcher: EventDispatcher, mock_listener: Mock
) -> None:
    """Test adding a listener to all backends (default behavior)."""
    dispatcher = multi_backend_dispatcher

    # Add listener to all backends
    dispatcher.add_listener(MockEvent, mock_listener)

    # Check that all backends have the listener
    assert dispatcher.has_listeners(MockEvent, backends="default")
    assert dispatcher.has_listeners(MockEvent, backends="rabbitmq")
    assert dispatcher.has_listeners(MockEvent, backends="redis")


def test_remove_listener_from_specific_backend(
    multi_backend_dispatcher: EventDispatcher, mock_listener: Mock
) -> None:
    """Test removing a listener from a specific backend."""
    dispatcher = multi_backend_dispatcher

    # Add listener to all backends
    dispatcher.add_listener(MockEvent, mock_listener)

    # Remove from specific backend
    dispatcher.remove_listener(MockEvent, mock_listener, backends="rabbitmq")

    # Check that only the specified backend no longer has the listener
    assert dispatcher.has_listeners(MockEvent, backends="default")
    assert not dispatcher.has_listeners(MockEvent, backends="rabbitmq")
    assert dispatcher.has_listeners(MockEvent, backends="redis")


def test_remove_listener_from_multiple_backends(
    multi_backend_dispatcher: EventDispatcher, mock_listener: Mock
) -> None:
    """Test removing a listener from multiple specific backends."""
    dispatcher = multi_backend_dispatcher

    # Add listener to all backends
    dispatcher.add_listener(MockEvent, mock_listener)

    # Remove from multiple backends
    dispatcher.remove_listener(MockEvent, mock_listener, backends=["default", "redis"])

    # Check that specified backends no longer have the listener
    assert not dispatcher.has_listeners(MockEvent, backends="default")
    assert dispatcher.has_listeners(MockEvent, backends="rabbitmq")
    assert not dispatcher.has_listeners(MockEvent, backends="redis")


def test_remove_listener_from_all_backends(
    multi_backend_dispatcher: EventDispatcher, mock_listener: Mock
) -> None:
    """Test removing a listener from all backends."""
    dispatcher = multi_backend_dispatcher

    # Add listener to all backends
    dispatcher.add_listener(MockEvent, mock_listener)

    # Remove from all backends
    dispatcher.remove_listener(MockEvent, mock_listener)

    # Check that no backends have the listener
    assert not dispatcher.has_listeners(MockEvent, backends="default")
    assert not dispatcher.has_listeners(MockEvent, backends="rabbitmq")
    assert not dispatcher.has_listeners(MockEvent, backends="redis")


# Backend-specific subscriber management tests
def test_add_subscriber_to_specific_backend(
    multi_backend_dispatcher: EventDispatcher, test_subscriber: MockEventSubscriber
) -> None:
    """Test adding a subscriber to a specific backend."""
    dispatcher = multi_backend_dispatcher

    # Add subscriber to specific backend
    dispatcher.add_subscriber(test_subscriber, backends="redis")

    # Check that only the specified backend has the subscriber
    assert dispatcher.has_listeners(MockEvent, backends="redis")
    assert not dispatcher.has_listeners(MockEvent, backends="default")
    assert not dispatcher.has_listeners(MockEvent, backends="rabbitmq")


def test_add_subscriber_to_multiple_backends(
    multi_backend_dispatcher: EventDispatcher, test_subscriber: MockEventSubscriber
) -> None:
    """Test adding a subscriber to multiple specific backends."""
    dispatcher = multi_backend_dispatcher

    # Add subscriber to multiple backends
    dispatcher.add_subscriber(test_subscriber, backends=["default", "rabbitmq"])

    # Check that specified backends have the subscriber
    assert dispatcher.has_listeners(MockEvent, backends="default")
    assert dispatcher.has_listeners(MockEvent, backends="rabbitmq")
    assert not dispatcher.has_listeners(MockEvent, backends="redis")


def test_add_subscriber_to_all_backends(
    multi_backend_dispatcher: EventDispatcher, test_subscriber: MockEventSubscriber
) -> None:
    """Test adding a subscriber to all backends (default behavior)."""
    dispatcher = multi_backend_dispatcher

    # Add subscriber to all backends
    dispatcher.add_subscriber(test_subscriber)

    # Check that all backends have the subscriber
    assert dispatcher.has_listeners(MockEvent, backends="default")
    assert dispatcher.has_listeners(MockEvent, backends="rabbitmq")
    assert dispatcher.has_listeners(MockEvent, backends="redis")


def test_remove_subscriber_from_specific_backend(
    multi_backend_dispatcher: EventDispatcher, test_subscriber: MockEventSubscriber
) -> None:
    """Test removing a subscriber from a specific backend."""
    dispatcher = multi_backend_dispatcher

    # Add subscriber to all backends
    dispatcher.add_subscriber(test_subscriber)

    # Remove from specific backend
    dispatcher.remove_subscriber(test_subscriber, backends="default")

    # Check that only the specified backend no longer has the subscriber
    assert not dispatcher.has_listeners(MockEvent, backends="default")
    assert dispatcher.has_listeners(MockEvent, backends="rabbitmq")
    assert dispatcher.has_listeners(MockEvent, backends="redis")


# Backend-specific dispatching tests
def test_dispatch_to_specific_backend(
    multi_backend_dispatcher: EventDispatcher,
    test_event: MockEvent,
    mock_listener: Mock,
) -> None:
    """Test dispatching an event to a specific backend."""
    dispatcher = multi_backend_dispatcher

    # Add listener to specific backend
    dispatcher.add_listener(MockEvent, mock_listener, backends="rabbitmq")

    # Dispatch to specific backend
    result = dispatcher.dispatch(test_event, backends="rabbitmq")

    # Check that only the specified backend's listener was called
    mock_listener.assert_called_once_with(test_event)
    assert result == test_event


def test_dispatch_to_multiple_backends(
    multi_backend_dispatcher: EventDispatcher, test_event: MockEvent
) -> None:
    """Test dispatching an event to multiple specific backends."""
    dispatcher = multi_backend_dispatcher

    # Add different listeners to different backends
    listener1 = Mock()
    listener2 = Mock()

    dispatcher.add_listener(MockEvent, listener1, backends="default")
    dispatcher.add_listener(MockEvent, listener2, backends="redis")

    # Dispatch to multiple backends
    result = dispatcher.dispatch(test_event, backends=["default", "redis"])

    # Check that both listeners were called
    listener1.assert_called_once_with(test_event)
    listener2.assert_called_once_with(test_event)
    assert result == test_event


def test_dispatch_to_all_backends(
    multi_backend_dispatcher: EventDispatcher, test_event: MockEvent
) -> None:
    """Test dispatching an event to all backends (default behavior)."""
    dispatcher = multi_backend_dispatcher

    # Add different listeners to different backends
    listener1 = Mock()
    listener2 = Mock()
    listener3 = Mock()

    dispatcher.add_listener(MockEvent, listener1, backends="default")
    dispatcher.add_listener(MockEvent, listener2, backends="rabbitmq")
    dispatcher.add_listener(MockEvent, listener3, backends="redis")

    # Dispatch to all backends
    result = dispatcher.dispatch(test_event)

    # Check that all listeners were called
    listener1.assert_called_once_with(test_event)
    listener2.assert_called_once_with(test_event)
    listener3.assert_called_once_with(test_event)
    assert result == test_event


def test_dispatch_to_non_existent_backend(
    multi_backend_dispatcher: EventDispatcher, test_event: MockEvent
) -> None:
    """Test that dispatching to non-existent backend raises error."""
    dispatcher = multi_backend_dispatcher

    with pytest.raises(ValueError, match="Backend 'non_existent' not found"):
        dispatcher.dispatch(test_event, backends="non_existent")


def test_dispatch_to_multiple_non_existent_backends(
    multi_backend_dispatcher: EventDispatcher,
    test_event: MockEvent,
) -> None:
    """Test that dispatching to multiple non-existent backends raises error."""
    dispatcher = multi_backend_dispatcher

    with pytest.raises(
        ValueError, match=r"Backends not found: \['non_existent', 'another'\]"
    ):
        dispatcher.dispatch(test_event, backends=["non_existent", "another"])


def test_dispatch_with_backend_failure(
    multi_backend_dispatcher: EventDispatcher, test_event: MockEvent
) -> None:
    """Test that dispatch continues when one backend fails."""
    dispatcher = multi_backend_dispatcher

    # Add a failing backend
    failing_backend = FailingBackend("failing")
    dispatcher.add_backend("failing", failing_backend)

    # Add listeners to working and failing backends
    working_listener = Mock()
    dispatcher.add_listener(MockEvent, working_listener, backends="default")

    # Dispatch to both backends (one will fail)
    result = dispatcher.dispatch(test_event, backends=["default", "failing"])

    # Check that working listener was called and result is returned
    working_listener.assert_called_once_with(test_event)
    assert result == test_event


# Backend-specific query tests
def test_has_listeners_specific_backend(
    multi_backend_dispatcher: EventDispatcher, mock_listener: Mock
) -> None:
    """Test checking listeners in a specific backend."""
    dispatcher = multi_backend_dispatcher

    # Add listener to specific backend
    dispatcher.add_listener(MockEvent, mock_listener, backends="redis")

    # Check specific backend
    assert dispatcher.has_listeners(MockEvent, backends="redis")
    assert not dispatcher.has_listeners(MockEvent, backends="default")
    assert not dispatcher.has_listeners(MockEvent, backends="rabbitmq")


def test_get_listeners_specific_backend(
    multi_backend_dispatcher: EventDispatcher, mock_listener: Mock
) -> None:
    """Test getting listeners from a specific backend."""
    dispatcher = multi_backend_dispatcher

    # Add listener to specific backend
    dispatcher.add_listener(MockEvent, mock_listener, backends="rabbitmq")

    # Get listeners from specific backend
    listeners = dispatcher.get_listeners(MockEvent, backends="rabbitmq")
    assert len(listeners) == 1
    assert mock_listener in listeners

    # Check other backends have no listeners
    assert len(dispatcher.get_listeners(MockEvent, backends="default")) == 0
    assert len(dispatcher.get_listeners(MockEvent, backends="redis")) == 0


def test_get_listeners_multiple_backends(
    multi_backend_dispatcher: EventDispatcher,
) -> None:
    """Test getting listeners from multiple backends."""
    dispatcher = multi_backend_dispatcher

    # Add different listeners to different backends
    listener1 = Mock()
    listener2 = Mock()

    dispatcher.add_listener(MockEvent, listener1, backends="default")
    dispatcher.add_listener(MockEvent, listener2, backends="redis")

    # Get listeners from multiple backends
    listeners = dispatcher.get_listeners(MockEvent, backends=["default", "redis"])
    assert len(listeners) == 2
    assert listener1 in listeners
    assert listener2 in listeners


def test_get_listener_count_specific_backend(
    multi_backend_dispatcher: EventDispatcher,
) -> None:
    """Test getting listener count from a specific backend."""
    dispatcher = multi_backend_dispatcher

    # Add listeners to specific backend
    listener1 = Mock()
    listener2 = Mock()

    dispatcher.add_listener(MockEvent, listener1, backends="rabbitmq")
    dispatcher.add_listener(MockEvent, listener2, backends="rabbitmq")

    # Check count in specific backend
    assert dispatcher.get_listener_count(MockEvent, backends="rabbitmq") == 2
    assert dispatcher.get_listener_count(MockEvent, backends="default") == 0
    assert dispatcher.get_listener_count(MockEvent, backends="redis") == 0


def test_get_listener_count_multiple_backends(
    multi_backend_dispatcher: EventDispatcher,
) -> None:
    """Test getting listener count from multiple backends."""
    dispatcher = multi_backend_dispatcher

    # Add listeners to different backends
    listener1 = Mock()
    listener2 = Mock()
    listener3 = Mock()

    dispatcher.add_listener(MockEvent, listener1, backends="default")
    dispatcher.add_listener(MockEvent, listener2, backends="rabbitmq")
    dispatcher.add_listener(MockEvent, listener3, backends="redis")

    # Check total count across multiple backends
    total_count = dispatcher.get_listener_count(
        MockEvent, backends=["default", "rabbitmq"]
    )
    assert total_count == 2

    total_count = dispatcher.get_listener_count(
        MockEvent, backends=["default", "rabbitmq", "redis"]
    )
    assert total_count == 3


def test_get_all_event_classes_specific_backend(
    multi_backend_dispatcher: EventDispatcher,
    mock_listener: Mock,
) -> None:
    """Test getting event classes from a specific backend."""
    dispatcher = multi_backend_dispatcher

    # Add listener to specific backend
    dispatcher.add_listener(MockEvent, mock_listener, backends="default")

    # Check event classes in specific backend
    event_classes = dispatcher.get_all_event_classes(backends="default")
    assert MockEvent in event_classes

    # Check other backends have no event classes
    assert len(dispatcher.get_all_event_classes(backends="rabbitmq")) == 0
    assert len(dispatcher.get_all_event_classes(backends="redis")) == 0


# Backend-specific clearing tests
def test_clear_listeners_specific_backend(
    multi_backend_dispatcher: EventDispatcher, mock_listener: Mock
) -> None:
    """Test clearing listeners from a specific backend."""
    dispatcher = multi_backend_dispatcher

    # Add listeners to multiple backends
    dispatcher.add_listener(MockEvent, mock_listener, backends="default")
    dispatcher.add_listener(MockEvent, mock_listener, backends="redis")

    # Clear from specific backend
    dispatcher.clear_listeners(MockEvent, backends="default")

    # Check that only specified backend was cleared
    assert not dispatcher.has_listeners(MockEvent, backends="default")
    assert dispatcher.has_listeners(MockEvent, backends="redis")


def test_clear_all_listeners_specific_backend(
    multi_backend_dispatcher: EventDispatcher, mock_listener: Mock
) -> None:
    """Test clearing all listeners from a specific backend."""
    dispatcher = multi_backend_dispatcher

    # Add listeners to multiple backends
    dispatcher.add_listener(MockEvent, mock_listener, backends="default")
    dispatcher.add_listener(MockEvent, mock_listener, backends="redis")

    # Clear all from specific backend
    dispatcher.clear_all_listeners(backends="default")

    # Check that only specified backend was cleared
    assert not dispatcher.has_listeners(MockEvent, backends="default")
    assert dispatcher.has_listeners(MockEvent, backends="redis")


# Backward compatibility tests
def test_backward_compatibility_backend_property(
    event_dispatcher: EventDispatcher,
) -> None:
    """Test that the backend property still works for backward compatibility."""
    assert event_dispatcher.backend is not None
    assert hasattr(event_dispatcher.backend, "add_listener")


def test_backward_compatibility_set_backend(event_dispatcher: EventDispatcher) -> None:
    """Test that set_backend still works for backward compatibility."""
    new_backend = MockBackend()

    event_dispatcher.set_backend(new_backend)
    assert event_dispatcher.backend == new_backend
    assert event_dispatcher.get_backend("default") == new_backend


# Error handling tests
def test_invalid_backend_type_in_resolve_backend_names() -> None:
    """Test that invalid backend type raises error."""
    dispatcher = EventDispatcher()

    with pytest.raises(
        ValueError, match="Backends must be None, a string, or a list of strings"
    ):
        dispatcher.dispatch(MockEvent(), backends=123)  # type: ignore[arg-type]


# Legacy tests (maintained for backward compatibility)
def test_add_listener(
    event_dispatcher: EventDispatcher, test_event: MockEvent, mock_listener: Mock
) -> None:
    """Test adding a listener (legacy test)."""
    event_dispatcher.add_listener(MockEvent, mock_listener)

    assert event_dispatcher.has_listeners(MockEvent)
    assert mock_listener in event_dispatcher.get_listeners(MockEvent)


def test_add_listener_with_priority(
    event_dispatcher: EventDispatcher, test_event: MockEvent
) -> None:
    """Test adding listeners with different priorities (legacy test)."""
    low_priority = Mock()
    high_priority = Mock()

    event_dispatcher.add_listener(MockEvent, low_priority, priority=0)
    event_dispatcher.add_listener(MockEvent, high_priority, priority=10)

    listeners = event_dispatcher.get_listeners(MockEvent)
    assert listeners[0] == high_priority
    assert listeners[1] == low_priority


def test_remove_listener(
    event_dispatcher: EventDispatcher, test_event: MockEvent, mock_listener: Mock
) -> None:
    """Test removing a listener (legacy test)."""
    event_dispatcher.add_listener(MockEvent, mock_listener)
    assert event_dispatcher.has_listeners(MockEvent)

    event_dispatcher.remove_listener(MockEvent, mock_listener)
    assert not event_dispatcher.has_listeners(MockEvent)


def test_add_subscriber(
    event_dispatcher: EventDispatcher, test_subscriber: MockEventSubscriber
) -> None:
    """Test adding an event subscriber (legacy test)."""
    event_dispatcher.add_subscriber(test_subscriber)

    assert event_dispatcher.has_listeners(MockEvent)
    assert len(event_dispatcher.get_listeners(MockEvent)) == 1


def test_remove_subscriber(
    event_dispatcher: EventDispatcher, test_subscriber: MockEventSubscriber
) -> None:
    """Test removing an event subscriber (legacy test)."""
    event_dispatcher.add_subscriber(test_subscriber)
    assert event_dispatcher.has_listeners(MockEvent)

    event_dispatcher.remove_subscriber(test_subscriber)
    assert not event_dispatcher.has_listeners(MockEvent)


def test_dispatch_event(
    event_dispatcher: EventDispatcher, test_event: MockEvent, mock_listener: Mock
) -> None:
    """Test dispatching an event (legacy test)."""
    event_dispatcher.add_listener(MockEvent, mock_listener)
    result = event_dispatcher.dispatch(test_event)

    mock_listener.assert_called_once_with(test_event)
    assert result == test_event


def test_dispatch_event_no_listeners(
    event_dispatcher: EventDispatcher, test_event: MockEvent
) -> None:
    """Test dispatching an event with no listeners (legacy test)."""
    result = event_dispatcher.dispatch(test_event)

    assert result == test_event


def test_event_propagation_stop(
    event_dispatcher: EventDispatcher, test_event: MockEvent
) -> None:
    """Test that event propagation can be stopped (legacy test)."""

    def first_listener(event: Event) -> None:
        event.stop_propagation()

    def second_listener(event: Event) -> None:
        # This should not be called
        assert False, "Second listener should not be called"

    event_dispatcher.add_listener(MockEvent, first_listener, priority=10)
    event_dispatcher.add_listener(MockEvent, second_listener, priority=0)

    event_dispatcher.dispatch(test_event)

    assert test_event.is_propagation_stopped()


def test_clear_listeners(
    event_dispatcher: EventDispatcher, test_event: MockEvent, mock_listener: Mock
) -> None:
    """Test clearing listeners for a specific event (legacy test)."""
    event_dispatcher.add_listener(MockEvent, mock_listener)
    assert event_dispatcher.has_listeners(MockEvent)

    event_dispatcher.clear_listeners(MockEvent)
    assert not event_dispatcher.has_listeners(MockEvent)


def test_clear_all_listeners(
    event_dispatcher: EventDispatcher, test_event: MockEvent, mock_listener: Mock
) -> None:
    """Test clearing all listeners (legacy test)."""
    event_dispatcher.add_listener(MockEvent, mock_listener)
    assert event_dispatcher.has_listeners(MockEvent)

    event_dispatcher.clear_all_listeners()
    assert not event_dispatcher.has_listeners(MockEvent)


def test_get_listener_count(
    event_dispatcher: EventDispatcher, test_event: MockEvent
) -> None:
    """Test getting listener count (legacy test)."""
    mock_listener1 = Mock()
    mock_listener2 = Mock()

    assert event_dispatcher.get_listener_count(MockEvent) == 0

    event_dispatcher.add_listener(MockEvent, mock_listener1)
    assert event_dispatcher.get_listener_count(MockEvent) == 1

    event_dispatcher.add_listener(MockEvent, mock_listener2)
    assert event_dispatcher.get_listener_count(MockEvent) == 2


def test_set_backend_invalid(event_dispatcher: EventDispatcher) -> None:
    """Test setting an invalid backend raises error (legacy test)."""
    with pytest.raises(ValueError, match="Backend must implement BackendInterface"):
        event_dispatcher.set_backend("invalid")  # type: ignore[arg-type]


def test_add_subscriber_invalid(event_dispatcher: EventDispatcher) -> None:
    """Test adding invalid subscriber raises error (legacy test)."""
    with pytest.raises(
        ValueError, match="Subscriber must implement EventSubscriberInterface"
    ):
        event_dispatcher.add_subscriber("invalid")  # type: ignore[arg-type]
