"""
Integration tests for Rhapsody Signal with audit events.

This module demonstrates how the Rhapsody Signal framework can be used
with audit events, similar to what might be needed in the rhapsody-audit module.
"""

from datetime import datetime
from typing import Any, Callable, Dict, List, Optional, Type
from unittest.mock import Mock

import pytest

from ..backends import BackendInterface
from ..event import Event
from ..event_dispatcher import EventDispatcher
from ..event_subscriber_interface import EventSubscriberInterface
from ..generic_event import GenericEvent


class MockBackend(BackendInterface):
    """Mock backend for testing multiple backend scenarios."""

    def __init__(self, name: str = "mock") -> None:
        self.name = name
        self.listeners: dict = {}
        self.dispatched_events: list = []

    def add_listener(
        self,
        event_class: Type[Event],
        listener: Callable[[Event], Any],
        priority: int = 0,
    ) -> None:
        if event_class not in self.listeners:
            self.listeners[event_class] = []
        self.listeners[event_class].append((listener, priority))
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
        self.dispatched_events.append(event)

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


class AuditEvent(Event):
    """
    Base audit event class.

    This represents the kind of event that might be used in the
    rhapsody-audit module for tracking system activities.
    """

    def __init__(
        self,
        action: str,
        resource: str,
        user_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        super().__init__(metadata or {})
        self.action = action
        self.resource = resource
        self.user_id = user_id
        self.timestamp = datetime.now()
        self.audit_id = f"audit_{self.timestamp.timestamp()}_{hash(action + resource)}"


class UserActionAuditEvent(AuditEvent):
    """Audit event for user actions."""

    def __init__(
        self,
        action: str,
        user_id: str,
        resource: str,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        super().__init__(action, resource, user_id, metadata)
        self.event_type = "user_action"


class SystemAuditEvent(AuditEvent):
    """Audit event for system activities."""

    def __init__(
        self, action: str, resource: str, metadata: Optional[Dict[str, Any]] = None
    ) -> None:
        super().__init__(action, resource, None, metadata)
        self.event_type = "system"


class SimpleAuditLogger(EventSubscriberInterface):
    """Simple subscriber that logs audit events."""

    def __init__(self) -> None:
        self.logged_events: list = []

    def get_subscribed_events(self) -> dict:
        return {AuditEvent: [self.log_event]}

    def log_event(self, event: AuditEvent) -> None:
        """Log any audit event."""
        self.logged_events.append(event)


class AuditLogger(EventSubscriberInterface):
    """Subscriber that logs audit events to a file or database."""

    def __init__(self) -> None:
        self.logged_events: list = []

    def get_subscribed_events(self) -> dict:
        return {
            UserActionAuditEvent: [self.log_user_action],
            SystemAuditEvent: [self.log_system_event],
            GenericEvent: [self.log_generic_event],
        }

    def log_user_action(self, event: UserActionAuditEvent) -> None:
        """Log user action events with special handling."""
        self.logged_events.append(
            {
                "type": "user_action",
                "event": event,
                "timestamp": event.timestamp,
                "user_id": event.user_id,
            }
        )

    def log_system_event(self, event: SystemAuditEvent) -> None:
        """Log system events with special handling."""
        self.logged_events.append(
            {"type": "system", "event": event, "timestamp": event.timestamp}
        )

    def log_generic_event(self, event: GenericEvent) -> None:
        """Log generic events."""
        self.logged_events.append(
            {"type": "generic", "event": event, "timestamp": datetime.now()}
        )


class DatabaseAuditLogger(EventSubscriberInterface):
    """Subscriber that logs audit events to a database."""

    def __init__(self) -> None:
        self.logged_events: list = []

    def get_subscribed_events(self) -> dict:
        return {AuditEvent: [self.log_to_database]}

    def log_to_database(self, event: AuditEvent) -> None:
        """Log audit event to database."""
        self.logged_events.append(
            {
                "type": "database",
                "event": event,
                "timestamp": event.timestamp,
                "backend": "database",
            }
        )


class MessageQueueAuditLogger(EventSubscriberInterface):
    """Subscriber that publishes audit events to message queues."""

    def __init__(self) -> None:
        self.published_events: list = []

    def get_subscribed_events(self) -> dict:
        return {AuditEvent: [self.publish_to_queue]}

    def publish_to_queue(self, event: AuditEvent) -> None:
        """Publish audit event to message queue."""
        self.published_events.append(
            {
                "type": "message_queue",
                "event": event,
                "timestamp": event.timestamp,
                "backend": "message_queue",
            }
        )


class CacheAuditLogger(EventSubscriberInterface):
    """Subscriber that caches audit events."""

    def __init__(self) -> None:
        self.cached_events: list = []

    def get_subscribed_events(self) -> dict:
        return {AuditEvent: [self.cache_event]}

    def cache_event(self, event: AuditEvent) -> None:
        """Cache audit event."""
        self.cached_events.append(
            {
                "type": "cache",
                "event": event,
                "timestamp": event.timestamp,
                "backend": "cache",
            }
        )


# Test fixtures
@pytest.fixture
def multi_backend_dispatcher() -> EventDispatcher:
    """EventDispatcher with multiple backends for integration testing."""
    dispatcher = EventDispatcher()

    # Add multiple backends representing different systems
    dispatcher.add_backend("default", MockBackend("default"))
    dispatcher.add_backend("database", MockBackend("database"))
    dispatcher.add_backend("message_queue", MockBackend("message_queue"))
    dispatcher.add_backend("cache", MockBackend("cache"))

    return dispatcher


@pytest.fixture
def audit_loggers() -> Dict[str, Any]:
    """Collection of different audit loggers."""
    return {
        "simple": SimpleAuditLogger(),
        "audit": AuditLogger(),
        "database": DatabaseAuditLogger(),
        "message_queue": MessageQueueAuditLogger(),
        "cache": CacheAuditLogger(),
    }


@pytest.fixture
def test_events() -> Dict[str, Any]:
    """Collection of test events."""
    return {
        "user_action": UserActionAuditEvent("login", "user123", "auth_system"),
        "system": SystemAuditEvent("backup", "database"),
        "generic": GenericEvent("test", {"key": "value"}),
    }


# Basic integration tests
def test_multi_backend_initialization(
    multi_backend_dispatcher: EventDispatcher,
) -> None:
    """Test that multiple backends are properly initialized."""
    dispatcher = multi_backend_dispatcher

    assert len(dispatcher.backends) == 4
    assert "default" in dispatcher.backends
    assert "database" in dispatcher.backends
    assert "message_queue" in dispatcher.backends
    assert "cache" in dispatcher.backends


def test_add_loggers_to_all_backends(
    multi_backend_dispatcher: EventDispatcher, audit_loggers: Dict[str, Any]
) -> None:
    """Test adding audit loggers to all backends."""
    dispatcher = multi_backend_dispatcher

    # Add all loggers to all backends
    for logger in audit_loggers.values():
        dispatcher.add_subscriber(logger)

    # Verify all backends have listeners
    for backend_name in dispatcher.backends:
        assert dispatcher.has_listeners(AuditEvent, backends=backend_name)
        assert dispatcher.has_listeners(UserActionAuditEvent, backends=backend_name)
        assert dispatcher.has_listeners(SystemAuditEvent, backends=backend_name)
        assert dispatcher.has_listeners(GenericEvent, backends=backend_name)


def test_add_loggers_to_specific_backends(
    multi_backend_dispatcher: EventDispatcher, audit_loggers: Dict[str, Any]
) -> None:
    """Test adding audit loggers to specific backends."""
    dispatcher = multi_backend_dispatcher

    # Add database logger only to database backend
    dispatcher.add_subscriber(audit_loggers["database"], backends="database")

    # Add message queue logger only to message queue backend
    dispatcher.add_subscriber(audit_loggers["message_queue"], backends="message_queue")

    # Add cache logger only to cache backend
    dispatcher.add_subscriber(audit_loggers["cache"], backends="cache")

    # Verify specific backends have the right listeners
    assert dispatcher.has_listeners(AuditEvent, backends="database")
    assert dispatcher.has_listeners(AuditEvent, backends="message_queue")
    assert dispatcher.has_listeners(AuditEvent, backends="cache")

    # Verify default backend has no listeners
    assert not dispatcher.has_listeners(AuditEvent, backends="default")


def test_dispatch_to_all_backends(
    multi_backend_dispatcher: EventDispatcher,
    audit_loggers: Dict[str, Any],
    test_events: Dict[str, Any],
) -> None:
    """Test dispatching events to all backends."""
    dispatcher = multi_backend_dispatcher

    # Add all loggers to all backends
    for logger in audit_loggers.values():
        dispatcher.add_subscriber(logger)

    # Dispatch a user action event
    user_event = test_events["user_action"]
    dispatcher.dispatch(user_event)

    # Verify all backends received the event
    for backend_name in dispatcher.backends:
        backend = dispatcher.get_backend(backend_name)
        assert len(backend.dispatched_events) == 1  # type: ignore[union-attr]
        assert backend.dispatched_events[0] == user_event  # type: ignore[union-attr]

    # Verify all loggers processed the event
    # Since each logger is registered to all backends, they should receive the event once per backend
    num_backends = len(dispatcher.backends)
    assert len(audit_loggers["simple"].logged_events) == num_backends
    assert len(audit_loggers["audit"].logged_events) == num_backends
    assert len(audit_loggers["database"].logged_events) == num_backends
    assert len(audit_loggers["message_queue"].published_events) == num_backends
    assert len(audit_loggers["cache"].cached_events) == num_backends


def test_dispatch_to_specific_backends(
    multi_backend_dispatcher: EventDispatcher,
    audit_loggers: Dict[str, Any],
    test_events: Dict[str, Any],
) -> None:
    """Test dispatching events to specific backends only."""
    dispatcher = multi_backend_dispatcher

    # Add loggers to specific backends
    dispatcher.add_subscriber(audit_loggers["database"], backends="database")
    dispatcher.add_subscriber(audit_loggers["message_queue"], backends="message_queue")

    # Dispatch a system event only to database and message queue
    system_event = test_events["system"]
    dispatcher.dispatch(system_event, backends=["database", "message_queue"])

    # Verify only specified backends received the event
    database_backend = dispatcher.get_backend("database")
    message_queue_backend = dispatcher.get_backend("message_queue")
    default_backend = dispatcher.get_backend("default")
    cache_backend = dispatcher.get_backend("cache")

    assert len(database_backend.dispatched_events) == 1  # type: ignore[union-attr]
    assert len(message_queue_backend.dispatched_events) == 1  # type: ignore[union-attr]
    assert len(default_backend.dispatched_events) == 0  # type: ignore[union-attr]
    assert len(cache_backend.dispatched_events) == 0  # type: ignore[union-attr]

    # Verify only specified loggers processed the event
    # Each logger should receive the event once per backend they're registered to
    assert len(audit_loggers["database"].logged_events) == 1
    assert len(audit_loggers["message_queue"].published_events) == 1


def test_dispatch_to_single_backend(
    multi_backend_dispatcher: EventDispatcher,
    audit_loggers: Dict[str, Any],
    test_events: Dict[str, Any],
) -> None:
    """Test dispatching events to a single backend."""
    dispatcher = multi_backend_dispatcher

    # Add cache logger only to cache backend
    dispatcher.add_subscriber(audit_loggers["cache"], backends="cache")

    # Dispatch an audit event only to cache (not a generic event)
    audit_event = test_events[
        "user_action"
    ]  # Use UserActionAuditEvent which inherits from AuditEvent
    dispatcher.dispatch(audit_event, backends="cache")

    # Verify only cache backend received the event
    cache_backend = dispatcher.get_backend("cache")
    default_backend = dispatcher.get_backend("default")

    assert len(cache_backend.dispatched_events) == 1  # type: ignore[union-attr]
    assert len(default_backend.dispatched_events) == 0  # type: ignore[union-attr]

    # Verify only cache logger processed the event
    # Cache logger should receive the event once since it's only registered to one backend
    assert len(audit_loggers["cache"].cached_events) == 1


def test_backend_failure_handling(
    multi_backend_dispatcher: EventDispatcher,
    audit_loggers: Dict[str, Any],
    test_events: Dict[str, Any],
) -> None:
    """Test that dispatch continues when one backend fails."""
    dispatcher = multi_backend_dispatcher

    # Add a failing backend
    failing_backend = FailingBackend("failing")
    dispatcher.add_backend("failing", failing_backend)

    # Add loggers to working and failing backends
    dispatcher.add_subscriber(audit_loggers["database"], backends="database")
    dispatcher.add_subscriber(audit_loggers["message_queue"], backends="message_queue")

    # Dispatch to both working and failing backends
    user_event = test_events["user_action"]
    result = dispatcher.dispatch(
        user_event, backends=["database", "failing", "message_queue"]
    )

    # Verify working backends processed the event
    # Each logger should receive the event once per backend they're registered to
    assert len(audit_loggers["database"].logged_events) == 1
    assert len(audit_loggers["message_queue"].published_events) == 1

    # Verify result is returned despite backend failure
    assert result == user_event


def test_selective_logger_registration(
    multi_backend_dispatcher: EventDispatcher, audit_loggers: Dict[str, Any]
) -> None:
    """Test registering different loggers to different backends."""
    dispatcher = multi_backend_dispatcher

    # Register loggers to specific backends based on their purpose
    dispatcher.add_subscriber(audit_loggers["database"], backends="database")
    dispatcher.add_subscriber(audit_loggers["message_queue"], backends="message_queue")
    dispatcher.add_subscriber(audit_loggers["cache"], backends="cache")

    # Verify each backend has the right logger
    assert dispatcher.has_listeners(AuditEvent, backends="database")
    assert dispatcher.has_listeners(AuditEvent, backends="message_queue")
    assert dispatcher.has_listeners(AuditEvent, backends="cache")
    assert not dispatcher.has_listeners(AuditEvent, backends="default")


def test_mixed_logger_registration(
    multi_backend_dispatcher: EventDispatcher, audit_loggers: Dict[str, Any]
) -> None:
    """Test mixing global and backend-specific logger registration."""
    dispatcher = multi_backend_dispatcher

    # Add simple logger to all backends
    dispatcher.add_subscriber(audit_loggers["simple"])

    # Add specific loggers to specific backends
    dispatcher.add_subscriber(audit_loggers["database"], backends="database")
    dispatcher.add_subscriber(audit_loggers["message_queue"], backends="message_queue")

    # Verify simple logger is everywhere
    for backend_name in dispatcher.backends:
        assert dispatcher.has_listeners(AuditEvent, backends=backend_name)

    # Verify specific loggers are only in their designated backends
    assert dispatcher.has_listeners(AuditEvent, backends="database")
    assert dispatcher.has_listeners(AuditEvent, backends="message_queue")
    # Cache backend should have listeners from the simple logger (global registration)
    assert dispatcher.has_listeners(AuditEvent, backends="cache")


def test_event_propagation_across_backends(
    multi_backend_dispatcher: EventDispatcher, test_events: Dict[str, Any]
) -> None:
    """Test that event propagation works correctly across multiple backends."""
    dispatcher = multi_backend_dispatcher

    # Create a listener that stops propagation
    def stop_propagation_listener(event: Event) -> None:
        event.stop_propagation()

    # Add the stopping listener to the first backend
    dispatcher.add_listener(AuditEvent, stop_propagation_listener, backends="default")

    # Add regular listeners to other backends
    regular_listener = Mock()
    dispatcher.add_listener(AuditEvent, regular_listener, backends="database")

    # Dispatch an event
    user_event = test_events["user_action"]
    result = dispatcher.dispatch(user_event)

    # Verify the event was stopped
    assert result.is_propagation_stopped()

    # Verify that the stopping listener was called
    default_backend = dispatcher.get_backend("default")
    assert len(default_backend.dispatched_events) == 1  # type: ignore[union-attr]

    # Verify that other backends still received the event
    # Note: Even though propagation is stopped, the event is still dispatched to all backends
    # The stopping only affects whether listeners are called, not whether the event reaches the backend
    database_backend = dispatcher.get_backend("database")
    assert len(database_backend.dispatched_events) == 1  # type: ignore[union-attr]

    # The regular listener should still be called because it's in a different backend
    # and the propagation stopping only affects the current backend's listeners
    regular_listener.assert_called_once_with(user_event)


def test_backend_removal_and_cleanup(
    multi_backend_dispatcher: EventDispatcher, audit_loggers: Dict[str, Any]
) -> None:
    """Test removing backends and cleanup."""
    dispatcher = multi_backend_dispatcher

    # Add loggers to all backends
    for logger in audit_loggers.values():
        dispatcher.add_subscriber(logger)

    # Remove a backend
    dispatcher.remove_backend("cache")

    # Verify backend is removed
    assert "cache" not in dispatcher.backends
    assert dispatcher.get_backend("cache") is None

    # Verify remaining backends still have listeners
    assert dispatcher.has_listeners(AuditEvent, backends="default")
    assert dispatcher.has_listeners(AuditEvent, backends="database")
    assert dispatcher.has_listeners(AuditEvent, backends="message_queue")


def test_backend_replacement(
    multi_backend_dispatcher: EventDispatcher, audit_loggers: Dict[str, Any]
) -> None:
    """Test replacing a backend with a new one."""
    dispatcher = multi_backend_dispatcher

    # Add loggers to all backends
    for logger in audit_loggers.values():
        dispatcher.add_subscriber(logger)

    # Create a new backend
    new_backend = MockBackend("new_database")

    # Replace the database backend
    dispatcher.remove_backend("database")
    dispatcher.add_backend("database", new_backend)

    # Verify the new backend is in place
    assert dispatcher.get_backend("database") == new_backend

    # Verify the new backend has no listeners (they were removed with the old backend)
    assert not dispatcher.has_listeners(AuditEvent, backends="database")

    # Verify other backends still have listeners
    assert dispatcher.has_listeners(AuditEvent, backends="default")
    assert dispatcher.has_listeners(AuditEvent, backends="message_queue")
    assert dispatcher.has_listeners(AuditEvent, backends="cache")


def test_complex_event_flow(
    multi_backend_dispatcher: EventDispatcher,
    audit_loggers: Dict[str, Any],
    test_events: Dict[str, Any],
) -> None:
    """Test a complex event flow with multiple backends and event types."""
    dispatcher = multi_backend_dispatcher

    # Set up a complex scenario:
    # - Simple logger: logs all events to all backends
    # - Database logger: logs to database only
    # - Message queue logger: logs to message queue only
    # - Cache logger: logs to cache only
    # - Audit logger: logs to all backends

    dispatcher.add_subscriber(audit_loggers["simple"])
    dispatcher.add_subscriber(audit_loggers["database"], backends="database")
    dispatcher.add_subscriber(audit_loggers["message_queue"], backends="message_queue")
    dispatcher.add_subscriber(audit_loggers["cache"], backends="cache")
    dispatcher.add_subscriber(audit_loggers["audit"])

    # Dispatch multiple events
    events = [test_events["user_action"], test_events["system"], test_events["generic"]]

    for event in events:
        dispatcher.dispatch(event)

    # Verify all backends received all events
    for backend_name in dispatcher.backends:
        backend = dispatcher.get_backend(backend_name)
        assert len(backend.dispatched_events) == 3  # type: ignore[union-attr]

    # Verify loggers processed events correctly
    # Simple logger subscribes to AuditEvent, so it only processes UserActionAuditEvent and SystemAuditEvent
    # (2 events * 4 backends = 8 events)
    num_backends = len(dispatcher.backends)
    assert len(audit_loggers["simple"].logged_events) == 2 * num_backends

    # Audit logger subscribes to specific event types, so it processes all 3 events
    # (3 events * 4 backends = 12 events)
    assert len(audit_loggers["audit"].logged_events) == 3 * num_backends

    # Database logger subscribes to AuditEvent, so it only processes UserActionAuditEvent and SystemAuditEvent
    # (2 events * 1 backend = 2 events)
    assert len(audit_loggers["database"].logged_events) == 2

    # Message queue logger subscribes to AuditEvent, so it only processes UserActionAuditEvent and SystemAuditEvent
    # (2 events * 1 backend = 2 events)
    assert len(audit_loggers["message_queue"].published_events) == 2

    # Cache logger subscribes to AuditEvent, so it only processes UserActionAuditEvent and SystemAuditEvent
    # (2 events * 1 backend = 2 events)
    assert len(audit_loggers["cache"].cached_events) == 2


def test_backend_specific_operations(
    multi_backend_dispatcher: EventDispatcher, audit_loggers: Dict[str, Any]
) -> None:
    """Test backend-specific operations like clearing listeners."""
    dispatcher = multi_backend_dispatcher

    # Add loggers to all backends
    for logger in audit_loggers.values():
        dispatcher.add_subscriber(logger)

    # Clear listeners from specific backend
    dispatcher.clear_listeners(AuditEvent, backends="database")

    # Verify only database backend was cleared
    assert not dispatcher.has_listeners(AuditEvent, backends="database")
    assert dispatcher.has_listeners(AuditEvent, backends="default")
    assert dispatcher.has_listeners(AuditEvent, backends="message_queue")
    assert dispatcher.has_listeners(AuditEvent, backends="cache")

    # Clear all listeners from multiple backends
    dispatcher.clear_all_listeners(backends=["message_queue", "cache"])

    # Verify specified backends were cleared
    assert not dispatcher.has_listeners(AuditEvent, backends="message_queue")
    assert not dispatcher.has_listeners(AuditEvent, backends="cache")

    # Verify other backends still have listeners
    assert dispatcher.has_listeners(AuditEvent, backends="default")
    assert not dispatcher.has_listeners(AuditEvent, backends="database")


def test_listener_count_across_backends(
    multi_backend_dispatcher: EventDispatcher, audit_loggers: Dict[str, Any]
) -> None:
    """Test getting listener counts across different backends."""
    dispatcher = multi_backend_dispatcher

    # Add loggers to specific backends
    dispatcher.add_subscriber(audit_loggers["database"], backends="database")
    dispatcher.add_subscriber(audit_loggers["message_queue"], backends="message_queue")
    dispatcher.add_subscriber(audit_loggers["cache"], backends="cache")

    # Test listener counts for different backends
    assert dispatcher.get_listener_count(AuditEvent, backends="database") == 1
    assert dispatcher.get_listener_count(AuditEvent, backends="message_queue") == 1
    assert dispatcher.get_listener_count(AuditEvent, backends="cache") == 1
    assert dispatcher.get_listener_count(AuditEvent, backends="default") == 0

    # Test listener counts across multiple backends
    total_count = dispatcher.get_listener_count(
        AuditEvent, backends=["database", "message_queue"]
    )
    assert total_count == 2

    total_count = dispatcher.get_listener_count(
        AuditEvent, backends=["database", "message_queue", "cache"]
    )
    assert total_count == 3


def test_event_class_discovery_across_backends(
    multi_backend_dispatcher: EventDispatcher, audit_loggers: Dict[str, Any]
) -> None:
    """Test discovering event classes across different backends."""
    dispatcher = multi_backend_dispatcher

    # Add different loggers to different backends
    dispatcher.add_subscriber(audit_loggers["database"], backends="database")
    dispatcher.add_subscriber(audit_loggers["audit"], backends="message_queue")

    # Test event class discovery for specific backends
    database_events = dispatcher.get_all_event_classes(backends="database")
    message_queue_events = dispatcher.get_all_event_classes(backends="message_queue")

    # Database backend only has AuditEvent listener
    assert AuditEvent in database_events

    # Message queue backend has specific event type listeners
    assert UserActionAuditEvent in message_queue_events
    assert SystemAuditEvent in message_queue_events
    assert GenericEvent in message_queue_events
    # Note: AuditEvent base class is not directly registered, only the specific subclasses

    # Test event class discovery across multiple backends
    all_events = dispatcher.get_all_event_classes(
        backends=["database", "message_queue"]
    )
    assert len(all_events) >= 4  # At least the 4 event types we know about


# Performance and stress tests
def test_high_volume_event_dispatching(
    multi_backend_dispatcher: EventDispatcher,
) -> None:
    """Test dispatching high volumes of events to multiple backends."""
    dispatcher = multi_backend_dispatcher

    # Add listeners to all backends
    listener = Mock()
    for backend_name in dispatcher.backends:
        dispatcher.add_listener(AuditEvent, listener, backends=backend_name)

    # Dispatch many events
    num_events = 100
    events = [AuditEvent(f"action_{i}", f"resource_{i}") for i in range(num_events)]

    for event in events:
        dispatcher.dispatch(event)

    # Verify all backends received all events
    for backend_name in dispatcher.backends:
        backend = dispatcher.get_backend(backend_name)
        assert len(backend.dispatched_events) == num_events  # type: ignore[union-attr]

    # Verify listener was called for each event
    assert listener.call_count == num_events * len(dispatcher.backends)


def test_concurrent_backend_operations(
    multi_backend_dispatcher: EventDispatcher, audit_loggers: Dict[str, Any]
) -> None:
    """Test concurrent operations on different backends."""
    dispatcher = multi_backend_dispatcher

    # Add different loggers to different backends
    dispatcher.add_subscriber(audit_loggers["database"], backends="database")
    dispatcher.add_subscriber(audit_loggers["message_queue"], backends="message_queue")
    dispatcher.add_subscriber(audit_loggers["cache"], backends="cache")

    # Simulate concurrent operations by rapidly adding/removing listeners
    for i in range(10):
        # Add temporary listener
        temp_listener = Mock()
        dispatcher.add_listener(AuditEvent, temp_listener, backends="database")

        # Dispatch event
        event = AuditEvent(f"concurrent_{i}", f"resource_{i}")
        dispatcher.dispatch(event, backends="database")

        # Remove temporary listener
        dispatcher.remove_listener(AuditEvent, temp_listener, backends="database")

    # Verify database backend received all events
    database_backend = dispatcher.get_backend("database")
    assert len(database_backend.dispatched_events) == 10  # type: ignore[union-attr]

    # Verify other backends were not affected
    message_queue_backend = dispatcher.get_backend("message_queue")
    cache_backend = dispatcher.get_backend("cache")
    assert len(message_queue_backend.dispatched_events) == 0  # type: ignore[union-attr]
    assert len(cache_backend.dispatched_events) == 0  # type: ignore[union-attr]
