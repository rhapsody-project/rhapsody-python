"""
Tests for the BackendInterface.
"""

from abc import ABC
from typing import Any, Callable, List, Type

import pytest

from ...event import Event
from ..backend_interface import BackendInterface


class MockEvent(Event):
    """Test event class."""


class ConcreteBackend(BackendInterface):
    """Concrete implementation of BackendInterface for testing."""

    def __init__(self) -> None:
        self._listeners: dict = {}

    def add_listener(
        self,
        event_class: Type[Event],
        listener: Callable[[Event], Any],
        priority: int = 0,
    ) -> None:
        if event_class not in self._listeners:
            self._listeners[event_class] = []
        self._listeners[event_class].append((priority, listener))

    def remove_listener(
        self, event_class: Type[Event], listener: Callable[[Event], Any]
    ) -> None:
        if event_class in self._listeners:
            self._listeners[event_class] = [
                (priority, lst)
                for priority, lst in self._listeners[event_class]
                if lst != listener
            ]

    def get_listeners(self, event_class: Type[Event]) -> List[Callable[[Event], Any]]:
        if event_class not in self._listeners:
            return []
        return [listener for _, listener in self._listeners[event_class]]

    def has_listeners(self, event_class: Type[Event]) -> bool:
        return event_class in self._listeners and len(self._listeners[event_class]) > 0

    def dispatch(self, event: Event) -> Event:
        if not isinstance(event, Event):
            raise ValueError("Event must be an instance of Event")
        return event

    def clear_listeners(self, event_class: Type[Event]) -> None:
        if event_class in self._listeners:
            del self._listeners[event_class]

    def clear_all_listeners(self) -> None:
        self._listeners.clear()


class TestBackendInterface:
    """Test cases for BackendInterface."""

    def test_interface_inheritance(self) -> None:
        """Test that BackendInterface is an abstract base class."""
        assert issubclass(BackendInterface, ABC)

    def test_concrete_implementation(self) -> None:
        """Test that a concrete backend can be instantiated."""
        backend = ConcreteBackend()
        assert isinstance(backend, BackendInterface)

    def test_concrete_implementation_methods(self) -> None:
        """Test that concrete backend has all required methods."""
        backend = ConcreteBackend()

        required_methods = [
            "add_listener",
            "remove_listener",
            "get_listeners",
            "has_listeners",
            "dispatch",
            "clear_listeners",
            "clear_all_listeners",
        ]

        for method in required_methods:
            assert hasattr(backend, method)
            assert callable(getattr(backend, method))

    def test_interface_cannot_be_instantiated(self) -> None:
        """Test that BackendInterface cannot be instantiated directly."""
        with pytest.raises(TypeError):
            BackendInterface()  # type: ignore[abstract]

    def test_concrete_backend_functionality(self) -> None:
        """Test that concrete backend works correctly."""
        backend = ConcreteBackend()
        event_class = MockEvent

        # Test adding listener
        def test_listener(event: Event) -> None:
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

    def test_concrete_backend_dispatch(self) -> None:
        """Test that concrete backend can dispatch events."""
        backend = ConcreteBackend()
        event = MockEvent()

        result = backend.dispatch(event)
        assert result == event

    def test_concrete_backend_dispatch_invalid_event(self) -> None:
        """Test that concrete backend validates events."""
        backend = ConcreteBackend()

        with pytest.raises(ValueError, match="Event must be an instance of Event"):
            backend.dispatch("invalid")  # type: ignore[arg-type]

    def test_concrete_backend_priority(self) -> None:
        """Test that concrete backend handles priorities correctly."""
        backend = ConcreteBackend()
        event_class = MockEvent

        def low_priority_listener(event: Event) -> None:
            pass

        def high_priority_listener(event: Event) -> None:
            pass

        # Add listeners with different priorities
        backend.add_listener(event_class, low_priority_listener, priority=0)
        backend.add_listener(event_class, high_priority_listener, priority=10)

        listeners = backend.get_listeners(event_class)
        assert len(listeners) == 2
        assert low_priority_listener in listeners
        assert high_priority_listener in listeners
