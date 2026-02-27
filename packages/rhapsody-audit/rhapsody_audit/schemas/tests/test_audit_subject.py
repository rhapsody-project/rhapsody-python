"""Tests for audit subject model."""

import pytest
from rhapsody_audit.schemas import AuditSubject


def test_create_audit_subject() -> None:
    """Test creating audit subject."""
    subject = AuditSubject(id="123", type="User", data={"name": "John"})
    assert subject.id == "123"
    assert subject.type == "User"
    assert subject.data == {"name": "John"}


def test_create_audit_subject_minimal() -> None:
    """Test creating audit subject with minimal data."""
    subject = AuditSubject()
    assert subject.id is None
    assert subject.type is None
    assert subject.data is None


def test_audit_subject_str_representation() -> None:
    """Test string representation of audit subject."""
    subject = AuditSubject(id="123", type="User")
    assert str(subject) == "User:123"


def test_audit_subject_str_representation_no_id() -> None:
    """Test string representation of audit subject without ID."""
    subject = AuditSubject(type="User")
    assert str(subject) == "User"


def test_audit_subject_str_representation_no_type() -> None:
    """Test string representation of audit subject without type."""
    subject = AuditSubject()
    assert str(subject) == "Unknown"


def test_audit_subject_with_complex_data() -> None:
    """Test audit subject with complex nested data."""
    complex_data = {
        "user_info": {
            "name": "John Doe",
            "email": "john@example.com",
            "roles": ["admin", "user"],
            "permissions": {
                "read": True,
                "write": True,
                "delete": False
            }
        },
        "session_data": {
            "ip_address": "192.168.1.1",
            "user_agent": "Mozilla/5.0...",
            "login_time": "2023-01-01T12:00:00Z"
        }
    }
    
    subject = AuditSubject(
        id="user_123",
        type="User",
        data=complex_data
    )
    
    assert subject.id == "user_123"
    assert subject.type == "User"
    assert subject.data["user_info"]["name"] == "John Doe"
    assert subject.data["user_info"]["roles"] == ["admin", "user"]
    assert subject.data["session_data"]["ip_address"] == "192.168.1.1"


def test_audit_subject_with_uuid_id() -> None:
    """Test audit subject with UUID ID."""
    uuid_id = "550e8400-e29b-41d4-a716-446655440000"
    subject = AuditSubject(id=uuid_id, type="User")
    assert subject.id == uuid_id
    assert subject.type == "User"


def test_audit_subject_repr() -> None:
    """Test detailed string representation."""
    subject = AuditSubject(
        id="test_id",
        type="TestType",
        data={"key": "value"}
    )
    
    repr_str = repr(subject)
    assert "AuditSubject(" in repr_str
    assert "id='test_id'" in repr_str
    assert "type='TestType'" in repr_str
    assert "data={'key': 'value'}" in repr_str


def test_audit_subject_equality() -> None:
    """Test audit subject equality comparison."""
    subject1 = AuditSubject(id="123", type="User", data={"name": "John"})
    subject2 = AuditSubject(id="123", type="User", data={"name": "John"})
    subject3 = AuditSubject(id="123", type="User", data={"name": "Jane"})
    
    assert subject1 == subject2
    assert subject1 != subject3


def test_audit_subject_validation() -> None:
    """Test audit subject validation rules."""
    # Test with valid data
    subject = AuditSubject(id="123", type="User", data={"key": "value"})
    assert subject.id == "123"
    assert subject.type == "User"
    assert subject.data["key"] == "value"
    
    # Test with None values
    subject = AuditSubject(id=None, type=None, data=None)
    assert subject.id is None
    assert subject.type is None
    assert subject.data is None


def test_audit_subject_model_dump() -> None:
    """Test that audit subject can be serialized to dict."""
    subject = AuditSubject(
        id="test_id",
        type="TestType",
        data={"nested": {"key": "value"}}
    )
    
    # Test model_dump (Pydantic v2)
    subject_dict = subject.model_dump()
    
    assert subject_dict["id"] == "test_id"
    assert subject_dict["type"] == "TestType"
    assert subject_dict["data"]["nested"]["key"] == "value"


def test_audit_subject_model_validate() -> None:
    """Test that audit subject can be created from dict."""
    subject_data = {
        "id": "from_dict",
        "type": "DictType",
        "data": {"source": "dict"}
    }
    
    # Test model_validate (Pydantic v2)
    subject = AuditSubject.model_validate(subject_data)
    
    assert subject.id == "from_dict"
    assert subject.type == "DictType"
    assert subject.data["source"] == "dict"


def test_audit_subject_with_empty_data() -> None:
    """Test audit subject with empty data dict."""
    subject = AuditSubject(id="123", type="User", data={})
    assert subject.data == {}


def test_audit_subject_str_edge_cases() -> None:
    """Test string representation edge cases."""
    # Test with empty string ID
    subject = AuditSubject(id="", type="User")
    assert str(subject) == "User"  # When ID is empty, only show type
    
    # Test with empty string type
    subject = AuditSubject(id="123", type="")
    assert str(subject) == ":123"  # When type is empty, show ":ID"
    
    # Test with both empty
    subject = AuditSubject(id="", type="")
    assert str(subject) == "Unknown"  # When both are empty, show "Unknown"


def test_audit_subject_with_numeric_string_id() -> None:
    """Test audit subject with numeric string ID."""
    subject = AuditSubject(id="42", type="Number")
    assert subject.id == "42"
    assert subject.type == "Number"


def test_audit_subject_with_special_characters() -> None:
    """Test audit subject with special characters in data."""
    special_data = {
        "special_chars": "!@#$%^&*()_+-=[]{}|;':\",./<>?",
        "unicode": "café, naïve, résumé, 你好, こんにちは"
    }
    
    subject = AuditSubject(
        id="special_123",
        type="Special",
        data=special_data
    )
    
    assert subject.data["special_chars"] == "!@#$%^&*()_+-=[]{}|;':\",./<>?"
    assert subject.data["unicode"] == "café, naïve, résumé, 你好, こんにちは"


def test_audit_subject_with_nested_lists() -> None:
    """Test audit subject with nested lists in data."""
    nested_data = {
        "categories": ["primary", "secondary"],
        "tags": [["tag1", "tag2"], ["tag3", "tag4"]],
        "numbers": [[1, 2, 3], [4, 5, 6]]
    }
    
    subject = AuditSubject(
        id="nested_123",
        type="Nested",
        data=nested_data
    )
    
    assert subject.data["categories"] == ["primary", "secondary"]
    assert subject.data["tags"] == [["tag1", "tag2"], ["tag3", "tag4"]]
    assert subject.data["numbers"] == [[1, 2, 3], [4, 5, 6]] 