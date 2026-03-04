"""
Tests for the EventSubscriberInterface.
"""

from abc import ABC

import pytest

from ..event import Event
from ..event_subscriber_interface import EventSubscriberInterface


class MockEvent(Event):
    """Test event class."""


class ValidEventSubscriber(EventSubscriberInterface):
    """Valid implementation of EventSubscriberInterface."""

    def get_subscribed_events(self) -> dict:
        return {MockEvent: [self.handle_event]}

    def handle_event(self, event: Event) -> None:
        """Handle the test event."""


class InvalidEventSubscriber:
    """Invalid implementation that doesn't inherit from EventSubscriberInterface."""

    def get_subscribed_events(self) -> dict:
        return {MockEvent: [self.handle_event]}

    def handle_event(self, event: Event) -> None:
        pass


@pytest.fixture
def valid_subscriber() -> ValidEventSubscriber:
    """Valid event subscriber instance."""
    return ValidEventSubscriber()


@pytest.fixture
def invalid_subscriber() -> InvalidEventSubscriber:
    """Invalid event subscriber instance."""
    return InvalidEventSubscriber()


@pytest.fixture
def test_event() -> MockEvent:
    """Test event instance."""
    return MockEvent()


def test_interface_inheritance() -> None:
    """Test that EventSubscriberInterface is an abstract base class."""
    assert issubclass(EventSubscriberInterface, ABC)


def test_valid_subscriber_implementation(
    valid_subscriber: ValidEventSubscriber,
) -> None:
    """Test that a valid subscriber can be instantiated."""
    assert isinstance(valid_subscriber, EventSubscriberInterface)


def test_valid_subscriber_methods(valid_subscriber: ValidEventSubscriber) -> None:
    """Test that valid subscriber has required methods."""
    # Should have the abstract method
    assert hasattr(valid_subscriber, "get_subscribed_events")
    assert callable(valid_subscriber.get_subscribed_events)

    # Should have the concrete method
    assert hasattr(valid_subscriber, "handle_event")
    assert callable(valid_subscriber.handle_event)


def test_valid_subscriber_events(valid_subscriber: ValidEventSubscriber) -> None:
    """Test that valid subscriber returns proper event mapping."""
    subscribed_events = valid_subscriber.get_subscribed_events()

    assert isinstance(subscribed_events, dict)
    assert MockEvent in subscribed_events
    assert isinstance(subscribed_events[MockEvent], list)
    assert len(subscribed_events[MockEvent]) == 1
    assert callable(subscribed_events[MockEvent][0])


def test_invalid_subscriber_not_interface(
    invalid_subscriber: InvalidEventSubscriber,
) -> None:
    """Test that invalid subscriber is not an instance of the interface."""
    assert not isinstance(invalid_subscriber, EventSubscriberInterface)


def test_subscriber_with_multiple_events() -> None:
    """Test subscriber that handles multiple event types."""

    class MultiEventSubscriber(EventSubscriberInterface):
        def get_subscribed_events(self) -> dict:
            return {
                MockEvent: [self.handle_test_event],
                Event: [self.handle_generic_event],
            }

        def handle_test_event(self, event: Event) -> None:
            pass

        def handle_generic_event(self, event: Event) -> None:
            pass

    subscriber = MultiEventSubscriber()
    subscribed_events = subscriber.get_subscribed_events()

    assert len(subscribed_events) == 2
    assert MockEvent in subscribed_events
    assert Event in subscribed_events
    assert len(subscribed_events[MockEvent]) == 1
    assert len(subscribed_events[Event]) == 1


def test_subscriber_with_multiple_listeners_per_event() -> None:
    """Test subscriber with multiple listeners for the same event."""

    class MultiListenerSubscriber(EventSubscriberInterface):
        def get_subscribed_events(self) -> dict:
            return {MockEvent: [self.handle_event_first, self.handle_event_second]}

        def handle_event_first(self, event: Event) -> None:
            pass

        def handle_event_second(self, event: Event) -> None:
            pass

    subscriber = MultiListenerSubscriber()
    subscribed_events = subscriber.get_subscribed_events()

    assert len(subscribed_events[MockEvent]) == 2
    assert callable(subscribed_events[MockEvent][0])
    assert callable(subscribed_events[MockEvent][1])


def test_subscriber_with_empty_events() -> None:
    """Test subscriber that subscribes to no events."""

    class EmptyEventSubscriber(EventSubscriberInterface):
        def get_subscribed_events(self) -> dict:
            return {}

    subscriber = EmptyEventSubscriber()
    subscribed_events = subscriber.get_subscribed_events()

    assert isinstance(subscribed_events, dict)
    assert len(subscribed_events) == 0


def test_subscriber_interface_abstract_method() -> None:
    """Test that EventSubscriberInterface cannot be instantiated directly."""
    with pytest.raises(TypeError):
        EventSubscriberInterface()  # type: ignore[abstract]


def test_subscriber_method_signature(valid_subscriber: ValidEventSubscriber) -> None:
    """Test that get_subscribed_events returns proper types."""
    subscribed_events = valid_subscriber.get_subscribed_events()

    # Should be a dictionary
    assert isinstance(subscribed_events, dict)

    # Keys should be event classes
    for event_class in subscribed_events.keys():
        assert issubclass(event_class, Event)

    # Values should be lists of callables
    for listeners in subscribed_events.values():
        assert isinstance(listeners, list)
        for listener in listeners:
            assert callable(listener)
