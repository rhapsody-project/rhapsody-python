"""Tests for audit context model."""

import pytest
from rhapsody_audit.schemas import AuditContext, AbstractAuditContext


def test_create_abstract_audit_context() -> None:
    """Test creating abstract audit context."""
    context = AbstractAuditContext(
        object_type="User",
        group="authentication",
        data={"action": "login"}
    )
    assert context.type == "User"
    assert context.group == "authentication"
    assert context.data == {"action": "login"}


def test_create_abstract_audit_context_minimal() -> None:
    """Test creating abstract audit context with minimal data."""
    context = AbstractAuditContext(object_type="User")
    assert context.type == "User"
    assert context.group is None
    assert context.data is None


def test_abstract_audit_context_str_representation() -> None:
    """Test string representation of abstract audit context."""
    context = AbstractAuditContext(object_type="User", group="auth")
    assert str(context) == "User:auth"


def test_abstract_audit_context_str_representation_no_group() -> None:
    """Test string representation of abstract audit context without group."""
    context = AbstractAuditContext(object_type="User")
    assert str(context) == "User"


def test_create_audit_context() -> None:
    """Test creating audit context."""
    context = AuditContext(object_type="User", group="authentication")
    assert context.type == "User"
    assert context.group == "authentication"


def test_create_audit_context_from_object() -> None:
    """Test creating audit context from object."""
    class TestObject:
        pass
    
    obj = TestObject()
    context = AuditContext.from_object(obj, group="test")
    assert context.type == "TestObject"
    assert context.group == "test"


def test_create_audit_context_from_object_no_group() -> None:
    """Test creating audit context from object without group."""
    class TestObject:
        pass
    
    obj = TestObject()
    context = AuditContext.from_object(obj)
    assert context.type == "TestObject"
    assert context.group is None


def test_audit_context_with_data() -> None:
    """Test creating audit context with additional data."""
    context = AuditContext(
        object_type="User",
        group="auth",
        data={"permissions": ["read", "write"], "role": "admin"}
    )
    
    assert context.type == "User"
    assert context.group == "auth"
    assert context.data["permissions"] == ["read", "write"]
    assert context.data["role"] == "admin"


def test_audit_context_repr() -> None:
    """Test detailed string representation of audit context."""
    context = AuditContext(
        object_type="TestObject",
        group="test_group",
        data={"key": "value"}
    )
    
    repr_str = repr(context)
    assert "AuditContext(" in repr_str
    assert "type='TestObject'" in repr_str
    assert "group='test_group'" in repr_str
    assert "data={'key': 'value'}" in repr_str


def test_audit_context_from_object_with_custom_class() -> None:
    """Test creating context from custom class with specific name."""
    class CustomUser:
        def __init__(self, name: str):
            self.name = name
    
    user = CustomUser("John")
    context = AuditContext.from_object(user, group="users")
    
    assert context.type == "CustomUser"
    assert context.group == "users"


def test_audit_context_from_object_with_builtin_types() -> None:
    """Test creating context from builtin Python types."""
    # Test with string
    context = AuditContext.from_object("test_string", group="strings")
    assert context.type == "str"
    assert context.group == "strings"
    
    # Test with integer
    context = AuditContext.from_object(42, group="numbers")
    assert context.type == "int"
    assert context.group == "numbers"
    
    # Test with list
    context = AuditContext.from_object([1, 2, 3], group="collections")
    assert context.type == "list"
    assert context.group == "collections"


def test_audit_context_equality() -> None:
    """Test audit context equality comparison."""
    context1 = AuditContext(object_type="User", group="auth")
    context2 = AuditContext(object_type="User", group="auth")
    context3 = AuditContext(object_type="User", group="different")
    
    assert context1 == context2
    assert context1 != context3


def test_audit_context_data_validation() -> None:
    """Test audit context data field validation."""
    # Test with valid data
    valid_data = {"key": "value", "number": 42, "list": [1, 2, 3]}
    context = AuditContext(object_type="Test", data=valid_data)
    assert context.data == valid_data
    
    # Test with None data
    context = AuditContext(object_type="Test", data=None)
    assert context.data is None
    
    # Test with empty dict
    context = AuditContext(object_type="Test", data={})
    assert context.data == {}


def test_audit_context_model_dump() -> None:
    """Test that audit context can be serialized to dict."""
    context = AuditContext(
        object_type="TestObject",
        group="test_group",
        data={"nested": {"key": "value"}}
    )
    
    # Test model_dump (Pydantic v2)
    context_dict = context.model_dump()
    
    assert context_dict["type"] == "TestObject"
    assert context_dict["group"] == "test_group"
    assert context_dict["data"]["nested"]["key"] == "value"


def test_audit_context_model_validate() -> None:
    """Test that audit context can be created from dict."""
    context_data = {
        "object_type": "FromDict",  # Use object_type instead of type
        "group": "dict_group",
        "data": {"source": "dict"}
    }
    
    # Test model_validate (Pydantic v2)
    context = AuditContext.model_validate(context_data)
    
    assert context.type == "FromDict"
    assert context.group == "dict_group"
    assert context.data["source"] == "dict"


def test_audit_context_with_empty_string_group() -> None:
    """Test audit context with empty string group."""
    context = AuditContext(object_type="Test", group="")
    assert context.type == "Test"
    assert context.group == ""


def test_audit_context_with_whitespace_group() -> None:
    """Test audit context with whitespace-only group."""
    context = AuditContext(object_type="Test", group="   \t\n  ")
    assert context.type == "Test"
    assert context.group == "   \t\n  " 