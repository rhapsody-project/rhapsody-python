"""Tests for audit message model."""

import pytest
from rhapsody_audit.schemas import AuditMessage


def test_create_audit_message_with_text() -> None:
    """Test creating audit message with text."""
    message = AuditMessage(text="User logged in")
    assert message.text == "User logged in"


def test_create_audit_message_without_text() -> None:
    """Test creating audit message without text."""
    message = AuditMessage()
    assert message.text is None


def test_audit_message_str_representation() -> None:
    """Test string representation of audit message."""
    message = AuditMessage(text="Test message")
    assert str(message) == "Test message"


def test_audit_message_str_representation_none() -> None:
    """Test string representation of audit message with None text."""
    message = AuditMessage()
    assert str(message) == ""


def test_audit_message_repr() -> None:
    """Test detailed string representation."""
    message = AuditMessage(text="Test message")
    assert "AuditMessage(text='Test message')" in repr(message)


def test_audit_message_with_long_text() -> None:
    """Test audit message with long text content."""
    long_text = "This is a very long audit message that contains multiple sentences and should be handled properly by the system."
    message = AuditMessage(text=long_text)
    
    assert message.text == long_text
    assert len(message.text) > 100


def test_audit_message_with_special_characters() -> None:
    """Test audit message with special characters."""
    special_text = "User logged in with special chars: !@#$%^&*()_+-=[]{}|;':\",./<>?"
    message = AuditMessage(text=special_text)
    
    assert message.text == special_text


def test_audit_message_with_unicode() -> None:
    """Test audit message with unicode characters."""
    unicode_text = "User logged in with unicode: café, naïve, résumé, 你好, こんにちは"
    message = AuditMessage(text=unicode_text)
    
    assert message.text == unicode_text


def test_audit_message_equality() -> None:
    """Test audit message equality comparison."""
    message1 = AuditMessage(text="Test message")
    message2 = AuditMessage(text="Test message")
    message3 = AuditMessage(text="Different message")
    
    assert message1 == message2
    assert message1 != message3


def test_audit_message_validation() -> None:
    """Test audit message validation rules."""
    # Test with valid text
    message = AuditMessage(text="Valid message")
    assert message.text == "Valid message"
    
    # Test with None text
    message = AuditMessage(text=None)
    assert message.text is None


def test_audit_message_model_dump() -> None:
    """Test that audit message can be serialized to dict."""
    message = AuditMessage(text="Test message for serialization")
    
    # Test model_dump (Pydantic v2)
    message_dict = message.model_dump()
    
    assert message_dict["text"] == "Test message for serialization"


def test_audit_message_model_validate() -> None:
    """Test that audit message can be created from dict."""
    message_data = {"text": "Message from dict"}
    
    # Test model_validate (Pydantic v2)
    message = AuditMessage.model_validate(message_data)
    
    assert message.text == "Message from dict"


def test_audit_message_with_none_text_serialization() -> None:
    """Test serialization of audit message with None text."""
    message = AuditMessage(text=None)
    
    message_dict = message.model_dump()
    assert message_dict["text"] is None


def test_audit_message_repr_with_none_text() -> None:
    """Test detailed string representation with None text."""
    message = AuditMessage(text=None)
    repr_str = repr(message)
    
    # Pydantic represents None as 'None' string in repr
    assert "AuditMessage(text='None')" in repr_str


def test_audit_message_with_empty_string() -> None:
    """Test audit message with empty string."""
    message = AuditMessage(text="")
    assert message.text == ""


def test_audit_message_with_whitespace() -> None:
    """Test audit message with whitespace-only text."""
    message = AuditMessage(text="   \t\n  ")
    assert message.text == "   \t\n  " 