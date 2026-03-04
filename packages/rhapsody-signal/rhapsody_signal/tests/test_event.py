"""
Tests for the Event class.
"""

from typing import Any, Dict

import pytest

from ..event import Event


@pytest.fixture
def sample_data() -> Dict[str, Any]:
    """Sample data for testing events."""
    return {"key1": "value1", "key2": "value2"}


@pytest.fixture
def event_with_data(sample_data: Dict[str, Any]) -> Event:
    """Event instance with sample data."""
    return Event(sample_data)


@pytest.fixture
def empty_event() -> Event:
    """Empty event instance."""
    return Event()


def test_init_with_data(event_with_data: Event, sample_data: Dict[str, Any]) -> None:
    """Test Event initialization with data."""
    assert event_with_data.data == sample_data
    assert event_with_data.get_data("key1") == "value1"
    assert event_with_data.get_data("key2") == "value2"
    assert not event_with_data.is_propagation_stopped()


def test_init_without_data(empty_event: Event) -> None:
    """Test Event initialization without data."""
    assert empty_event.data == {}
    assert not empty_event.is_propagation_stopped()


def test_set_and_get_data(empty_event: Event) -> None:
    """Test setting and getting data values."""
    empty_event.set_data("new_key", "new_value")
    assert empty_event.get_data("new_key") == "new_value"


def test_get_data_with_default(empty_event: Event) -> None:
    """Test getting data with default value."""
    assert empty_event.get_data("nonexistent", "default") == "default"


def test_stop_propagation(empty_event: Event) -> None:
    """Test stopping event propagation."""
    assert not empty_event.is_propagation_stopped()

    empty_event.stop_propagation()
    assert empty_event.is_propagation_stopped()


def test_data_immutability(event_with_data: Event) -> None:
    """Test that event.data returns a copy."""
    original_data = event_with_data.data
    returned_data = event_with_data.data

    assert returned_data == original_data
    assert returned_data is not original_data  # Should be a copy

    # Modifying returned data should not affect original
    returned_data["new_key"] = "new_value"
    assert event_with_data.get_data("new_key") is None
    assert "new_key" not in event_with_data.data


def test_string_representation(event_with_data: Event) -> None:
    """Test string representation of events."""
    str_repr = str(event_with_data)
    assert "Event" in str_repr
    assert "key1" in str_repr
    assert "value1" in str_repr


def test_repr_representation(event_with_data: Event) -> None:
    """Test detailed string representation of events."""
    repr_str = repr(event_with_data)
    assert "Event" in repr_str
    assert "key1" in repr_str
    assert "value1" in repr_str
    assert "propagation_stopped=False" in repr_str

    # Test with propagation stopped
    event_with_data.stop_propagation()
    repr_str = repr(event_with_data)
    assert "propagation_stopped=True" in repr_str
