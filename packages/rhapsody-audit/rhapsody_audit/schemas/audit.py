"""Audit Schemas.

This module contains the Pydantic schemas for audit API operations.
"""

from datetime import datetime
from typing import Any, Optional, TYPE_CHECKING
from pydantic import BaseModel, Field

if TYPE_CHECKING:
    from .audit_context import AuditContext, AuditContextResponse
    from .audit_message import AuditMessage, AuditMessageResponse
    from .audit_subject import AuditSubject


class Audit(BaseModel):
    """Main audit record for storing audit events.

    The audit record contains all the information about an auditable event
    including context, message, subject, and metadata.
    """

    # Core audit fields
    name: str = Field(
        description="The displayed name of the event, something more user friendly than the actual event name"
    )

    username: Optional[str] = Field(
        default=None,
        description="The username of the user associated with the audit"
    )

    ip: Optional[str] = Field(
        default=None,
        description="The IP address where the event originated from"
    )

    date: datetime = Field(
        default_factory=datetime.now,
        description="The timestamp for when this activity occurred"
    )

    # Related objects
    context: Optional["AuditContext"] = Field(
        default=None,
        description="The context of the audit; used for grouping different events together"
    )

    message: Optional["AuditMessage"] = Field(
        default=None,
        description="The message associated with the audit containing text for display"
    )

    subject: Optional["AuditSubject"] = Field(
        default=None,
        description="The embedded object with references to all pertinent subjects in the system"
    )

    # Database fields (for SQLAlchemy)
    id: Optional[int] = Field(
        default=None,
        description="Primary key for the audit record"
    )

    def __str__(self) -> str:
        """Return string representation of the audit."""
        return f"Audit({self.name} by {self.username} at {self.date})"

    def __repr__(self) -> str:
        """Return detailed string representation."""
        return (
            f"Audit(id={self.id}, name='{self.name}', username='{self.username}', "
            f"ip='{self.ip}', date={self.date}, context={self.context}, "
            f"message={self.message}, subject={self.subject})"
        )

    @property
    def event(self) -> str:
        """Get the event name (deprecated, use name instead).

        Returns:
            The name of the event which generated this activity
        """
        return self.name  # [SWQ] Maintains backward compatibility with PHP version

    def set_context(self, context: "AuditContext") -> "Audit":
        """Set the audit context.

        Args:
            context: The audit context to set

        Returns:
            Self for method chaining
        """
        self.context = context
        return self

    def set_message(self, message: "AuditMessage") -> "Audit":
        """Set the audit message.

        Args:
            message: The audit message to set

        Returns:
            Self for method chaining
        """
        self.message = message
        return self

    def set_subject(self, subject: "AuditSubject") -> "Audit":
        """Set the audit subject.

        Args:
            subject: The audit subject to set

        Returns:
            Self for method chaining
        """
        self.subject = subject
        return self

    def get_context(self) -> Optional["AuditContext"]:
        """Return the audit context."""
        return self.context

    def get_date(self) -> datetime:
        """Return the audit timestamp."""
        return self.date

    def get_ip(self) -> Optional[str]:
        """Return the audit IP address."""
        return self.ip

    def get_message(self) -> Optional["AuditMessage"]:
        """Return the audit message."""
        return self.message

    def get_name(self) -> str:
        """Return the audit name."""
        return self.name

    def get_subject(self) -> Optional["AuditSubject"]:
        """Return the audit subject."""
        return self.subject

    def get_username(self) -> Optional[str]:
        """Return the audit username."""
        return self.username

    def set_date(self, date: datetime) -> "Audit":
        """Assign the audit timestamp."""
        self.date = date
        return self

    def set_ip(self, ip: Optional[str]) -> "Audit":
        """Assign the audit IP address."""
        self.ip = ip
        return self

    def set_name(self, name: str) -> "Audit":
        """Assign the audit name."""
        self.name = name
        return self

    def set_username(self, username: Optional[str]) -> "Audit":
        """Assign the audit username."""
        self.username = username
        return self


class AuditCreate(BaseModel):
    """Schema for creating an audit record."""

    name: str = Field(
        description="The displayed name of the event"
    )

    username: Optional[str] = Field(
        default=None,
        description="The username of the user associated with the audit"
    )

    ip: Optional[str] = Field(
        default=None,
        description="The IP address where the event originated from"
    )

    context: Optional[dict[str, Any]] = Field(
        default=None,
        description="The context of the audit as JSON"
    )

    message: Optional[dict[str, Any]] = Field(
        default=None,
        description="The message associated with the audit as JSON"
    )

    subject: Optional[dict[str, Any]] = Field(
        default=None,
        description="The subject of the audit as JSON"
    )


class AuditResponse(BaseModel):
    """Schema for audit responses."""

    id: Optional[int] = Field(
        default=None,
        description="Primary key for the audit record"
    )

    name: str = Field(
        description="The displayed name of the event"
    )

    username: Optional[str] = Field(
        default=None,
        description="The username of the user associated with the audit"
    )

    ip: Optional[str] = Field(
        default=None,
        description="The IP address where the event originated from"
    )

    date: datetime = Field(
        description="The timestamp for when this activity occurred"
    )

    context: Optional["AuditContextResponse"] = Field(
        default=None,
        description="The context of the audit"
    )

    message: Optional["AuditMessageResponse"] = Field(
        default=None,
        description="The message associated with the audit"
    )

    subject: Optional[dict[str, Any]] = Field(
        default=None,
        description="The subject of the audit"
    )

    class Config:
        """Pydantic configuration."""
        from_attributes = True


class AuditListResponse(BaseModel):
    """Schema for audit list responses."""

    audits: list[AuditResponse] = Field(
        description="List of audit records"
    )

    total: int = Field(
        description="Total number of records available"
    )

    limit: int = Field(
        description="Maximum number of records returned"
    )

    offset: int = Field(
        description="Number of records skipped"
    )

# Forward references will be resolved in __init__.py
