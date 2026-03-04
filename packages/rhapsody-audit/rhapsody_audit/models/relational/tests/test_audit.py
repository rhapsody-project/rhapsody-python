"""Tests for abstract models."""

from datetime import datetime

from rhapsody_audit.models.relational.audit import RhapsodyAuditBase


def test_rhapsody_audit_base_is_abstract() -> None:
    """Test that RhapsodyAuditBase is marked as abstract."""
    assert RhapsodyAuditBase.__abstract__ is True


def test_rhapsody_audit_base_has_columns() -> None:
    """Test that RhapsodyAuditBase has the expected columns."""
    # Check that columns exist
    assert hasattr(RhapsodyAuditBase, "name")
    assert hasattr(RhapsodyAuditBase, "ip")
    assert hasattr(RhapsodyAuditBase, "date")
    assert hasattr(RhapsodyAuditBase, "username")
    assert hasattr(RhapsodyAuditBase, "context")
    assert hasattr(RhapsodyAuditBase, "message")
    assert hasattr(RhapsodyAuditBase, "subject")


def test_rhapsody_audit_base_column_types() -> None:
    """Test that RhapsodyAuditBase columns have correct types."""
    # Check column types
    assert RhapsodyAuditBase.name.type.length == 255  # type: ignore[attr-defined]
    assert RhapsodyAuditBase.ip.type.length == 45  # type: ignore[attr-defined]
    assert RhapsodyAuditBase.username.type.length == 255  # type: ignore[attr-defined]

    # Check nullable constraints
    assert RhapsodyAuditBase.name.nullable is False
    assert RhapsodyAuditBase.ip.nullable is True
    assert RhapsodyAuditBase.date.nullable is False
    assert RhapsodyAuditBase.username.nullable is True
    assert RhapsodyAuditBase.context.nullable is True
    assert RhapsodyAuditBase.message.nullable is True
    assert RhapsodyAuditBase.subject.nullable is True


def test_rhapsody_audit_base_repr() -> None:
    """Test RhapsodyAuditBase string representation."""
    assert hasattr(RhapsodyAuditBase, "__repr__")
    assert callable(RhapsodyAuditBase.__repr__)


def test_rhapsody_audit_base_serialize_deserialize() -> None:
    """Test that RhapsodyAuditBase has serialize/deserialize methods."""
    assert hasattr(RhapsodyAuditBase, "serialize")
    assert hasattr(RhapsodyAuditBase, "deserialize")
    assert callable(RhapsodyAuditBase.serialize)
    assert callable(RhapsodyAuditBase.deserialize)


def test_rhapsody_audit_base_column_access() -> None:
    """Test that RhapsodyAuditBase columns can be accessed."""
    # Test that we can access column objects
    name_col = RhapsodyAuditBase.name
    ip_col = RhapsodyAuditBase.ip
    date_col = RhapsodyAuditBase.date

    assert name_col is not None
    assert ip_col is not None
    assert date_col is not None


def test_rhapsody_audit_base_column_properties() -> None:
    """Test that RhapsodyAuditBase columns have expected properties."""
    # Test name column properties
    name_col = RhapsodyAuditBase.name
    assert hasattr(name_col, "type")
    assert hasattr(name_col, "nullable")
    assert name_col.type.length == 255  # type: ignore[attr-defined]
    assert name_col.nullable is False

    # Test ip column properties
    ip_col = RhapsodyAuditBase.ip
    assert hasattr(ip_col, "type")
    assert hasattr(ip_col, "nullable")
    assert ip_col.type.length == 45  # type: ignore[attr-defined]
    assert ip_col.nullable is True

    # Test date column properties
    date_col = RhapsodyAuditBase.date
    assert hasattr(date_col, "type")
    assert hasattr(date_col, "nullable")
    assert date_col.nullable is False


def test_rhapsody_audit_base_abstract_behavior() -> None:
    """Test that RhapsodyAuditBase behaves as an abstract base class."""
    # Test that the class is marked as abstract
    assert getattr(RhapsodyAuditBase, "__abstract__", False) is True

    # Note: SQLAlchemy abstract classes can still be instantiated in some cases
    # The __abstract__ flag is mainly used for table generation,
    # not instantiation prevention


def test_rhapsody_audit_base_serialize_method() -> None:
    """Test the serialize method of RhapsodyAuditBase."""

    # Create a mock instance with data
    class MockAudit(RhapsodyAuditBase):
        __abstract__ = False

    mock_audit = MockAudit()
    mock_audit.id = 1  # type: ignore[assignment]
    mock_audit.name = "Test Audit"  # type: ignore[assignment]
    mock_audit.username = "test_user"  # type: ignore[assignment]
    mock_audit.ip = "127.0.0.1"  # type: ignore[assignment]
    mock_audit.date = datetime(2023, 1, 1, 12, 0, 0)  # type: ignore[assignment]
    mock_audit.context = {"object_type": "Test", "group": "test_group"}  # type: ignore[assignment]
    mock_audit.message = {"text": "Test message"}  # type: ignore[assignment]
    mock_audit.subject = {"id": "123", "type": "Test"}  # type: ignore[assignment]

    # Test serialization
    result = mock_audit.serialize()

    assert result.id == 1
    assert result.name == "Test Audit"
    assert result.username == "test_user"
    assert result.ip == "127.0.0.1"
    assert result.date == datetime(2023, 1, 1, 12, 0, 0)
    assert result.context is not None
    assert result.context.type == "Test"
    assert result.message is not None
    assert result.message.text == "Test message"
    assert result.subject is not None
    assert result.subject.id == "123"


def test_rhapsody_audit_base_serialize_method_with_none_fields() -> None:
    """Test the serialize method with None fields."""

    class MockAudit(RhapsodyAuditBase):
        __abstract__ = False

    mock_audit = MockAudit()
    mock_audit.id = 1  # type: ignore[assignment]
    mock_audit.name = "Test Audit"  # type: ignore[assignment]
    mock_audit.username = None  # type: ignore[assignment]
    mock_audit.ip = None  # type: ignore[assignment]
    mock_audit.date = datetime(2023, 1, 1, 12, 0, 0)  # type: ignore[assignment]
    mock_audit.context = None  # type: ignore[assignment]
    mock_audit.message = None  # type: ignore[assignment]
    mock_audit.subject = None  # type: ignore[assignment]

    # Test serialization
    result = mock_audit.serialize()

    assert result.id == 1
    assert result.name == "Test Audit"
    assert result.username is None
    assert result.ip is None
    assert result.date == datetime(2023, 1, 1, 12, 0, 0)
    assert result.context is None
    assert result.message is None
    assert result.subject is None


def test_rhapsody_audit_base_deserialize_method() -> None:
    """Test the deserialize method of RhapsodyAuditBase."""
    from rhapsody_audit.schemas import Audit, AuditContext, AuditMessage, AuditSubject

    # Create audit schema
    context = AuditContext(object_type="Test", group="test_group")
    message = AuditMessage(text="Test message")
    subject = AuditSubject(id="123", type="Test")

    audit_schema = Audit(
        id=1,
        name="Test Audit",
        username="test_user",
        ip="127.0.0.1",
        date=datetime(2023, 1, 1, 12, 0, 0),
        context=context,
        message=message,
        subject=subject,
    )

    # Test deserialization
    class MockAudit(RhapsodyAuditBase):
        __abstract__ = False

        def __init__(self, **kwargs: object) -> None:
            for key, value in kwargs.items():
                setattr(self, key, value)

    result = MockAudit.deserialize(audit_schema)

    assert result.id == 1
    assert result.name == "Test Audit"
    assert result.username == "test_user"
    assert result.ip == "127.0.0.1"
    assert result.date == datetime(2023, 1, 1, 12, 0, 0)
    assert result.context is not None
    assert result.context["type"] == "Test"
    assert result.message is not None
    assert result.message["text"] == "Test message"
    assert result.subject is not None
    assert result.subject["id"] == "123"


def test_rhapsody_audit_base_deserialize_method_with_none_fields() -> None:
    """Test the deserialize method with None fields."""
    from rhapsody_audit.schemas import Audit

    # Create audit schema with None fields
    audit_schema = Audit(
        id=1,
        name="Test Audit",
        username=None,
        ip=None,
        date=datetime(2023, 1, 1, 12, 0, 0),
        context=None,
        message=None,
        subject=None,
    )

    # Test deserialization
    class MockAudit(RhapsodyAuditBase):
        __abstract__ = False

        def __init__(self, **kwargs: object) -> None:
            for key, value in kwargs.items():
                setattr(self, key, value)

    result = MockAudit.deserialize(audit_schema)

    assert result.id == 1
    assert result.name == "Test Audit"
    assert result.username is None
    assert result.ip is None  # type: ignore[unreachable]
    assert result.date == datetime(2023, 1, 1, 12, 0, 0)
    assert result.context is None
    assert result.message is None
    assert result.subject is None


def test_rhapsody_audit_base_repr_method() -> None:
    """Test the __repr__ method of RhapsodyAuditBase."""

    class MockAudit(RhapsodyAuditBase):
        __abstract__ = False

    mock_audit = MockAudit()
    mock_audit.name = "Test Audit"  # type: ignore[assignment]
    mock_audit.username = "test_user"  # type: ignore[assignment]
    mock_audit.date = datetime(2023, 1, 1, 12, 0, 0)  # type: ignore[assignment]

    # Test string representation
    repr_str = repr(mock_audit)

    assert "MockAudit(" in repr_str
    assert "name='Test Audit'" in repr_str
    assert "username='test_user'" in repr_str
    assert "date=2023-01-01 12:00:00" in repr_str
