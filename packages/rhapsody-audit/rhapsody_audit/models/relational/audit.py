"""Abstract Audit Models for Rhapsody Audit.

This module contains the abstract base model for audit records that can be extended
by concrete implementations in other projects.
"""

from datetime import datetime

from sqlalchemy import JSON, Column, DateTime, Integer, String
from sqlalchemy.dialects.postgresql import UUID

from rhapsody_audit.schemas import Audit as AuditSchema
from rhapsody_audit.schemas import AuditContext as AuditContextSchema
from rhapsody_audit.schemas import AuditMessage as AuditMessageSchema
from rhapsody_audit.schemas import AuditSubject as AuditSubjectSchema
from rhapsody_core.shortcode import generate_key
from rhapsody_core.uuid import uuid7


class RhapsodyAuditBase:
    """Abstract base model for audit records.

    This is an abstract base class that defines the common structure for audit records.
    Concrete implementations should extend this class and provide their own
    database-specific implementations with proper table names and field definitions.

    Maps to the Audit.mongodb.xml configuration from the PHP version.
    """

    __abstract__ = True

    # Primary key
    id = Column(Integer, primary_key=True, autoincrement=True, comment="Primary key")
    uuid = Column(
        UUID(as_uuid=True),
        nullable=False,
        unique=True,
        index=True,
        default=uuid7,
        comment="UUIDv7 identifier",
    )
    key = Column(
        String(16),
        nullable=False,
        unique=True,
        index=True,
        default=generate_key,
        comment="12-char Base57 short code",
    )

    # Core audit fields
    name = Column(
        String(255), nullable=False, comment="The displayed name of the event"
    )
    ip = Column(String(45), nullable=True, comment="IP address where event originated")
    date = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        comment="Timestamp of activity",
    )
    username = Column(
        String(255), nullable=True, comment="Username of user associated with audit"
    )

    # JSON fields for complex data
    context = Column(JSON, nullable=True, comment="Audit context as JSON")
    message = Column(JSON, nullable=True, comment="Audit message as JSON")
    subject = Column(JSON, nullable=True, comment="Audit subject as JSON")

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    def serialize(self) -> AuditSchema:
        """Serialize the audit to a Pydantic model."""
        context = AuditContextSchema(**self.context) if self.context else None
        message = AuditMessageSchema(**self.message) if self.message else None
        subject = AuditSubjectSchema(**self.subject) if self.subject else None

        return AuditSchema(
            id=self.id,  # type: ignore[arg-type]
            name=self.name,  # type: ignore[arg-type]
            username=self.username,  # type: ignore[arg-type]
            ip=self.ip,  # type: ignore[arg-type]
            date=self.date,  # type: ignore[arg-type]
            context=context,
            message=message,
            subject=subject,
        )

    @classmethod
    def deserialize(cls, audit_schema: AuditSchema) -> "RhapsodyAuditBase":
        """Deserialize the audit from a Pydantic model."""
        return cls(  # type: ignore[call-arg]
            id=audit_schema.id,
            name=audit_schema.name,
            username=audit_schema.username,
            ip=audit_schema.ip,
            date=audit_schema.date,
            context=audit_schema.context.model_dump() if audit_schema.context else None,
            message=audit_schema.message.model_dump() if audit_schema.message else None,
            subject=audit_schema.subject.model_dump() if audit_schema.subject else None,
        )

    def __repr__(self) -> str:
        """Return string representation."""
        cls_name = self.__class__.__name__
        return f"{cls_name}(id={self.id}, key='{self.key}', name='{self.name}')"
