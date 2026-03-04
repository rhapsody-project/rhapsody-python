"""Tests for audit model."""

from datetime import datetime

import pytest

from rhapsody_audit.schemas import Audit, AuditContext, AuditMessage, AuditSubject


def test_create_audit() -> None:
    """Test creating audit record."""
    audit = Audit(name="User login")
    assert audit.name == "User login"
    assert audit.username is None
    assert audit.ip is None
    assert audit.date is not None
    assert audit.context is None
    assert audit.message is None
    assert audit.subject is None


def test_create_audit_with_all_fields() -> None:
    """Test creating audit record with all fields."""
    context = AuditContext(object_type="User", group="auth")
    message = AuditMessage(text="User logged in successfully")
    subject = AuditSubject(id="123", type="User")

    audit = Audit(
        name="User login",
        username="john_doe",
        ip="192.168.1.1",
        context=context,
        message=message,
        subject=subject,
    )

    assert audit.name == "User login"
    assert audit.username == "john_doe"
    assert audit.ip == "192.168.1.1"
    assert audit.context == context
    assert audit.message == message
    assert audit.subject == subject


def test_audit_event_property() -> None:
    """Test audit event property (backward compatibility)."""
    audit = Audit(name="User login")
    assert audit.event == "User login"


def test_audit_str_representation() -> None:
    """Test string representation of audit."""
    audit = Audit(name="User login", username="john_doe")
    assert "User login by john_doe" in str(audit)


def test_audit_set_context() -> None:
    """Test setting audit context."""
    audit = Audit(name="Test")
    context = AuditContext(object_type="User")

    result = audit.set_context(context)

    assert audit.context == context
    assert result == audit  # Method chaining


def test_audit_set_message() -> None:
    """Test setting audit message."""
    audit = Audit(name="Test")
    message = AuditMessage(text="Test message")

    result = audit.set_message(message)

    assert audit.message == message
    assert result == audit  # Method chaining


def test_audit_set_subject() -> None:
    """Test setting audit subject."""
    audit = Audit(name="Test")
    subject = AuditSubject(id="123", type="User")

    result = audit.set_subject(subject)

    assert audit.subject == subject
    assert result == audit  # Method chaining


def test_audit_with_custom_date() -> None:
    """Test creating audit with custom date."""
    custom_date = datetime(2023, 1, 1, 12, 0, 0)
    audit = Audit(name="Test", date=custom_date)

    assert audit.date == custom_date


def test_audit_with_id() -> None:
    """Test creating audit with ID."""
    audit = Audit(name="Test", id=123)

    assert audit.id == 123


def test_audit_repr() -> None:
    """Test detailed string representation."""
    audit = Audit(name="Test", username="user", id=123)
    repr_str = repr(audit)

    assert "Audit(" in repr_str
    assert "name='Test'" in repr_str
    assert "username='user'" in repr_str
    assert "id=123" in repr_str


def test_create_complete_audit_workflow() -> None:
    """Test creating a complete audit record with all components."""

    # Create context from an actual object
    class User:
        pass

    user_obj = User()
    context = AuditContext.from_object(user_obj, group="authentication")

    # Create message
    message = AuditMessage(text="User logged in successfully")

    # Create subject
    subject = AuditSubject(
        id="user_123", type="User", data={"email": "john@example.com"}
    )

    # Create audit
    audit = Audit(name="User login", username="john_doe", ip="192.168.1.1")

    # Set components
    audit.set_context(context)
    audit.set_message(message)
    audit.set_subject(subject)

    # Verify audit
    assert audit.name == "User login"
    assert audit.username == "john_doe"
    assert audit.ip == "192.168.1.1"
    assert audit.context is not None
    assert audit.context.type == "User"  # context.type should be "User"
    assert audit.context.group == "authentication"
    assert audit.message is not None
    assert audit.message.text == "User logged in successfully"
    assert audit.subject is not None
    assert audit.subject.id == "user_123"
    assert audit.subject.type == "User"
    assert audit.subject.data is not None
    assert audit.subject.data["email"] == "john@example.com"


def test_audit_model_serialization() -> None:
    """Test that audit models can be serialized to dict."""
    audit = Audit(
        name="Test audit",
        username="test_user",
        context=AuditContext(object_type="Test", group="test_group"),
        message=AuditMessage(text="Test message"),
        subject=AuditSubject(id="123", type="Test"),
    )

    # Test model_dump (Pydantic v2)
    audit_dict = audit.model_dump()

    assert audit_dict["name"] == "Test audit"
    assert audit_dict["username"] == "test_user"
    assert audit_dict["context"]["type"] == "Test"
    assert audit_dict["message"]["text"] == "Test message"
    assert audit_dict["subject"]["id"] == "123"


def test_audit_validation_errors() -> None:
    """Test that audit validation works correctly."""
    # Test that name is required
    with pytest.raises(ValueError):
        Audit(name=None)  # type: ignore[arg-type]  # Missing required name field


def test_audit_context_workflow() -> None:
    """Test audit context creation and manipulation workflow."""
    # Create audit
    audit = Audit(name="Context test")

    # Create and set context
    context = AuditContext(object_type="TestObject", group="test_group")
    audit.set_context(context)

    # Verify context
    assert audit.context is not None
    assert audit.context.type == "TestObject"
    assert audit.context.group == "test_group"


def test_audit_message_workflow() -> None:
    """Test audit message creation and manipulation workflow."""
    # Create audit
    audit = Audit(name="Message test")

    # Create and set message
    message = AuditMessage(text="Test message content")
    audit.set_message(message)

    # Verify message
    assert audit.message is not None
    assert audit.message.text == "Test message content"


def test_audit_subject_workflow() -> None:
    """Test audit subject creation and manipulation workflow."""
    # Create audit
    audit = Audit(name="Subject test")

    # Create and set subject
    subject = AuditSubject(id="test_id", type="TestType", data={"key": "value"})
    audit.set_subject(subject)

    # Verify subject
    assert audit.subject is not None
    assert audit.subject.id == "test_id"
    assert audit.subject.type == "TestType"
    assert audit.subject.data is not None
    assert audit.subject.data["key"] == "value"
