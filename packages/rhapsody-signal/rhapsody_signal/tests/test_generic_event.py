"""
Tests for the GenericEvent class.
"""

from typing import Dict

import pytest

from ..generic_event import GenericEvent


@pytest.fixture
def sample_arguments() -> Dict[str, str]:
    """Sample arguments for testing generic events."""
    return {"user_id": "123", "username": "john"}


@pytest.fixture
def generic_event_with_data(sample_arguments: Dict[str, str]) -> GenericEvent:
    """GenericEvent instance with subject and arguments."""
    return GenericEvent("user", sample_arguments)


@pytest.fixture
def empty_generic_event() -> GenericEvent:
    """Empty GenericEvent instance."""
    return GenericEvent()


def test_init_with_subject_and_arguments(
    generic_event_with_data: GenericEvent, sample_arguments: Dict[str, str]
) -> None:
    """Test GenericEvent initialization with subject and arguments."""
    assert generic_event_with_data.subject == "user"
    assert generic_event_with_data.get_argument("user_id") == "123"
    assert generic_event_with_data.get_argument("username") == "john"


def test_init_defaults(empty_generic_event: GenericEvent) -> None:
    """Test GenericEvent initialization with defaults."""
    assert empty_generic_event.subject is None
    assert empty_generic_event.get_arguments() == {}


def test_set_and_get_subject(empty_generic_event: GenericEvent) -> None:
    """Test setting and getting subject."""
    empty_generic_event.set_subject("new_subject")

    assert empty_generic_event.subject == "new_subject"


def test_set_and_get_argument(empty_generic_event: GenericEvent) -> None:
    """Test setting and getting arguments."""
    empty_generic_event.set_argument("key", "value")

    assert empty_generic_event.get_argument("key") == "value"
    assert empty_generic_event.get_argument("nonexistent", "default") == "default"


def test_has_argument(empty_generic_event: GenericEvent) -> None:
    """Test checking if argument exists."""
    assert not empty_generic_event.has_argument("key")

    empty_generic_event.set_argument("key", "value")
    assert empty_generic_event.has_argument("key")


def test_remove_argument(empty_generic_event: GenericEvent) -> None:
    """Test removing an argument."""
    empty_generic_event.set_argument("key", "value")

    assert empty_generic_event.has_argument("key")

    empty_generic_event.remove_argument("key")
    assert not empty_generic_event.has_argument("key")


def test_get_arguments(
    generic_event_with_data: GenericEvent, sample_arguments: Dict[str, str]
) -> None:
    """Test getting all arguments."""
    result = generic_event_with_data.get_arguments()
    assert result == sample_arguments
    assert result is not sample_arguments  # Should be a copy


def test_set_arguments(empty_generic_event: GenericEvent) -> None:
    """Test setting all arguments."""
    arguments = {"key1": "value1", "key2": "value2"}

    empty_generic_event.set_arguments(arguments)
    assert empty_generic_event.get_arguments() == arguments
    assert empty_generic_event.get_arguments() is not arguments  # Should be a copy


def test_string_representation(generic_event_with_data: GenericEvent) -> None:
    """Test string representation of generic events."""
    str_repr = str(generic_event_with_data)
    assert "GenericEvent" in str_repr
    assert "user" in str_repr
    assert "user_id" in str_repr


def test_repr_representation(generic_event_with_data: GenericEvent) -> None:
    """Test detailed string representation of generic events."""
    repr_str = repr(generic_event_with_data)
    assert "GenericEvent" in repr_str
    assert "user" in repr_str
    assert "user_id" in repr_str
    assert "propagation_stopped=False" in repr_str

    # Test with propagation stopped
    generic_event_with_data.stop_propagation()
    repr_str = repr(generic_event_with_data)
    assert "propagation_stopped=True" in repr_str


def test_inheritance_from_event(generic_event_with_data: GenericEvent) -> None:
    """Test that GenericEvent inherits Event functionality."""
    # Test Event methods
    assert not generic_event_with_data.is_propagation_stopped()
    generic_event_with_data.stop_propagation()
    assert generic_event_with_data.is_propagation_stopped()

    # Test Event data methods
    assert generic_event_with_data.get_data("user_id") == "123"
    generic_event_with_data.set_data("new_key", "new_value")
    assert generic_event_with_data.get_data("new_key") == "new_value"
